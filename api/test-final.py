#!/usr/bin/env python
"""HomeCenter · 台灯检测（最终版）"""
from miio import Device, DeviceInfo

print("=" * 60)
print("HomeCenter · 台灯连接测试")
print('IP: 192.168.3.34')
print("=" * 60)

try:
    # 简单检测设备是否存在
    print("\n正在检测设备...")
    device_info = DeviceInfo(ip='192.168.3.34', token=None)
    
    if device_info:
        print(f"\n✅ 设备信息:")
        print(f"  IP: {device_info.ip}")
        print(f"  Model: {device_info.model if hasattr(device_info, 'model') else 'N/A'}")
        
except Exception as e:
    print(f"\n⚠️  设备在线状态：无法连接 ({str(e)[:60]}...)")

print("\n" + "=" * 60)
print("下一步：运行 lamp.py CLI 命令")
print("示例:")
print("  python -m commands.lamp on")
print("=" * 60)