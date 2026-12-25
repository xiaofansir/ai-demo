import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

conn = pymysql.connect(
    host=os.getenv("MYSQL_HOST", "127.0.0.1"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    user=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    charset="utf8mb4",
    autocommit=True,
)

with conn.cursor() as cur:
    cur.execute("CREATE DATABASE IF NOT EXISTS ai_demo DEFAULT CHARSET utf8mb4;")
    cur.execute("USE ai_demo;")
    cur.execute("""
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
    """)

print("数据库 ai_demo 和表 llm_logs 创建成功！")
conn.close()