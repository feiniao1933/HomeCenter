# 智能家庭面板 · 使用说明

## 🌐 Web UI 访问
```bash
http://127.0.0.1:8086/web-panel/index.html
```

## 📡 API 端点
| Path | Method | 说明 |
|------|--------|------|
| `/api/health` | GET | 健康检查 |
| `/api/lamp/status` | GET | 获取台灯状态 |
| `/api/lamp/on` | POST | 打开 |
| `/api/lamp/off` | POST | 关闭 |
| `/api/lamp/brightness/<N>` | POST | 设置亮度 (0-255) |

## 🚀 启动服务
```bash
./scripts/start-panel.sh
```

## 🎓 方案总结

### ✅ Python Flask 桥接（推荐 MVP）
- 无需 HomeBridge，无 sudo 依赖
- 直接使用 MiIOProtocol(ip)创建连接
- 端口 8086 本地 API
- Web UI 面板集成

### 📊 架构
```
用户 ←→ Web Panel (index.html) ←→ Flask Bridge/API ←→ MiIOProtocol ←→ 米家设备
    HTTP/HTTPS          REST JSON             UDP 54422      局域网控制
```

### 📁 文件结构
```
HomeCenter/
├─ api/
│  ├─ bridge-flask.py          Flask API 服务
│  ├─ tools/lamp.py            台灯控制类
├─ web-panel/
│  └─ index.html               Web UI 界面
└─ scripts/
   └─ start-panel.sh           启动脚本
```