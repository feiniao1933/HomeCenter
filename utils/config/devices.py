"""设备配置加载器（YAML → Python 对象）"""
import yaml
from pathlib import Path
import sys

# 定义默认/空设备列表，避免未注册时报错
DEFAULT_LAMPS = None
DEFAULT_TV = None

def load_config(path: str | Path) -> dict:
    """载入设备配置"""
    if not path.exists():
        print(f"ℹ️  提示：配置文件不存在：{path}")
        # 返回空配置或示例
        return {}
    
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return cfg

def get_device_configs(cfg: dict):
    """从配置字典提取设备"""
    if not cfg:
        return None, None
    
    devices = cfg.get("devices", [])
    
    # 提取台灯
    lamps = [dev for dev in devices if dev.get("id") == "lamp"]
    # 提取电视
    tvs = [dev for dev in devices if dev.get("id") == "tv"]
    
    return lamps, tvs

# 示例配置（无真实设备时）
EXAMPLE_CONFIG = """
devices:
  - id: lamp
    name: "米家中台灯"
    type: miio_light
    ip: "192.168.31.60"
    token: null

tv:
  - id: tv
    name: "客厅电视"
    type: miot_tv
    ip: "192.168.31.2"
    token: null
"""