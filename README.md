# AI Sheep & Goat Counting System

Windows PC-তে চালানোর জন্য একটি local starter project:
- Python + FastAPI + OpenCV + Ultralytics YOLO
- ByteTrack tracking
- USB camera অথবা RTSP/IP camera
- A→B / B→A virtual line crossing count
- PHP + MySQL + AdminLTE 3.2 dashboard

## গুরুত্বপূর্ণ সীমাবদ্ধতা
1. `yolov8n.pt`-এর COCO pretrained model sheep শনাক্ত করতে পারে, কিন্তু goat class নেই। Goat শনাক্ত করতে নিজের goat/sheep dataset দিয়ে train করা `models/livestock.pt` ব্যবহার করুন।
2. ভিড়, আড়াল, রাতের আলো, ক্যামেরার কোণ ও দ্রুত চলাচলে ভুল detection/count হতে পারে। বাস্তব খামারে ব্যবহারের আগে আপনার ক্যামেরার ভিডিও দিয়ে পরীক্ষা ও calibration আবশ্যক।
3. একাধিক ক্যামেরার প্রতিটির জন্য আলাদা tracking ID থাকে। একই পশু দুই ক্যামেরায় দেখা গেলে এই starter project সেটিকে global identity হিসেবে মেলাতে পারে না।
4. PHP dashboard-এর জন্য XAMPP Apache/PHP এবং MySQL প্রয়োজন। Python AI backend আলাদা process হিসেবে চলে।

## 1. Requirements
- Windows 10/11, 64-bit
- Python 3.10 বা 3.11
- XAMPP (Apache + MySQL)
- USB webcam অথবা RTSP IP camera
- NVIDIA GPU থাকলে CUDA-compatible PyTorch ইনস্টল করলে গতি বাড়তে পারে; CPU-তেও পরীক্ষা করা যায়।

## 2. Python AI backend install
PowerShell খুলুন:
```powershell
cd C:\AI_Sheep_Goat_Counting_System\ai_backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
প্রথমবার YOLO weight download করতে internet লাগবে। পরে weight স্থানীয়ভাবে থাকলে offline চালানো যাবে।

## 3. Camera configure
`ai_backend\config.json` খুলুন। USB camera হলে `"source": 0`; IP camera হলে RTSP URL দিন:
```json
{"id":"cam01","name":"Main Gate","source":"rtsp://username:password@192.168.1.50:554/stream1"}
```
একাধিক camera যোগ করতে `cameras` array-তে আরেকটি object যোগ করুন। RTSP URL-এর username/password গোপন রাখুন।

## 4. Model configure
প্রথম পরীক্ষার জন্য config-এ `model` হিসেবে `yolov8n.pt` থাকবে। Sheep class COCO-তে আছে; goat নেই।
Custom livestock model পেলে `models/livestock.pt`-এ রাখুন এবং config-এ:
```json
"model": "../models/livestock.pt",
"animal_classes": ["sheep", "goat"]
```
Ultralytics model-এর class name model অনুযায়ী মিলতে হবে। Custom model-এর class নাম `sheep`, `goat` হলে সেটি স্বয়ংক্রিয়ভাবে গ্রহণ করবে।

## 5. Database
XAMPP Control Panel থেকে Apache ও MySQL Start করুন। phpMyAdmin-এ `database/schema.sql` import করুন।
তারপর `ai_backend/config.json`-এ MySQL settings দিন। Default XAMPP user `root`, password ফাঁকা।

## 6. Start backend
```powershell
cd C:\AI_Sheep_Goat_Counting_System\ai_backend
.\.venv\Scripts\Activate.ps1
python main.py
```
API: http://127.0.0.1:8000
Health: http://127.0.0.1:8000/health
API docs: http://127.0.0.1:8000/docs

## 7. Open dashboard
Project-এর `web` folder কপি করুন:
`C:\xampp\htdocs\sheep-counter`
তারপর browser-এ:
`http://localhost/sheep-counter/`

Dashboard Python API `http://127.0.0.1:8000` থেকে live status নেয়।

## 8. Camera placement tips
- গেট/প্যাসেজের ওপর থেকে বা উঁচু কোণ থেকে camera বসান।
- Counting line-এর দুই পাশে পশু যেন স্পষ্টভাবে দেখা যায়।
- ক্যামেরা স্থির রাখুন, পর্যাপ্ত আলো দিন।
- খুব বেশি ভিড় হলে একাধিক narrow passage ব্যবহার করুন।
- Camera frame-এ line coordinates `config.json`-এর `line` দিয়ে ঠিক করুন। 0–1 normalized coordinate: x1,y1,x2,y2।

## 9. Troubleshooting
- Camera open না হলে `source` index 0/1 বদলে দেখুন অথবা RTSP URL যাচাই করুন।
- `No animal classes found` হলে model-এর class names দেখুন; custom model-এ `sheep`/`goat` class থাকতে হবে।
- API চালু কিন্তু dashboard blank হলে `http://127.0.0.1:8000/health` খুলুন এবং PHP/Apache চালু আছে কি না দেখুন।
- GPU error হলে CPU PyTorch দিয়ে চালান।
- Production deployment-এ API authentication, HTTPS, firewall, backup এবং access control যোগ করুন।

## 10. Run order
1. MySQL + Apache Start
2. Python virtual environment activate
3. `python main.py`
4. Browser dashboard open
