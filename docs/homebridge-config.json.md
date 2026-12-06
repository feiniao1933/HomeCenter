# HomeCenter · Mi Home Bridge 配置 (完整方案)
# =====================================
# 
# 架构说明:
#   米家台灯 (miio协议) ←→ HomeBridge中转层 ←→ Python API/智能家居 App
#
# 安装步骤:
# =====================================
# 1. HomeBridge (基础)
# brew install homebridge
# sudo npm install homebridge -g
# 
# 2. Mi Home 插件 (可选，用于 HAP 兼容)
# brew install nodejs
# npm install -g @homebridge/xiaomi-miio
# # 或直接用现有插件
# 
# 3. Bridge 脚本 (本地中转)
# 放置 bridge-mihome.js 到 ~
# npm install miio axios homebridge
# node bridge-mihome.js

# =====================================
# 4. HomeBridge config.json

--- ~/.homebridge/config.json ---
{
  "bridge": {
    "name": "HomeCenter-Bridge",
    "port": 8581,
    "pin": "031-45-159"
  },
  "description": "HomeBridge Mi Home Plugin - 中转 miioprotocol 到 HAP", 
  
  "platforms": [
    {
      "platform": "XiaomiMiIO",
      "name": "Mi Home Platform",
      "token": null,  # 省略，用 LAN discovery (IP 模式)
      "devices": [
        {
          "id": "lamp001",
          "model": "chuangmi.lamp",
          "ip": "192.168.3.34"
        }
      ]
    }
    // 其他设备类似添加...
  ]
}
