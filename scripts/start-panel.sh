#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVICE_FILE="$SCRIPT_DIR/bridge-flask.py"
LOG_FILE="$SCRIPT_DIR/bridge-service.log"
PID_FILE="$SCRIPT_DIR/.bridge.pid"

echo "==================================================="
echo "HomeCenter · 智能家庭面板服务启动"
echo "==================================================="

# 清理可能存在的旧进程
pkill -f "bridge-flask.py" 2>/dev/null || true
sleep 1

# 确保 Python 环境准备就绪
cd "$SCRIPT_DIR"
if [ ! -d "$SCRIPT_DIR/venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv "$SCRIPT_DIR/venv" || echo "venv 已存在"
fi

# 检查 pip  
if [ ! -f "$SCRIPT_DIR/venv/bin/pip" ]; then
    mkdir -p "$SCRIPT_DIR/venv/bin" && touch "$SCRIPT_DIR/venv/bin/pip"
fi

# 启动服务（后台运行）
./venv/bin/python api/bridge-flask.py > "$LOG_FILE" 2>&1 &
PID=$!
echo $PID > "$PID_FILE"

# 等待服务启动
sleep 4

# 健康检查（纯 bash）
HEALTH=$(curl -s http://127.0.0.1:8086/api/health 2>/dev/null || echo "error")
if echo "$HEALTH" | grep -q "ok"; then
    echo "✅ 服务已启动 (PID: $PID)"
    echo "   访问地址：http://127.0.0.1:8086"
    echo ""
    echo "API 端点:"
    echo "   GET /api/health - 健康检查"
    echo "   GET /api/lamp/status - 获取状态"  
    echo "   POST /api/lamp/on - 打开灯光"
    echo "   POST /api/lamp/off - 关闭灯光"
    echo "   POST /api/lamp/brightness/<N> - 设置亮度"
    echo ""
    echo "   Web UI: http://127.0.0.1:8086/web-panel/index.html"
else
    echo "服务可能启动失败，请查看日志:"
fi

# 显示最后几行日志
tail -5 "$LOG_FILE" 2>/dev/null || echo "启动中..."
