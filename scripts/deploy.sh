#!/bin/bash
# ============================================================
# 风水算命大师 - 一键部署脚本
# 用法: bash scripts/deploy.sh [weapp|tt|all]
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PLATFORM="${1:-all}"

echo "=========================================="
echo "  风水算命大师 - 一键部署"
echo "  平台: $PLATFORM"
echo "=========================================="
echo ""

# 1. 部署后端
echo "========== 后端部署 =========="
bash "$SCRIPT_DIR/deploy-backend.sh"
echo ""

# 2. 构建前端
echo "========== 前端构建 =========="
bash "$SCRIPT_DIR/deploy-frontend.sh" "$PLATFORM"
echo ""

echo "=========================================="
echo "  全部部署完成！"
echo "=========================================="
echo ""
echo "后端服务:"
echo "  接口: http://localhost:8000/api/v1"
echo "  日志: tail -f /tmp/fengshui-backend.log"
echo "  停止: kill \$(cat /tmp/fengshui-backend.pid)"
echo ""
echo "前端产物:"
if [ "$PLATFORM" = "weapp" ] || [ "$PLATFORM" = "all" ]; then
    echo "  微信: 用微信开发者打开 frontend/ 目录"
fi
if [ "$PLATFORM" = "tt" ] || [ "$PLATFORM" = "all" ]; then
    echo "  抖音: 用抖音开发者打开 frontend/ 目录"
fi
echo ""
