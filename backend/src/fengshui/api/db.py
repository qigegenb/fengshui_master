"""SQLite 持久层（零外部依赖）。

表: users / reports / orders / chat_sessions
DB 路径: backend/data/fengshui.db（环境变量 FS_DB_PATH 可覆盖）
"""

import hashlib
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

# DB 文件路径: 默认 backend/data/fengshui.db
_DEFAULT_DB = Path(__file__).resolve().parents[3] / "data" / "fengshui.db"
DB_PATH = os.getenv("FS_DB_PATH", str(_DEFAULT_DB))

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  openid TEXT NOT NULL UNIQUE,
  platform TEXT NOT NULL DEFAULT 'weapp',
  nickname TEXT DEFAULT '',
  created_at TEXT NOT NULL,
  last_login_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
  report_id TEXT PRIMARY KEY,
  openid TEXT DEFAULT '',
  report_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
  order_id TEXT PRIMARY KEY,
  openid TEXT DEFAULT '',
  report_id TEXT NOT NULL,
  amount INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  created_at TEXT NOT NULL,
  paid_at TEXT
);

CREATE TABLE IF NOT EXISTS chat_sessions (
  session_id TEXT PRIMARY KEY,
  messages_json TEXT DEFAULT '[]',
  context_json TEXT DEFAULT '{}',
  quota INTEGER NOT NULL DEFAULT 3,
  quota_date TEXT DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
"""


def _conn() -> sqlite3.Connection:
    """获取连接（每次新建，sqlite3 轻量操作无需连接池）。"""
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """建表（app 启动时调用，幂等）。"""
    with _conn() as conn:
        conn.executescript(_SCHEMA)


# === 用户 ===

def upsert_user(openid: str, platform: str = "weapp", nickname: str = "") -> dict:
    """注册或更新用户登录时间。返回用户信息。"""
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE openid = ?", (openid,)).fetchone()
        if row:
            conn.execute(
                "UPDATE users SET last_login_at = ?, platform = ? WHERE openid = ?",
                (now, platform, openid),
            )
        else:
            conn.execute(
                "INSERT INTO users (openid, platform, nickname, created_at, last_login_at) VALUES (?, ?, ?, ?, ?)",
                (openid, platform, nickname, now, now),
            )
        row = conn.execute("SELECT * FROM users WHERE openid = ?", (openid,)).fetchone()
    return dict(row)


def dev_openid(platform: str, code: str) -> str:
    """开发模式: 由 code 生成确定性 openid。"""
    digest = hashlib.md5(code.encode()).hexdigest()[:12]
    return f"dev_{platform}_{digest}"


# === 报告 ===

def save_report(report_id: str, openid: str, report: dict):
    """持久化报告（覆盖写）。"""
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO reports (report_id, openid, report_json, created_at) VALUES (?, ?, ?, ?)",
            (report_id, openid, json.dumps(report, ensure_ascii=False), now),
        )


def load_report(report_id: str) -> dict | None:
    """按 report_id 读取报告。"""
    with _conn() as conn:
        row = conn.execute("SELECT report_json FROM reports WHERE report_id = ?", (report_id,)).fetchone()
    if not row:
        return None
    return json.loads(row["report_json"])


def list_reports(openid: str, limit: int = 20) -> list[dict]:
    """返回用户的报告摘要列表（最新在前）。"""
    with _conn() as conn:
        rows = conn.execute(
            "SELECT report_id, report_json, created_at FROM reports WHERE openid = ? ORDER BY created_at DESC LIMIT ?",
            (openid, limit),
        ).fetchall()
    result = []
    for r in rows:
        try:
            report = json.loads(r["report_json"])
        except (json.JSONDecodeError, TypeError):
            continue
        summary = report.get("summary", {})
        # 兼容两种结构: 标准报告 summary 为 dict{headline,score}; 详批报告 summary 为 str
        if isinstance(summary, dict):
            headline = summary.get("headline", "")
            score = summary.get("score", 0)
        else:
            headline = str(summary)
            score = 0
        result.append({
            "report_id": r["report_id"],
            "headline": headline,
            "score": score,
            "created_at": r["created_at"],
        })
    return result


# === 订单 ===

def create_order(order_id: str, openid: str, report_id: str, amount: int) -> dict:
    """创建待支付订单。"""
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO orders (order_id, openid, report_id, amount, status, created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
            (order_id, openid, report_id, amount, now),
        )
        row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    return dict(row)


def mark_order_paid(order_id: str) -> bool:
    """幂等标记订单已支付。返回是否有该订单。"""
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as conn:
        cur = conn.execute(
            "UPDATE orders SET status = 'paid', paid_at = ? WHERE order_id = ? AND status != 'paid'",
            (now, order_id),
        )
        exists = conn.execute("SELECT 1 FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    return exists is not None


def get_order(order_id: str) -> dict | None:
    """查询订单。"""
    with _conn() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    return dict(row) if row else None


# === AI 对话会话 ===

def load_chat_session(session_id: str) -> dict | None:
    """按 session_id 读取对话会话（含消息、上下文、剩余配额）。"""
    with _conn() as conn:
        row = conn.execute(
            "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
        ).fetchone()
    if not row:
        return None
    return {
        "session_id": row["session_id"],
        "messages": json.loads(row["messages_json"] or "[]"),
        "context": json.loads(row["context_json"] or "{}"),
        "quota": row["quota"],
        "quota_date": row["quota_date"] or "",
    }


def save_chat_session(session_id: str, messages: list, context: dict, quota: int, quota_date: str):
    """持久化对话会话（覆盖写）。"""
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as conn:
        conn.execute(
            """INSERT INTO chat_sessions
                 (session_id, messages_json, context_json, quota, quota_date, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(session_id) DO UPDATE SET
                 messages_json = excluded.messages_json,
                 context_json = excluded.context_json,
                 quota = excluded.quota,
                 quota_date = excluded.quota_date,
                 updated_at = excluded.updated_at""",
            (
                session_id,
                json.dumps(messages, ensure_ascii=False),
                json.dumps(context, ensure_ascii=False),
                quota,
                quota_date,
                now,
                now,
            ),
        )
