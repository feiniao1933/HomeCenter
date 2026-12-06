{
  "version": "1.0",
  "name": "HomeCenter · Mi Home Bridge",
  "description": "用 HomeBridge 中转 miio 设备到 HomeCenter API"
}

# =====================================
# HomeCenter · Mi Home Bridge 方案
# =====================================
# 架构:
#   米家 App → HomeBridge (HAP 协议) ←→ 第三方插件控制
#                              ↓
#                       Python 脚本 bridge-homebridge.py
#                              ↓
#                       HomeCenter API (FastAPI/Flask)
#

# =====================================
# 1. 安装 HomeBridge + MiHome 插件
# =====================================
# 方案 A (推荐): 用 Homebridge + Xiaomi Plugin
brew install homebridge
npm install -g homebridge
npm install -g @homebridge/xiaomi-apple  # 或 xiaomi-miio plugin

# 方案 B: 直接用 MiIO.js 暴露 API
# npm install miio
# node bridge-mihome.js

# =====================================
# 2. 创建 HomeBridge 配置 (optional)
# =====================================
# ~/.homebridge/config.json

{
  "bridge": {
    "name": "HomeBridge",
    "port": 8581,
    "pin": "031-45-159"
  },
  "description": "HomeCenter Mi Home Bridge",
  
  "platforms": [
    {
      "platform": "Xiaomi",
      "name": "Mi Home Platform",
      "token": "YOUR_MINA_TOKEN"  # 或省略用 LAN 发现
    }
  ]
}

# =====================================
# 3. 创建中转脚本 (桥接 miio 命令)
# =====================================
