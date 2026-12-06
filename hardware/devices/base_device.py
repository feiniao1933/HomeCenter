from abc import ABC, abstractmethod

class DeviceBase(ABC):
    """设备抽象基类"""
    
    def __init__(self, ip: str, token=None):
        self.ip = ip
        self.token = token
    
    @property
    @abstractmethod
    def name(self) -> str: pass
    
    @abstractmethod
    async def power_on(self) -> dict: pass
    
    @abstractmethod
    async def power_off(self) -> dict: pass
    
    @abstractmethod
    async def run_command(self, command: str, **kwargs)->dict: pass
