"""
HomeCenter · CLI commands
lamp, tv, schedule...
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_FILE = PROJECT_ROOT / "utils" / "config" / "devices.yaml"

def discover_devices():
    # 简单示例：列出设备配置
    if CONFIG_FILE.exists():
        print("📡 设备配置路径:", CONFIG_FILE)
    else:
        print("⚠️  未发现配置，请创建 utils/config/devices.yaml")
