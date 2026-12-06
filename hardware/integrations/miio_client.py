"""
米家设备适配器（python-miio）
接入 AirFresh/AirSwitch/Router 等
"""
from hardware.devices.base_device import DeviceBase

class MiIoDevice(DeviceBase):
    """米家通用设备"""
    
    def __init__(self, ip: str, device_type: str, token=None):
        super().__init__(ip, token)
        self.device_type = device_type
    
    @property
    def name(self) -> str: return f"米家_{self.device_type}"
    
    async def power_on(self):
        # TODO: 调用 miio client.set_power(True)
        await asyncio.sleep(0.1)  # 占位器
        return {"status": "on"}
    
    async def power_off(self):
        await asyncio.sleep(0.1)
        return {"status": "off"}
    
    async def run_command(self, command: str, **kwargs): ...
