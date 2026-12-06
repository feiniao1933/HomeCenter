#!/usr/bin/env python
"""HomeCenter · miio Device 正确用法（测试连接）"""
from miio import Device

print("=" * 60)
print("miio Device 连接测试")
print(f"IP: 192.168.3.34")
print("=" * 60)

# 正确的 Device 创建方式（带 timeout）
device = Device(ip='192.168.3.34', timeout=5)

print(f"\n✅ 设备对象：{device.ip}")

async def test():
    try:
        # ✅ 正确调用方式 - get_properties()返回元组
        print("\n获取设备信息...")
        props = device.get_properties(['id', 'model', 'description', 'on', 'brightness'])
        
        if props:
            print(f"\n✅ 连接成功!")
            id_val = str(props[0]) or 'unknown'
            model = props[1] if len(props) > 1 else 'N/A'
            desc = props[2] if len(props) > 2 else 'N/A'
            on_state = bool(props[3]) if len(props) > 3 else False
            brightness = props[4] if len(props) > 4 else None
            
            print(f"  ID/Model: {id_val.split('|')[0]}")
            print(f"  电源：{on_state}")
            print(f"  亮度：{brightness}")
        else:
            print("\n⚠️ get_properties返回空 - 设备可能离线或需要 token")
    except Exception as e:
        print(f"\n❌ 错误：{str(e)[:120]}")

import asyncio
asyncio.run(test())

print("\n" + "=" * 60)