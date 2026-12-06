#!/usr/bin/env python
"""miio 广播扫描 - 查找局域网内所有支持 miio 的设备"""
import asyncio
from miio.discover import Discovery

print("=" * 60)
print("miio 广播扫描 (Discovery)")
print("=" * 60)

async def scan_network():
    """在局域网中扫描所有支持 miio 的設備"""
    d = Discovery(timeout=2)
    print("\n发送 UDP 广播到 192.168.0.0/24...")
    
    try:
        await d.start()
        
        print(f"\n✅ 发现设备：{len(d.devices)}")
        
        for device, info in list(d.devices.items())[:5]:
            print(f"  - {info.get('id', 'unknown')}")
            
    except Exception as e:
        print(f"\n⚠️ 扫描异常：{e}")

print("正在扫描...")
asyncio.run(scan_network())
