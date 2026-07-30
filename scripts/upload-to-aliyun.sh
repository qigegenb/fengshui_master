#!/bin/bash
# ============================================================
# 上传后端代码到阿里云服务器
# 使用方法：在本地执行 ./upload-to-aliyun.sh <服务器IP> [用户名]
# ============================================================

set -e

# 参数检查
if [ -z "$1" ]; then
    echo "用法: $0 <服务器IP> [用户名]"
    echo "示例: $0 47.100.xxx.xxx root"
    exit 1
fi

SERVER_IP=$1
SERVER_USER=${2:-root}
REMOTE_DIR="/opt/fengshui"
LOCAL_DIR="$(cd "$(dirname "$0")/../backend" && pwd)"

echo "=========================================="
echo "  上传后端代码到阿里云"
echo "=========================================="
echo "服务器: ${SERVER_USER}@${SERVER_IP}"
echo "本地目录: $LOCAL_DIR"
echo "远程目录: $REMOTE_DIR"
echo ""

# 创建远程目录
echo ">>> 创建远程目录..."
ssh ${SERVER_USER}@${SERVER_IP} "mkdir -p $REMOTE_DIR"

# 上传代码（排除不需要的文件）
echo ">>> 上传代码文件..."
rsync -avz --progress \
    --exclude='.venv' \
    --exclude='__pycache__' \
    --exclude='.pytest_cache' \
    --exclude='.test_plans' \
    --exclude='.ocr_tmp' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='dist' \
    "$LOCAL_DIR/" "${SERVER_USER}@${SERVER_IP}:${REMOTE_DIR}/"

echo ""
echo ">>> 上传完成！"
echo ""
echo "=========================================="
echo "后续操作："
echo ""
echo "1. SSH 登录服务器："
echo "   ssh ${SERVER_USER}@${SERVER_IP}"
echo ""
echo "2. 配置环境变量（首次部署）："
echo "   cd $REMOTE_DIR"
echo "   nano .env  # 填入 API Key"
echo ""
echo "3. 运行部署脚本："
echo "   cd /opt/fengshui"
echo "   bash scripts/deploy-aliyun.sh"
echo ""
echo "4. 或者手动启动服务："
echo "   cd $REMOTE_DIR"
echo "   python3 -m venv .venv"
echo "   source .venv/bin/activate"
echo "   pip install -e ."
echo "   uvicorn fengshui.api.main:app --host 0.0.0.0 --port 8000"
echo "=========================================="
