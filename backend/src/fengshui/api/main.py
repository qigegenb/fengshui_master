"""FastAPI 应用入口。

包含路由注册、限流中间价、OpenAPI 文档。
"""

import time
from collections import defaultdict, deque
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from .routes import router
from .db import init_db

# 加载 .env 文件（backend/.env）
load_dotenv(Path(__file__).resolve().parents[3] / ".env")

# === 限流 ===

RATE_LIMIT_WINDOW = 60  # 秒
RATE_LIMIT_MAX = 30  # 每窗口最大请求数

_rate_log: dict[str, deque] = defaultdict(deque)


def _check_rate_limit(client_ip: str) -> bool:
    """简单滑动窗口限流。返回 True 表示放行。"""
    now = time.time()
    log = _rate_log[client_ip]
    # 清除过期记录
    while log and log[0] < now - RATE_LIMIT_WINDOW:
        log.popleft()
    if len(log) >= RATE_LIMIT_MAX:
        return False
    log.append(now)
    return True


def create_app() -> FastAPI:
    """创建 FastAPI 应用。"""
    app = FastAPI(
        title="风水算命核心引擎",
        description="确定性算法 + 智能体报告层，服务微信/抖音/小红书三小程序",
        version="0.1.0",
    )
    app.include_router(router, prefix="/api/v1")

    # 初始化 SQLite (建表, 幂等)
    init_db()

    # 限流中间件
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        if not request.url.path.startswith("/api/v1"):
            return await call_next(request)
        client_ip = request.client.host if request.client else "unknown"
        if not _check_rate_limit(client_ip):
            return Response(
                content='{"detail":"请求过于频繁，请稍后再试"}',
                status_code=429,
                media_type="application/json",
            )
        return await call_next(request)

    @app.get("/")
    async def root():
        return {"service": "fengshui-master", "docs": "/docs", "api": "/api/v1"}

    return app


app = create_app()
