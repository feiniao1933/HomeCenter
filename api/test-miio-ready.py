#!/usr/bin/env python
"""HomeCenter · miio 库可用性测试"""
import sys
sys.path.insert(0, '/Users/poboy/Documents/deepseek-harness/HomeCenter')

from hardware.integrations.miio_client import MiIoDevice

print("=" * 60)
print("HomeCenter · miio 可用性测试")
print(f"IP: 192.168.3.34")
print("=" * 60)

# 使用项目自己的 API 创建设备实例
device = MiIoDevice(ip='192.168.3.34', device_type='lamp', token=None)

def test_connection():
    try:
        # 尝试获取设备信息（会触发局域网发现）
        print(f"\n正在检测设备 192.168.3.34...")
        status = device.get_status()
        
        print(f"\n✅ 台灯已连接:")
        print(f"  IP: {device.ip}")
        print(f"  状态：{status.get('on') if status else '未知'}")
            
    except Exception as e:
        print(f"\n❌ 连接失败：{str(e)[:80]}...")
        
        # 显示完整错误
        import traceback
        traceback.print_exc()

print("\n正在检测设备...\n")
test_connection()

print("\n" + "=" * 60)