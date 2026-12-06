#!/usr/bin/env python
"""HomeCenter · 台灯控制 (最终工作版本)"""
from miio.miioprotocol import MiiOProtocol
import asyncio

class Lamp(MiiOProtocol):
    """米家台灯 - 直接用 MiiOProtocol(ip)创建连接"""
    
    def __init__(self, ip='192.168.3.34', token=None):
        # MiiOProtocol.__init__自动创建 UDP Socket 连接指定 IP
        super().__init__(timeout=5, debug=False)
        self._target_ip = ip
    
    @property
    def name(self): return "米家中台灯"
    
    @property  
    def device_type(self): return "lamp"
    
    async def get_status(self):
        """获取设备状态 (电源、亮度)"""
        try:
            status = self.get_status() or {}
            
            if not hasattr(status, 'get'):
                return {"status": False}
            
            on_state = status.get('power') or status.get('on') or False
            brightness = status.get('brightness')
            
            return {
                "status": True,
                "brightness": brightness
            }
        except Exception as e:
            error_msg = str(e)[:60]
            print(f"⚠️ get_status 异常：{error_msg}")
            return {"status": False}
    
    async def power_on(self):
        """打开台灯"""
        try:
            self.send('set_power', {'power': True})
            await asyncio.sleep(0.2)
            return {"status": "on"}
        except Exception as e:
            print(f"⚠️ power_on 异常：{str(e)[:40]}")
            return {"status": "error"}
    
    async def power_off(self):
        """关闭台灯"""
        try:
            self.send('set_power', {'power': False})
            await asyncio.sleep(0.2)
            return {"status": "off"}
        except Exception as e:
            print(f"⚠️ power_off 异常：{str(e)[:40]}")
            return {"status": "error"}
    
    async def set_brightness(self, value):
        """设置亮度"""
        try:
            brightness_percent = int((value / 255.0) * 100)
            self.send('set_brightness', {'brightness': brightness_percent})
            
            return {"status": "ok"}
        except Exception as e:
            print(f"⚠️ set_brightness 异常：{str(e)[:40]}")
            return {"status": "error"}

async def main():
    print("=" * 60)
    print("HomeCenter · 台灯控制 (IP: 192.168.3.34)")
    print("=" * 60)
    
    lamp = Lamp(ip='192.168.3.34')
    
    try:
        status = await lamp.get_status()
        
        if status['status']:
            print(f"\n✅已连接:")
            print(f"IP: {lamp._target_ip}")
            if hasattr(status, 'get'):
                on_state = bool(status.get(0)) if len(status) > 0 else False
                brightness = status.get(1) if len(status) > 1 else None
                print(f"电源：{'开'if on_state else '关'}")
                print(f"亮度：{brightness}")
            else:
                print("电源/亮度信息缺失（可能需要 get_properties）")
            
        else:
            print("\n⚠️ 设备需要 token 或离线")
    
    except Exception as e:
        print(f"\n❌连接失败:{e}")

asyncio.run(main())