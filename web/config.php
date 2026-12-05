<?php
define('AI_API_URL', 'http://127.0.0.1:8000');
$mysqli = @new mysqli('localhost', 'root', '', 'ai_livestock');
if ($mysqli->connect_errno) { $db_error = 'MySQL connection failed: '.$mysqli->connect_error; }
else { $mysqli->set_charset('utf8mb4'); $db_error = ''; }
