
import os
import json
import time
import logging
from dotenv import load_dotenv
from openai import OpenAI
import pymysql

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ---------- 配置 ----------
API_KEY = os.getenv("DEEPSEEK_API_KEY")
BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
MODEL = os.getenv("MODEL", "deepseek-chat")

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DB = os.getenv("MYSQL_DB", "ai_demo")

if not API_KEY:
    raise RuntimeError("请在 .env 中配置 DEEPSEEK_API_KEY")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


# ---------- 数据库 ----------
def get_db():
    return pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def save_log(question: str, result: dict):
    """写库失败不影响主流程"""
    try:
        conn = get_db()
        with conn.cursor() as cur:
            sql = """
            INSERT INTO llm_logs
            (question, answer, answer_json, confidence, model,
             prompt_tokens, completion_tokens, total_tokens,
             latency_ms, status, error_msg)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            cur.execute(sql, (
                question,
                result["answer"],
                json.dumps(result["raw"], ensure_ascii=False) if result["raw"] else None,
                result["confidence"],
                MODEL,
                result["usage"]["prompt_tokens"],
                result["usage"]["completion_tokens"],
                result["usage"]["total_tokens"],
                result["latency_ms"],
                result["status"],
                result["error"],
            ))
        conn.close()
    except Exception as e:
        logger.error(f"写库失败（不影响主流程）: {e}")


# ---------- 调用大模型 ----------
def ask_llm(question: str, max_retries: int = 2) -> dict:
    """
    要求模型返回 JSON: {"answer": "...", "confidence": 0.0~1.0}
    """
    system_prompt = (
        "你是一个严谨的助手。请只返回 JSON 对象，不要包含任何其他文字。"
        'JSON 格式为: {"answer": "用中文回答", "confidence": 0到1之间的小数}'
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ]

    last_err = None
    for attempt in range(max_retries + 1):
        start = time.perf_counter()
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                response_format={"type": "json_object"},  # 强制 JSON
                temperature=0.2,
            )
            latency_ms = int((time.perf_counter() - start) * 1000)
            content = resp.choices[0].message.content
            usage = {
                "prompt_tokens": getattr(resp.usage, "prompt_tokens", 0) or 0,
                "completion_tokens": getattr(resp.usage, "completion_tokens", 0) or 0,
                "total_tokens": getattr(resp.usage, "total_tokens", 0) or 0,
            }
            parsed = json.loads(content)

            # confidence 兜底 + 夹到 0~1
            try:
                conf = float(parsed.get("confidence", 0.0))
            except (TypeError, ValueError):
                conf = 0.0
            conf = max(0.0, min(1.0, conf))

            return {
                "answer": str(parsed.get("answer", "")),
                "confidence": conf,
                "raw": parsed,
                "usage": usage,
                "latency_ms": latency_ms,
                "status": "ok",
                "error": None,
            }
        except Exception as e:
            last_err = e
            logger.warning(f"第 {attempt + 1} 次调用失败: {e}")
            time.sleep(1)

    return {
        "answer": "",
        "confidence": 0.0,
        "raw": None,
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "latency_ms": 0,
        "status": "error",
        "error": str(last_err),
    }


# ---------- 入口 ----------
def main():
    questions = [
        "用一句话解释什么是RAG",
        "Java 和 Python 在 AI 应用开发里各自适合什么场景？",
        "用一句解释XML是什么？",
    ]
    for q in questions:
        logger.info(f"提问: {q}")
        res = ask_llm(q)
        if res["status"] == "ok":
            logger.info(f"回答: {res['answer']}  (confidence={res['confidence']})")
        else:
            logger.error(f"失败: {res['error']}")
        save_log(q, res)


if __name__ == "__main__":
    main()