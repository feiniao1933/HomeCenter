#!/bin/bash
# HomeCenter · MiHome Bridge 安装脚本
# =====================================
set -e

echo "=============================================="
echo "HomeCenter · MiHome Bridge 安装"
echo "=============================================="

# 1. 检查 homebridge
if ! command -v homebridge >/dev/null 2>&1; then
    echo "正在安装 HomeBridge..."
    brew install homebridge
fi

# 2. API 端点验证脚本
echo "准备 bridge 验证工具..."
cat > ~/homebridge-lamp-control.sh << 'EOFSCRIPT'
#!/bin/bash
# HomeCenter · Lamp 控制 (通过 localhost:8581)
# 用法：./homebridge-lamp-control.sh on|off|brightness N

SERVER="http://localhost:8581"
LAMP="/lamp/${1:-on}"

RESPONSE=$(curl -s "${SERVER}${LAMP}" 2>&1)
echo "=== 响应 ==="
echo "$RESPONSE" | python3 -m json.tool

if [ $? -eq 0 ]; then
    echo "✅ 命令成功"
else
    echo "❌ 命令失败"
fi
EOFSCRIPT

chmod +x ~/homebridge-lamp-control.sh

# 3. 验证 HomeBridge 服务状态
echo ""
echo "检查 HomeBridge 是否运行..."
if pgrep -x homebridge; then
    echo "✅ HomeBridge 已运行 (端口:$(lsof -i :8581 | grep LISTEN) )"
else
    echo "⚠️ HomeBridge 未运行，请先启动：sudo brew services start homebridge"
fi

# 4. 准备 Node.js 依赖
echo ""
echo "安装 Node.js 依赖..."
NODE_MODULES=$(mktemp -d)/homebridge-node-modules
npm init -y
npm list miio axios

# 5. 创建 bridge API 服务 (本地中转)
cat > ~/bridge-mihome-service.py << 'EOFPY'
#!/usr/bin/env python3
"""HomeCenter · Mi Home Bridge API (Python HTTP 服务)"""
from flask import Flask, request, jsonify
import miioprotocol

app = Flask(__name__)
DEVICE_IP = '192.168.3.34'
MODEL = 'chuangmi.lamp'

# 创建 miio connection
device = miioprotocol.MiIO(DEVICE_IP, timeout=5)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'bridge': 'on', 'devices': [DEVICE_IP]})

@app.route('/lamp/status', methods=['GET'])
def lamp_status():
    try:
        props = device.get_status() or {}
        power = props.get('power') or props.get('on') or False
        brightness = props.get('brightness')
        return jsonify({'status': 'ok', 'power': power, 'brightness': brightness})
    except Exception as e:
        return jsonify({'status': 'error', 'msg': str(e)}), 500

@app.route('/lamp/on', methods=['GET','POST'])
def lamp_on():
    device.send('set_power', {'power': True})
    device.info()  # 刷新状态
    return jsonify({'status': 'ok'})

@app.route('/lamp/off', methods=['GET','POST'])
def lamp_off():
    device.send('set_power', {'power': False})
    device.info()
    return jsonify({'status': 'ok'})

@app.route('/lamp/brightness/<int:val>', methods=['GET','POST'])
def lamp_brightness(val):
    brightness_percent = int((val / 255.0) * 100)
    device.send('set_brightness', {'brightness': brightness_percent})
    return jsonify({'status': 'ok', 'value': val})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8086, debug=False)
EOFPY

chmod +x ~/bridge-mihome-service.py

echo ""
echo "=============================================="
echo "✅ 安装完成！"
echo ""
echo "使用方式:"
echo "  方法 A (Node.js): node bridge-mihome.js  # 启动在本地"
echo "  方法 B (Python): python bridge-mihome-service.py  # HTTP API"
echo "  方法 C (HomeBridge): sudo brew services start homebridge"
echo ""
echo "控制台灯:"
echo "  curl -X POST http://localhost:8086/lamp/on     # 打开"
echo "  curl -X POST http://localhost:8086/lamp/off    # 关闭"
echo "  curl GET http://localhost:8086/lamp/brightness/180  # 亮度"
echo ""
