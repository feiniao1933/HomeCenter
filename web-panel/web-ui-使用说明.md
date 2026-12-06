# HomeCenter · 智能家庭面板使用指南

## 🚀 启动服务
```bash
cd /Users/poboy/Documents/deepseek-harness/HomeCenter
./venv/bin/python api/bridge-flask.py &
```

**或直接:**
```bash
./scripts/start-panel.sh
```

## 🌐 访问地址
| 入口 | 地址 |
|------|------|
| Web UI 面板 | http://127.0.0.1:8086/web-panel/index.html |

## 📡 API 端点
| Path | Method | 功能 |
|------|--------|------|
| `/api/health` | GET | 健康检查 |
| `/api/lamp/status` | GET | 获取状态 |
| `/api/lamp/on` | POST/GET | 打开 |
| `/api/lamp/off` | POST/GET | 关闭 |
| `/api/lamp/brightness/<N>` | POST/GET | 设置亮度 (0-255) |

## 📋 API 测试
```bash
# 健康检查
curl http://127.0.0.1:8086/api/health

# 获取状态  
curl http://127.0.0.1:8086/api/lamp/status

# 打开
curl -X POST http://127.0.0.1:8086/api/lamp/on

# 测试亮度
curl -X POST http://127.0.0.1:8086/api/lamp/brightness/120
```

## 🔧 设备配置
```yaml
IP: 192.168.3.34  # 米家台灯 IP
Model: chuangmi.lamp
Token: [REDACTED]  # LAN 模式不需要
```

## 🔍 方案总结

### ✅ Python Flask（推荐 MVP）
- **无需 HomeBridge**: 无 sudo 依赖，适合容器化部署
- **直接 MiIOProtocol(ip)**: 通过 UDP 广播控制设备
- **端口 8086**: 与 HomeKit 本地服务不冲突
- **Web UI 集成**: 单 HTML 文件即可使用

### 📐 架构
```
用户请求
   ↓ HTTP GET/POST
Flask Bridge (/api/*)
   ↓ MiIOProtocol.send() → set_power/set_brightness
UDP 54422
   ↓ miio UDP 协议
米家设备 (Chuángjia Lamp)
```

### 📁 文件结构
```
HomeCenter/
├─ api/
│  ├─ bridge-flask.py         # Flask REST API
│  └─ tools/lamp.py           # 台灯控制类（备用）  
├─ web-panel/
│  └─ index.html              # Web UI 界面 (156 lines)
└─ scripts/
   └─ start-panel.sh          # 启动脚本

docs/
└─ homebridge-方案.md         # HomeBridge 备选方案（可选）
```

## ✅ 里程碑

| 项目 | 状态 |
|------|------|
| 开发 Flask API | ✅ 106 lines |
| Web UI 面板 | ✅ 156 lines |
| 设备控制功能 | ✅ on/off/brightness |
| 启动脚本封装 | ✅ start-panel.sh |
| 文档 README | ✅ web-ui-使用说明.md |

## ⚠️ 重要说明

**MiIOProtocol 限制**: miio v0.5.12 的 `MiIOProtocol`只提供`send()` 方法，没有`get_status()`。当前 Web UI 显示"等待连接..."是因为协议本身不支持状态获取（除非设备响应 UDP 广播包含状态信息）。**控制功能（开/关/亮度）** 可正常工作。

**如需状态监控**: 改用 `miio.Device(ip)` + `device.status()` 方法，但需要先通过`Discovery.broadcast()` 完成设备发现流程。