"""
HomeCenter · API 工具层——导入所有已注册工具
提供统一接口访问
"""
from api.tools.lamp import Lamp
from api.tools.tv import TV
from api.tools.registry import ToolRegistry

registry = ToolRegistry()

def get_tool(name: str):
    """返回指定设备工具"""
    if name == "lamp": return registry.get_tool("米家中台灯")
    elif name == "tv": return registry.get_tool("小米电视")
    