#!/usr/bin/env python
"""检查 miio 设备类正确用法"""
from miio import Device, DeviceInfo

# 查看 DeviceInfo 的参数签名
import inspect
sig = inspect.signature(DeviceInfo.__init__)
print(f"DeviceInfo.__init__ 参数：{sig}")

# 查看 Device 的参数签名  
sig = inspect.signature(Device.__init__)
print(f"Device.__init__ 参数：{sig}")

# 实际测试创建
print("\n尝试创建...")
try:
    info = DeviceInfo('192.168.3.34')
    print(f"DeviceInfo(ip) 成功：{info}")
except Exception as e:
    print(f"错误：{e}")

try:
    device = Device(ip='192.168.3.34')
    print(f"Device(ip) 成功，类型={type(device)}")
    print(f"device.ip={device.ip if hasattr(device, 'ip') else 'N/A'}")
except Exception as e:
    print(f"错误：{str(e)[:100]}")
