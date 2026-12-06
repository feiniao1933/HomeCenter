#!/usr/bin/env python
"""HomeCenter · miio 连接测试（正确 API）"""
from miio import Device

print("=" * 60)
print("HomeCenter · miio 连接测试")
print(f"IP: 192.168.3.34")
print("=" * 60)

def test_connect():
    try:
        device = Device(ip='192.168.3.34')
        
        print(f"\n✅ 创建设备对象: {device.ip}")
        print(f"  - device_id: {device.device_id}")
        
        # 获取设备信息 - 使用 device.get_properties(['id','model','description'])
        print(f"\n正在调用 get_properties...")
        props = device.get_properties(['id', 'model', 'description', 'on', 'brightness'])
        
        if props:
            print(f"\n✅ 已获取设备信息:")
            # props 是元组 (id, model, description, manufacture, sub_type)
            id_val = props[0] if len(props) > 0 else 'unknown'
            model = props[1] if len(props) > 1 else 'N/A'
            desc = props[2] if len(props) > 2 else 'N/A'
            
            print(f"  - ID: {id_val}")
            print(f"  - Model: {model}")
            print(f"  - Description: {desc}")
        else:
            print("⚠️  get_properties 返回空")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)[:120]}...")
        import traceback
        traceback.print_exc()

print("\n开始检测...\n")
test_connect()

print("\n" + "=" * 60)