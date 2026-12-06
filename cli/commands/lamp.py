"""HomeCenter · Lamp 控制台（米家设备）"""
import asyncio
from api.tools.lamp import Lamp
from utils.config.devices import load_config, get_device_configs

async def main(args):
    """
    用法：
      python -m commands.lamp on          # 开灯
      python -m commands.lamp off         # 关灯
      python -m commands.lamp brightness 50  # 调至 50%
      python -m commands.lamp status      # 查看状态
    
    配置：utils/config/devices.yaml
    """
    if not args:
        # 列出可用命令
        print("Lamp 控制台")
        print("用法:")
        print("  python -m commands.lamp on          # 开灯")
        print("  python -m commands.lamp off         # 关灯")
        print("  python -m commands.lamp brightness <0-100>")
        print("  python -m commands.lamp status      # 查看状态")
        
        # 尝试加载配置
        config_file = Path(__file__).parent.parent.parent / "utils" / "config" / "devices.yaml"
        cfg = load_config(config_file)
        
        if cfg and cfg.get("devices"):
            lamps, _ = get_device_configs(cfg)
            for dev in lamps:
                print(f"\n设备：{dev.get('name', dev.get('id'))} ({dev.get('ip')})")
            
            return 0
        
        print("\nℹ️  提示：配置文件不存在或未找到设备")
        return 1
    
    action, *params = args
    
    # 尝试从配置中获取设备
    config_file = Path(__file__).parent.parent.parent / "utils" / "config" / "devices.yaml"
    cfg = load_config(config_file)
    
    lamps, tvs = get_device_configs(cfg or {})
    
    lamp = None
    for dev in lamps + tvs:  # 兼容旧配置（lamps 或 tv）
        ip = str(dev.get("ip", dev.get("device_id"))) if dev.get("ip") else None
        name = dev.get("name", f"未知设备")
        if ip:
            try:
                lamp = Lamp(ip=ip)
                print(f"已选择：{lamp.name} ({name})")
                break
            except ImportError:
                print(f"⚠️  miio 未安装，跳过命令行验证：{name}")
    
    if not lamp:
        print("❌ 未找到可操作的台灯设备")
        return 1
    
    # 执行操作
    if action == "on":
        await lamp.turn_on(params[0] if params else 100)
    
    elif action == "off":
        await lamp.turn_off()
    
    elif action == "brightness":
        brightness = int(params[0]) if params else 100
        result = await lamp.set_brightness(brightness)
        print(result)
    
    elif action == "status":
        status = await lamp.get_status()
        print(f"状态：{status}\n亮：{status['status']} | 亮度：{status['brightness']}")
    
    else:
        print(f"❓ 未知命令：{action}")
        return 1

if __name__ == "__main__":
    import sys
    
    args = [arg for arg in sys.argv[1:] if arg]
    exit(main(args))  # 直接执行（非 async）
