CREATE DATABASE IF NOT EXISTS ai_livestock CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_livestock;
CREATE TABLE IF NOT EXISTS crossing_events (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 camera_id VARCHAR(50) NOT NULL,
 direction ENUM('A_to_B','B_to_A') NOT NULL,
 track_id VARCHAR(40) NOT NULL,
 animal_type VARCHAR(30) NOT NULL,
 event_time DATETIME NOT NULL,
 INDEX idx_event_time(event_time),
 INDEX idx_camera(camera_id)
);
