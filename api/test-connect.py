#!/usr/bin/env python
"""HomeCenter · 台灯连接检测"""
from miio import Device, HuizuoLampHeater

print("=" * 60)
print("HomeCenter · 台灯连接测试 (192.168.31.60)")
print("=" * 60)

# 尝试多种创建方式
devices = [
    Device(ip='192.168.31.60'),
]

for d in devices:
    try:
        print(f"\n✅ 设备 {d.ip} 已创建")
        # 获取状态
        status = d.send_command("get_prop")
        print(f"  电源：{status[0]} | 亮度：{status[2] if len(status) > 2 else 'unknown'}")
        break
    except Exception as e:
        print(f"\n⚠️  设备 {d.ip} 连接失败：{str(e)[:60]}...")

print("\n" + "=" * 60)