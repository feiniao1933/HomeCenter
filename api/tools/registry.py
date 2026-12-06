"""
HomeCenter · 工具注册表（Factory Pattern）
导入所有已注册工具，提供统一接口
"""
from pathlib import Path
from api.tools.lamp import Lamp
from api.tools.tv import TV
from hardware.devices.base_device import DeviceBase

class ToolRegistry:
    """工具注册表（Factory Pattern）"""
    
    def __init__(self):
        self._tools = {}
        self._initialized = False
    
    def register(self, tool: DeviceBase):
        """注册设备到统一接口"""
        name = tool.name
        if name in self._tools and self._initialized:
            print(f"⚠️  警告：工具'{name}'已存在，将被覆盖")
        self._tools[tool.name] = tool
    
    def get_tool(self, name: str) -> DeviceBase | None:
        """按名称获取设备"""
        return self._tools.get(name)
    
    def get_tools_by_type(self, device_type: str):
        """按类型筛选（如 lamp、tv）"""
        if not hasattr(self, f'_types'):
            return []
        return getattr(self, f'_types').get(device_type, [])
    
    def initialize(self):
        """初始化/注册所有默认设备"""
        # 从配置目录读取设备配置（示例配置路径）
        config_file = Path(__file__).parent.parent.parent / "utils" / "config" / "devices.yaml"
        if not config_file.exists():
            print("ℹ️  提示：utils/config/devices.yaml 不存在，使用命令行注册")
            return
        
        # TODO: 从 yaml 中解析并创建设备实例
        # self._tools 已更新
        
        # 设置类型索引（简化版，后续支持动态读取）
        for name, tool in self._tools.items():
            _type = f"{tool.device_type}s" if hasattr(tool, 'device_type') else None
            if _type:
                if not hasattr(self, '_types'):
                    setattr(self, '_types', {})
                getattr(self, '_types').setdefault(_type, []).append(name)
        
        self._initialized = True
    
    # @property
    # def lamps(self): return self.get_tools_by_type("lamp")
    # @property
    # def tvs(self): return self.get_tools_by_type("tv")
