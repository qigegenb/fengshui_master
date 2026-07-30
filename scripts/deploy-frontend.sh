#!/bin/bash
# ============================================================
# 风水算命大师 - 前端构建脚本
# 用法: bash scripts/deploy-frontend.sh [weapp|tt|all]
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
PLATFORM="${1:-all}"

echo "=========================================="
echo "  风水算命大师 - 前端构建"
echo "=========================================="

cd "$FRONTEND_DIR"

# 检查依赖
if [ ! -d "node_modules" ]; then
    echo "[准备] 安装依赖..."
    npm install
fi

build_weapp() {
    echo "[构建] 微信小程序..."
    npm run build:weapp
    echo "  ✅ 产物: frontend/dist/"
    ls -lh dist/pages/index/index.js 2>/dev/null | awk '{print "  大小:", $5, "时间:", $6, $7, $8}'
}

build_tt() {
    echo "[构建] 抖音小程序..."
    npm run build:tt
    echo "  ✅ 产物: frontend/dist-tt/"
    ls -lh dist-tt/pages/index/index.js 2>/dev/null | awk '{print "  大小:", $5, "时间:", $6, $7, $8}'
}

case "$PLATFORM" in
    weapp)
        build_weapp
        ;;
    tt)
        build_tt
        ;;
    all)
        build_weapp
        echo ""
        build_tt
        ;;
    *)
        echo "未知平台: $PLATFORM"
        echo "用法: $0 [weapp|tt|all]"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "  构建完成！"
echo "  微信: 用微信开发者工具打开 frontend/"
echo "  抖音: 用抖音开发者工具打开 frontend/"
echo "=========================================="
