<?php require_once __DIR__.'/config.php'; ?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Sheep & Goat Counter</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/admin-lte@3.2/dist/css/adminlte.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
<style>body{background:#f4f6f9}.small-box{border-radius:8px}.camera-frame{width:100%;background:#222;min-height:220px;object-fit:contain;border-radius:5px}.table td,.table th{vertical-align:middle}</style>
</head>
<body class="hold-transition sidebar-mini">
<div class="wrapper">
<nav class="main-header navbar navbar-expand navbar-white navbar-light"><ul class="navbar-nav"><li class="nav-item"><span class="nav-link"><b>AI Livestock Monitoring</b></span></li></ul><ul class="navbar-nav ml-auto"><li class="nav-item"><span class="nav-link" id="apiState">Connecting AI...</span></li></ul></nav>
<aside class="main-sidebar sidebar-dark-primary elevation-4"><a href="#" class="brand-link text-center"><span class="brand-text font-weight-light">Sheep & Goat AI</span></a><div class="sidebar"><nav class="mt-2"><ul class="nav nav-pills nav-sidebar flex-column"><li class="nav-item"><a class="nav-link active" href="#"><i class="nav-icon fas fa-chart-line"></i><p>Dashboard</p></a></li></ul></nav></div></aside>
<div class="content-wrapper"><section class="content-header"><div class="container-fluid"><h1>Live Counting Dashboard</h1><small>YOLO Detection · ByteTrack · Line Crossing</small></div></section>
<section class="content"><div class="container-fluid">
<?php if(!empty($db_error)): ?><div class="alert alert-warning"><?=htmlspecialchars($db_error)?></div><?php endif; ?>
<div class="row">
<div class="col-lg-3 col-6"><div class="small-box bg-info"><div class="inner"><h3 id="current">--</h3><p>Current Visible Animals</p></div><div class="icon"><i class="fas fa-paw"></i></div></div></div>
<div class="col-lg-3 col-6"><div class="small-box bg-success"><div class="inner"><h3 id="ab">--</h3><p>A → B Crossings</p></div><div class="icon"><i class="fas fa-arrow-right"></i></div></div></div>
<div class="col-lg-3 col-6"><div class="small-box bg-warning"><div class="inner"><h3 id="ba">--</h3><p>B → A Crossings</p></div><div class="icon"><i class="fas fa-arrow-left"></i></div></div></div>
<div class="col-lg-3 col-6"><div class="small-box bg-danger"><div class="inner"><h3 id="total">--</h3><p>Total Crossings</p></div><div class="icon"><i class="fas fa-calculator"></i></div></div></div>
</div>
<div class="row" id="cameraCards"><div class="col-12"><div class="card"><div class="card-body">Waiting for AI backend...</div></div></div></div>
<div class="card"><div class="card-header"><h3 class="card-title">Recent Crossing Events</h3></div><div class="card-body table-responsive"><table class="table table-bordered table-striped"><thead><tr><th>Camera</th><th>Animal</th><th>Tracking ID</th><th>Direction</th><th>Time</th></tr></thead><tbody id="events"><tr><td colspan="5">Waiting for data...</td></tr></tbody></table></div></div>
</div></section></div>
<footer class="main-footer"><strong>AI Sheep & Goat Counting System</strong><div class="float-right d-none d-sm-inline">Local monitoring</div></footer>
</div>
<script>
const API = <?=json_encode(AI_API_URL)?>;
async function refresh(){
 try{
  const r=await fetch(API+'/api/status'); if(!r.ok) throw new Error('API '+r.status);
  const d=await r.json(); document.getElementById('apiState').innerHTML='<span class="text-success"><i class="fas fa-circle"></i> AI Connected</span>';
  let current=0,ab=0,ba=0,total=0,ev=[],cards='';
  d.cameras.forEach(c=>{
   current+=c.current;ab+=c.a_to_b;ba+=c.b_to_a;total+=c.total;
   cards+=`<div class="col-lg-6"><div class="card card-primary card-outline"><div class="card-header"><h3 class="card-title">${c.name}</h3><span class="float-right">FPS: ${c.fps}</span></div><div class="card-body"><img class="camera-frame" src="${API}/video/${c.id}" alt="Camera stream"><p class="mt-2 mb-0">Visible: <b>${c.current}</b> · A→B: ${c.a_to_b} · B→A: ${c.b_to_a}</p>${c.error?'<p class="text-danger">'+c.error+'</p>':''}</div></div></div>`;
   (c.events||[]).forEach(e=>ev.push({...e,camera:c.name}));
  });
  document.getElementById('current').textContent=current;document.getElementById('ab').textContent=ab;document.getElementById('ba').textContent=ba;document.getElementById('total').textContent=total;
  document.getElementById('cameraCards').innerHTML=cards||'<div class="col-12">No enabled camera configured.</div>';
  document.getElementById('events').innerHTML=ev.length?ev.slice(0,20).map(e=>`<tr><td>${e.camera}</td><td>${e.animal}</td><td>${e.id}</td><td>${e.direction}</td><td>${e.time}</td></tr>`).join(''):'<tr><td colspan="5">No crossings yet</td></tr>';
 }catch(e){document.getElementById('apiState').innerHTML='<span class="text-danger">AI Offline</span>';console.error(e);}
}
refresh();setInterval(refresh,2000);
</script>
</body></html>
