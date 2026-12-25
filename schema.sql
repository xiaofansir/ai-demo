CREATE DATABASE IF NOT EXISTS ai_demo DEFAULT CHARSET utf8mb4;
USE ai_demo;

CREATE TABLE IF NOT EXISTS llm_logs (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  question TEXT NOT NULL,
  answer TEXT,
  answer_json JSON,
  confidence DECIMAL(3,2),
  model VARCHAR(64),
  prompt_tokens INT DEFAULT 0,
  completion_tokens INT DEFAULT 0,
  total_tokens INT DEFAULT 0,
  latency_ms INT DEFAULT 0,
  status VARCHAR(16),
  error_msg TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;