#!/usr/bin/env python
"""HomeCenter · 快速设备扫描测试"""
import asyncio
from miio.discovery import Discovery

async def scan():
    d = Discovery(timeout=2)
    await d.start()
    
    print("\n✅ 发现设备:", len(d.devices))
    for device in list(d.devices.items())[:5]:
        model, display, manufacturer, _ = next(iter(device.values()))
        try:
            if model and display:
                print(f"  - {display} ({model})")
        except:
            print(f"  - Device found")

print("正在扫描...")
asyncio.run(scan())