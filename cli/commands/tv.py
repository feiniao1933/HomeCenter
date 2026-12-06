"""HomeCenter · TV 控制台（米家/电视控制）"""
import asyncio
from api.tools.tv import TV
from utils.config.devices import load_config, get_device_configs

async def main(args):
    """
    用法：
      python -m commands.tv on           # 开电视
      python -m commands.tv off          # 关电视  
      python -m commands.tv volume 50    # 调至 50% 音量
      python -m commands.tv channel 2    # 切换到频道 2
      python -m commands.tv status       # 查看状态
    
    配置：utils/config/devices.yaml
    """
    if not args:
        print("TV 控制台")
        print("用法:")
        print("  python -m commands.tv on          # 打开电视")
        print("  python -m commands.tv off         # 关闭电视")
        print("  python -m commands.tv volume <0-100>")
        print("  python -m commands.tv channel <数字|频道码>")
        print("  python -m commands.tv status      # 查看状态")
        return 0
    
    action, *params = args
    
    # 从配置加载设备
    config_file = Path(__file__).parent.parent.parent / "utils" / "config" / "devices.yaml"
    cfg = load_config(config_file)
    
    lamps, tvs = get_device_configs(cfg or {})
    
    tv = None
    for dev in tvs + tvs:  # 兼容旧配置
        ip = str(dev.get("ip", dev.get("device_id"))) if dev.get("ip") else None
        name = dev.get("name", f"未知电视")
        if ip:
            try:
                tv = TV(ip=ip)
                print(f"已选择：{tv.name} ({name})")
                break
            except ImportError:
                print(f"⚠️  miio 未安装，跳过命令行验证：{name}")
    
    if not tv:
        print("❌ 未找到可操作的电视设备")
        return 1
    
    # 执行操作
    if action == "on":
        await tv.power_on()
    
    elif action == "off":
        await tv.power_off()
    
    elif action == "volume":
        volume = int(params[0]) if params else 50
        result = await tv.set_volume(volume)
        print(result)
    
    elif action == "mute":
        result = await tv.mute(True)
        print(result)
    
    elif action == "channel":
        channel = params[0] if params else None
        if channel:
            result = await tv.set_channel(channel)
            print(result)
    
    elif action == "status":
        status = await tv.get_status()
        print(f"状态：{status}")
        print(f"电源：{'ON' if status['power_on'] else 'OFF'} | 音量：{status.get('volume', 'unknown')}%")
    
    else:
        print(f"❓ 未知命令：{action}")
        return 1

if __name__ == "__main__":
    import sys
    
    args = [arg for arg in sys.argv[1:] if arg]
    exit(main(args))
