#!/usr/bin/env python
"""简单直接测试 miio 能否连接到设备"""
from miio.discovery import Discovery
import asyncio

print("=" * 60)
print("简单连接测试 (使用 miioprotocol)")
print("=" * 60)

async def test():
    # 方法 1: Discovery 广播扫描
    print("\n=== 尝试方法 1: 广播发现 ===")
    d = Discovery(timeout=2)
    await d.start()
    
    if d.devices:
        for dev, info in list(d.devices.items()):
            print(f"✅ 发现设备 {dev}: {info.model}")
    else:
        print("未找到设备（可能是 IP 错误或设备离线）")
    
    # 方法 2: 直接连接指定设备
    print("\n=== 尝试方法 2: 已知 IP 连接 ===")
    ip = '192.168.3.34'
    import socket
    
    try:
        # TCP 健康检查
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('192.168.3.34', 80))
        print(f"TCP 端口 80: {'open' if result == 0 else 'closed (设备可能是 UDP-only miio) '}")
        
    except Exception as e:
        print(f"❌ 连接失败：{e}")

asyncio.run(test())