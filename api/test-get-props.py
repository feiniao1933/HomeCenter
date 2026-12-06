#!/usr/bin/env python
from miio import Device

device = Device(ip='192.168.3.34')

# 获取所有可用属性（不带参数会返回默认状态列表）
props = device.get_properties() or []
if props:
    print(f"get_properties返回{len(props)}个项目:")
    for i, p in enumerate(props[:6]):
        print(f"  [{i}] {type(p).__name__} = {p}")

# 尝试另一种调用
print("\n--- 尝试 get_properties(['on', 'brightness']) ---")
try:
    props2 = device.get_properties(['on', 'brightness']) or []
    print(f"props2 类型={type(props2)}, 长度={len(props2) if props2 else 0}")
except Exception as e:
    print(f"错误：{e}")

print("\n--- 直接用 info() ---")
try:
    # info 返回 DeviceInfo 对象或 None
    info = device.info()
    print(f"info 类型={type(info)}")
    if hasattr(info, '__dict__'): print(f"info.__dict__: {info.__dict__}")
except Exception as e:
    print(f"info() 错误：{e}")
