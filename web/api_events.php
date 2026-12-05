<?php
require_once __DIR__.'/config.php';
header('Content-Type: application/json; charset=utf-8');
if(!isset($mysqli) || $mysqli->connect_errno){http_response_code(500);echo json_encode(['error'=>'Database unavailable']);exit;}
$res=$mysqli->query("SELECT camera_id,direction,track_id,animal_type,event_time FROM crossing_events ORDER BY id DESC LIMIT 200");
$out=[];while($row=$res->fetch_assoc())$out[]=$row;echo json_encode($out);
