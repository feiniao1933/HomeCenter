#!/bin/bash
cd /Users/poboy/Documents/deepseek-harness/HomeCenter

echo "============================================="
echo "miio 设备扫描 (miioprotocol)"
echo "============================================="

python << EOF
import asyncio
from miio import Device, DeviceInfo

async def scan():
    try:
        device = Device(ip='192.168.3.34')
        
        if not device or not hasattr(device, 'info'):
            print("⚠️  Device 对象创建失败或无 info 属性")
            return
        
        info = device.info
        print(f"\n✅连接成功:")
        print(f"  设备 ID: {info.id}")
        print(f"  型号：{info.model}")
        print(f"  描述：{info.description}")
        
    except Exception as e:
        print(f"\n❌ Device(ip) 失败：{str(e)[:80]}")

asyncio.run(scan())
EOF

echo ""
echo "如果上述连接成功，说明 miio 工作正常"
echo "============================================="
