# AI Demo

一个基于 Python 的最小 AI 应用示例：调用 OpenAI 兼容接口的大模型，要求返回 JSON 结构化结果，记录调用耗时与 Token 消耗，并写入 MySQL 日志表。

## 功能特性

- 调用 OpenAI 兼容接口的大模型（默认使用智谱 `glm-4-flash` 免费模型）
- 强制模型返回 JSON 结构化输出（`answer` + `confidence`）
- 调用失败自动重试
- 统计耗时、Prompt/Completion/Total Tokens
- 将每次问答和状态写入 MySQL `llm_logs` 表
- 密钥与数据库配置通过 `.env` 管理，不提交到仓库

## 项目结构

```text
ai-demo/
├── main.py           # 主程序：调用模型、重试、写日志
├── init_db.py        # 初始化数据库与数据表
├── schema.sql        # SQL 建表脚本
├── requirements.txt  # Python 依赖
├── .env.example      # 环境变量配置模板
├── .gitignore
└── README.md

快速开始
1. 安装依赖
bash
pip install -r requirements.txt
2. 配置环境变量
复制 .env.example 为 .env，并填入自己的配置：

bash
cp .env.example .env
.env 示例：

env
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4-flash

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password_here
MYSQL_DB=ai_demo
变量名沿用 DEEPSEEK_*，但接口地址和模型可以切换为任意 OpenAI 兼容平台。

3. 初始化数据库
bash
python init_db.py
脚本会自动创建 ai_demo 数据库和 llm_logs 表。

4. 运行
bash
python main.py
验证日志
sql
USE ai_demo;
SELECT id, question, answer, confidence, total_tokens, latency_ms, status
FROM llm_logs
ORDER BY id DESC
LIMIT 10;
示例输出
text
2026-12-25 14:44:50 [INFO] 提问: 用一句话解释什么是RAG
2026-12-25 14:44:50 [INFO] 回答: RAG是检索增强生成…… (confidence=0.95)
说明
.env 包含密钥和密码，已被 .gitignore 忽略，不会提交到 GitHub。

实际接入 DeepSeek 时，把 BASE_URL 改为  https://api.deepseek.com，MODEL 改为 deepseek-chat 即可。