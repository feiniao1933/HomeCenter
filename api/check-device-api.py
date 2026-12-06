#!/usr/bin/env python
"""HomeCenter · miio Device 用法检查"""

print("正在检查 miio.Device 属性...")

from miio import Device

# 检查 Device 有哪些公共属性/方法
public_members = [m for m in dir(Device) if not m.startswith('_')]
print("\nDevice 公共成员:", public_members[:20])

# 检查是否可以创建实例
try:
    d = Device()
    print(f"\n✅ Device 实例可用，对象类型：{type(d)}")
except Exception as e:
    print(f"\n⚠️  错误：{e}")

print("\n查看设备发现 API...")
from miio.discovery import Discovery
print("Discovery 可用:", hasattr(Discovery, 'start'))