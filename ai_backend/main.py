import cv2, json, threading, time, os
from pathlib import Path
from datetime import datetime
from collections import deque
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from ultralytics import YOLO
import pymysql
import uvicorn

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
MODEL_PATH = CFG["model"]
if not os.path.isabs(MODEL_PATH):
    MODEL_PATH = str((BASE / MODEL_PATH).resolve())
model = YOLO(MODEL_PATH)

app = FastAPI(title="AI Sheep & Goat Counter", version="1.0")
workers = {}
lock = threading.Lock()

def db_conn():
    d = CFG.get("mysql", {})
    if not d.get("enabled"): return None
    try:
        return pymysql.connect(host=d["host"], user=d["user"], password=d["password"],
            database=d["database"], charset="utf8mb4", autocommit=True)
    except Exception as e:
        print("MySQL unavailable:", e)
        return None

def save_event(camera_id, direction, track_id, animal):
    conn = db_conn()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO crossing_events(camera_id,direction,track_id,animal_type,event_time) VALUES(%s,%s,%s,%s,NOW())",
                        (camera_id, direction, str(track_id), animal))
    except Exception as e: print("DB save error:", e)
    finally: conn.close()

def side_of_line(px, py, line):
    x1,y1,x2,y2 = line["x1"],line["y1"],line["x2"],line["y2"]
    return (x2-x1)*(py-y1) - (y2-y1)*(px-x1)

class CameraWorker:
    def __init__(self, item):
        self.item=item
        self.cap=None
        self.frame=None
        self.running=False
        self.thread=None
        self.lock=threading.Lock()
        self.last_side={}
        self.counts={"A_to_B":0,"B_to_A":0}
        self.current_ids=set()
        self.events=deque(maxlen=30)
        self.fps=0.0
        self.error=None

    def start(self):
        self.running=True
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()

    def run(self):
        source=self.item["source"]
        if isinstance(source,str) and source.isdigit(): source=int(source)
        self.cap=cv2.VideoCapture(source)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE,2)
        if not self.cap.isOpened():
            self.error="Camera open failed"
            self.running=False
            return
        while self.running:
            t0=time.time()
            ok, frame=self.cap.read()
            if not ok:
                self.error="Frame read failed"
                time.sleep(0.3)
                continue
            h,w=frame.shape[:2]
            line=CFG["line"]
            results=model.track(frame, persist=True, tracker=CFG.get("tracker","bytetrack.yaml"),
                conf=float(CFG["confidence"]), imgsz=int(CFG["image_size"]), verbose=False)
            active=set()
            names=model.names
            if results and results[0].boxes is not None:
                boxes=results[0].boxes
                for b in boxes:
                    cls=int(b.cls[0])
                    animal=str(names.get(cls, cls)).lower()
                    if animal not in [x.lower() for x in CFG["animal_classes"]]:
                        continue
                    if b.id is None: continue
                    tid=int(b.id[0])
                    x1,y1,x2,y2=[int(v) for v in b.xyxy[0].tolist()]
                    cx=(x1+x2)//2; cy=(y1+y2)//2
                    active.add(tid)
                    cv2.rectangle(frame,(x1,y1),(x2,y2),(255,0,180),2)
                    cv2.circle(frame,(cx,cy),4,(0,255,255),-1)
                    cv2.putText(frame,f"{animal} ID:{tid}",(x1,max(20,y1-8)),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,0,180),2)
                    current_side=side_of_line(cx/w,cy/h,line)
                    old=self.last_side.get(tid)
                    if old is not None and current_side*old < 0:
                        direction="A_to_B" if old < current_side else "B_to_A"
                        self.counts[direction]+=1
                        event={"direction":direction,"id":tid,"animal":animal,"time":datetime.now().strftime("%H:%M:%S")}
                        self.events.appendleft(event)
                        save_event(self.item["id"],direction,tid,animal)
                    self.last_side[tid]=current_side
            self.current_ids=active
            x1=int(line["x1"]*w); y1=int(line["y1"]*h)
            x2=int(line["x2"]*w); y2=int(line["y2"]*h)
            cv2.line(frame,(x1,y1),(x2,y2),(0,255,0),2)
            cv2.putText(frame,f"Current: {len(active)}  A>B: {self.counts['A_to_B']}  B>A: {self.counts['B_to_A']}",
                        (12,28),cv2.FONT_HERSHEY_SIMPLEX,.65,(0,255,0),2)
            self.fps=1/max(0.001,time.time()-t0)
            with self.lock: self.frame=frame.copy()
        if self.cap: self.cap.release()

    def jpeg(self):
        with self.lock:
            if self.frame is None: return None
            ok, buf=cv2.imencode(".jpg",self.frame,[int(cv2.IMWRITE_JPEG_QUALITY),80])
            return buf.tobytes() if ok else None

for cam in CFG["cameras"]:
    if cam.get("enabled",True):
        worker=CameraWorker(cam)
        workers[cam["id"]]=worker
        worker.start()

@app.get("/health")
def health():
    return {"status":"ok","model":os.path.basename(MODEL_PATH),"cameras":len(workers)}

@app.get("/api/status")
def status():
    data=[]
    for cid,w in workers.items():
        data.append({"id":cid,"name":w.item["name"],"current":len(w.current_ids),
          "a_to_b":w.counts["A_to_B"],"b_to_a":w.counts["B_to_A"],
          "total":sum(w.counts.values()),"fps":round(w.fps,1),"error":w.error,
          "events":list(w.events)[:10]})
    return {"cameras":data,"updated_at":datetime.now().isoformat(timespec="seconds")}

@app.get("/video/{camera_id}")
def video(camera_id:str):
    w=workers.get(camera_id)
    if not w: return {"error":"unknown camera"}
    def gen():
        while True:
            frame=w.jpeg()
            if frame:
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"+frame+b"\r\n"
            time.sleep(.04)
    return StreamingResponse(gen(),media_type="multipart/x-mixed-replace; boundary=frame")

if __name__=="__main__":
    uvicorn.run(app,host=CFG.get("api_host","127.0.0.1"),port=int(CFG.get("api_port",8000)))
