# HomeCenter · 硬件设备模块（简化后）

```text
hardware/
├── devices/     # Device 接口抽象（base_device.py）
└── integrations/# Adapter（miio，homekit 等）
```

---

## 🧱 Abstract Base Class

```python
# devices/base_device.py
class DeviceBase(ABC):
    def power_on(self) -> dict: ...
    def power_off(self) -> dict: ...
    def run_command(self, command: str, **kwargs)->dict: ...
```

---

## 🔌 Adapter 模式（热插拔）

- **miio Client**: python-miio（米家设备）
- **homekit Adapter**: Apple HomeKit 接入（待实现）

新增设备只需实现 `DeviceBase` + Adapter，无需修改上层代码。

---

*文档版本：v0.2.0 · 简化后仅保留核心硬件模块*
