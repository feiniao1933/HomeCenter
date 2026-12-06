#!/usr/bin/env python
"""HomeCenter · 快速设备扫描测试（使用正确的 miio API）"""
import asyncio
from miio.discovery import Discovery

def run_scan():
    """扫描局域网 3 秒内"""
    d = Discovery(timeout=2)
    try:
        asyncio.run(d.start())
        print("\n✅ 扫描完成，发现设备:", len(d.devices))
        
        # 检查配置文件中的 IP
        import yaml
        with open('utils/config/devices.yaml') as f:
            cfg = yaml.safe_load(f)
        
        lamps = cfg.get('devices', [{}])[0].get('ip', '192.168.31.60') if cfg else '192.168.31.60'
        print(f"\n⚠️  台灯配置 IP: {lamps}")
        
        # 列出发现的设备
        for dev in d.devices.values():
            model_type = dev.get('model_type', str(dev)) if isinstance(dev, dict) else 'unknown'
            model = dev.get('model', '') if isinstance(dev, dict) else 'unknown'
            if model:
                print(f"  - {model}")
        
    except Exception as e:
        print(f"\n⚠️  扫描结果：{e}")

run_scan()