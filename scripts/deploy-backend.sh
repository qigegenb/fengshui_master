#!/bin/bash
# ============================================================
# 风水算命大师 - 后端部署脚本
# 用法: bash scripts/deploy-backend.sh
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"
LOG_FILE="/tmp/fengshui-backend.log"
PID_FILE="/tmp/fengshui-backend.pid"
PORT=8000

echo "=========================================="
echo "  风水算命大师 - 后端部署"
echo "=========================================="

# 1. 停止旧进程
echo "[1/4] 停止旧进程..."
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    kill -9 "$OLD_PID" 2>/dev/null && echo "  已停止旧进程 PID=$OLD_PID" || true
    rm -f "$PID_FILE"
fi
# 兜底：按端口杀
lsof -ti:$PORT | xargs kill -9 2>/dev/null || true
echo "  端口 $PORT 已清理"

# 2. 检查 Python 环境
echo "[2/4] 检查 Python 环境..."
PYTHON="$BACKEND_DIR/.venv/bin/python"
if [ ! -f "$PYTHON" ]; then
    echo "  错误: 未找到 Python 虚拟环境 $PYTHON"
    echo "  请先运行: cd backend && uv sync"
    exit 1
fi
echo "  Python: $($PYTHON --version)"

# 3. 启动服务
echo "[3/4] 启动后端服务..."
cd "$BACKEND_DIR"
nohup $PYTHON -m uvicorn fengshui.api.main:app \
    --host 0.0.0.0 \
    --port $PORT \
    > "$LOG_FILE" 2>&1 &

NEW_PID=$!
echo $NEW_PID > "$PID_FILE"
echo "  服务已启动 PID=$NEW_PID"

# 4. 健康检查
echo "[4/4] 健康检查..."
sleep 3
HEALTH=$(curl -s http://localhost:$PORT/api/v1/health 2>/dev/null)
if echo "$HEALTH" | grep -q '"ok"'; then
    echo "  ✅ 服务正常运行"
    echo "  接口地址: http://localhost:$PORT/api/v1"
    echo "  日志文件: $LOG_FILE"
else
    echo "  ❌ 服务启动失败，请检查日志:"
    echo "  tail -20 $LOG_FILE"
    tail -20 "$LOG_FILE"
    exit 1
fi

echo ""
echo "=========================================="
echo "  部署完成！"
echo "  停止服务: kill \$(cat $PID_FILE)"
echo "  查看日志: tail -f $LOG_FILE"
echo "=========================================="
