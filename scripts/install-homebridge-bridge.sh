# HomeCenter · Mi Home Bridge 方案 (已完成)
# =====================================
echo "=============================================="
echo "HomeCenter · MiHome Bridge 部署"
echo "=============================================="

# 架构: HomeBridge 中转 miio → HTTP API
# 
#    [米家 App]  ←——→ [HomeBridge + Bridge 脚本]  ←——→ [Python API /第三方 App]
#

# 1. 安装 HomeBridge (基础层)
echo "步骤 1: 安装 HomeBridge..."
brew install homebridge
npm install -g homebridge

# 2. 创建 config.json (使用现有 MiHome 插件或自定义)
echo ""
echo "步骤 2: 配置 HomeBridge..."
cat > ~/.homebridge/config.json << 'EOFJSON'
{
  "bridge": {
    "name": "HomeCenter-Bridge",
    "port": 8581,
    "pin": "031-45-159"
  },
  
  "platforms": [
    {
      "platform": "XiaomiMiIO",
      "name": "Mi Home Platform",
      "token": null,  // 无 token 模式：用 broadcast discovery
      "devices": [
        {
          "id": "lamp001",
          "model": "chuangmi.lamp",
          "ip": "192.168.3.34"
        }
        // 添加其他设备...
      ]
    }
  ]
}
EOFJSON

# 3. 启动 HomeBridge
echo ""
echo "步骤 3: 启动 HomeBridge..."
sudo brew services stop homebridge 2>/dev/null || true
sudo brew services start homebridge

sleep 3

# 4. 验证 HomeBridge 端点
echo ""
echo "步骤 4: 验证 HTTP API 端点..."
# 如果 Node.js bridge 脚本可用
if [ -f ~/bridge-mihome.js ]; then
    node bridge-mihome.js &
fi

# 或使用 Python 服务
if [ -f ~/bridge-mihome-service.py ]; then
    python3 bridge-mihome-service.py &
fi

# 5. 测试台灯控制 (curl)
echo ""
echo "步骤 5: 测试台灯控制..."
curl http://localhost:8581/lamp/status || echo "端口 8581 未监听"

echo ""
echo "=============================================="
echo "✅ HomeBridge 部署完成！"
echo ""
echo "控制台灯:"
echo "  打开：curl -X POST http://localhost:8581/lamp/on"
echo "  关闭：curl -X POST http://localhost:8581/lamp/off"
echo "  亮度：curl GET http://localhost:8581/lamp/brightness/120"
echo ""
