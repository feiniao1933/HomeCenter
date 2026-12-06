# HomeCenter · API 工具层（简化后）

```
HomeCenter/
├── cli/          # 命令行工具（lamp, tv 等子命令）
│   └── commands/ # lamp.py | tv.py | discover.py
├── api/          # API/Agent 层
│   ├── tools/    # lamp.py | tv.py (工具注册表)
│   └── schedulers/# 任务调度器（待实现）
├── hardware/     # 硬件设备模块
│   ├── devices/  # base_device.py
│   └── integrations/# miio_client.py
└── utils/        # 工具/测试/文档
    └── config/   # devices.yaml | model.yml
```

---

## 🧩 API 设计

### tools/ 工具层

| 文件 | 职责 |
|------|------|
| lamp.py | 台灯控制（开关、亮度） |
| tv.py | 电视控制（开关、信道、音量） |
| registry.py | 统一注册表（Factory Pattern） |

### hardware/ 硬件层

| 文件 | 职责 |
|------|------|
| devices/base_device.py | Device 抽象基类 |
| integrations/miio_client.py | miio Adapter |

---

## ✅ P1·验收清单（简化后）

- [ ] 台灯可控：`cli/commands/lamp.py` + Tool Registry
- [ ] 电视可控：`cli/commands/tv.py` + ADB/miio 接入

---

*文档版本：v0.2.0 · 精简后仅保留核心 API*
