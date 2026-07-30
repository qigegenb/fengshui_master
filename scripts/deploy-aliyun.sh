#!/bin/bash
# ============================================================
# 阿里云服务器部署脚本 - 风水算命后端
# 使用方法：在阿里云服务器上执行此脚本
# ============================================================

set -e

echo "=========================================="
echo "  风水算命后端 - 阿里云部署脚本"
echo "=========================================="

# 配置变量
APP_NAME="fengshui-backend"
APP_DIR="/opt/fengshui"
PYTHON_VERSION="3.11"
SERVICE_PORT=8000

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 1. 系统依赖安装
log_info "安装系统依赖..."
if command -v apt-get &> /dev/null; then
    # Ubuntu/Debian
    sudo apt-get update
    sudo apt-get install -y python3 python3-pip python3-venv nginx git curl
elif command -v yum &> /dev/null; then
    # CentOS/RHEL/Alibaba Cloud Linux
    sudo yum install -y epel-release
    sudo yum install -y python3 python3-pip nginx git curl
else
    log_error "不支持的系统，请手动安装 Python3、Nginx、Git"
    exit 1
fi

# 检查 Python 版本
python3 --version || { log_error "Python3 未安装"; exit 1; }

# 2. 创建应用目录
log_info "创建应用目录: $APP_DIR"
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR

# 3. 复制项目文件（如果在本地执行）
if [ -d "../backend" ]; then
    log_info "复制项目文件..."
    rsync -av --exclude='.venv' --exclude='__pycache__' --exclude='.pytest_cache' ../backend/ $APP_DIR/
else
    log_warn "当前目录不是项目根目录，请手动将项目文件上传到 $APP_DIR"
    log_warn "可使用: scp -r backend/* user@your-server:$APP_DIR/"
fi

cd $APP_DIR

# 4. 创建虚拟环境
log_info "创建 Python 虚拟环境..."
python3 -m venv .venv
source .venv/bin/activate

# 5. 安装依赖
log_info "安装 Python 依赖..."
pip install --upgrade pip
pip install -r requirements.txt 2>/dev/null || pip install -e .

# 如果 requirements.txt 不存在，从 pyproject.toml 生成
if [ ! -f requirements.txt ]; then
    pip install uv
    uv pip compile pyproject.toml -o requirements.txt
    pip install -r requirements.txt
fi

# 6. 创建 .env 配置文件（如果不存在）
if [ ! -f .env ]; then
    log_info "创建 .env 配置文件..."
    cat > .env << 'EOF'
# === LLM 配置 ===
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-v4-pro
LLM_MODEL_FAST=deepseek-chat
LLM_MODEL_PRO=deepseek-v4-pro

# === API 配置 ===
API_KEY=your-api-key-here
EOF
    log_warn "请编辑 .env 文件，填入真实的 API Key"
fi

# 7. 创建 Systemd 服务
log_info "创建系统服务..."
sudo tee /etc/systemd/system/${APP_NAME}.service > /dev/null << EOF
[Unit]
Description=Fengshui Backend API Service
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/.venv/bin"
ExecStart=$APP_DIR/.venv/bin/uvicorn fengshui.api.main:app --host 0.0.0.0 --port $SERVICE_PORT --workers 4
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 8. 启动服务
log_info "启动服务..."
sudo systemctl daemon-reload
sudo systemctl enable ${APP_NAME}
sudo systemctl restart ${APP_NAME}

# 9. 配置 Nginx 反向代理
log_info "配置 Nginx..."
sudo tee /etc/nginx/conf.d/${APP_NAME}.conf > /dev/null << EOF
server {
    listen 80;
    server_name _;  # 替换为你的域名，如 api.fengshui.com

    location / {
        proxy_pass http://127.0.0.1:$SERVICE_PORT;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 超时配置
        proxy_connect_timeout 60s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }

    # 静态文件（如有）
    location /static {
        alias $APP_DIR/static;
        expires 30d;
    }
}
EOF

# 10. 启动 Nginx
sudo nginx -t && sudo systemctl restart nginx
sudo systemctl enable nginx

# 11. 配置防火墙
log_info "配置防火墙..."
if command -v ufw &> /dev/null; then
    sudo ufw allow 80/tcp
    sudo ufw allow 443/tcp
    sudo ufw allow 22/tcp
elif command -v firewall-cmd &> /dev/null; then
    sudo firewall-cmd --permanent --add-service=http
    sudo firewall-cmd --permanent --add-service=https
    sudo firewall-cmd --reload
fi

# 12. 检查服务状态
log_info "=========================================="
log_info "部署完成！"
log_info "=========================================="
echo ""
echo "服务状态："
sudo systemctl status ${APP_NAME} --no-pager -l | head -10
echo ""
echo "Nginx 状态："
sudo systemctl status nginx --no-pager | head -5
echo ""
echo "=========================================="
echo "后续步骤："
echo "1. 编辑 .env 文件填入真实 API Key"
echo "   sudo nano $APP_DIR/.env"
echo ""
echo "2. 配置域名（可选）："
echo "   - 在阿里云域名控制台添加 A 记录指向服务器 IP"
echo "   - 修改 Nginx 配置中的 server_name"
echo ""
echo "3. 配置 HTTPS（推荐）："
echo "   sudo yum install -y certbot python3-certbot-nginx  # CentOS"
echo "   sudo apt install -y certbot python3-certbot-nginx  # Ubuntu"
echo "   sudo certbot --nginx -d your-domain.com"
echo ""
echo "4. 在微信公众平台配置 request 合法域名"
echo "=========================================="
