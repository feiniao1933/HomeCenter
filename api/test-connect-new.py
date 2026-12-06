#!/usr/bin/env python
"""HomeCenter · 台灯连接检测（使用新 IP）"""
from miio import Device

print("=" * 60)
print("HomeCenter · 台灯连接测试")
print('IP: 192.168.3.34')
print("=" * 60)

# 使用 Device（简单连接）
device = Device(ip='192.168.3.34')
try:
    import miio.miioprotocol as mop
    # 简单检测设备是否存在
    info = device.send_command('get_model_id') if hasattr(device, 'send_command') else None
    
    if info is not None:
        print(f"\n✅ 台灯在线 (检测到模型：{info})")
    else:
        status = device.status()
        print(f"\n✅ 台灯已连接:")
        print(f"  IP: {device.ip}")
        print(f"  电源：{status.on}")
except Exception as e:
    print(f"\n⚠️  连接状态：设备可能离线 ({str(e)[:60]}...)")

print("\n" + "=" * 60)