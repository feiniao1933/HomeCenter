"""HomeCenter · MVP 测试脚本"""
"""用法：python quickstart.py"""
import sys
from pathlib import Path

PROJECT = Path(__file__).parent.parent
api_dir = PROJECT / "api"
cli_commands = PROJECT / "cli" / "commands"
config_file = PROJECT / "utils" / "config" / "devices.yaml"

def main():
    """显示 MVP 进度"""
    print("=" * 60)
    print("HomeCenter · MVP 进度测试")
    print("=" * 60)
    
    checks = [
        # API 工具层
        ["API 封装", config_file, "存在配置"],
        
        # CLI 命令
        ["lamp 命令", cli_commands / "lamp.py", "lamp.py 文件存在"],
        ["tv 命令", cli_commands / "tv.py", "tv.py 文件存在"],
        
        # pyproject.toml
        ["依赖定义", PROJECT / "pyproject.toml", "pyproject.toml 存在"],
        
        # 设备接口
        ["Lamp 类定义", api_dir / "tools" / "lamp.py", "lamp.py 存在 Lamp 类"],
        ["TV 类定义", api_dir / "tools" / "tv.py", "tv.py 存在 TV 类"],
    ]
    
    for name, path_msg, desc in checks:
        status = "✅" if exists(path_msg) else "⏳"
        print(f"\n{name}：{status}  {desc}")
    
    print("\n" + "=" * 60)
    print("下一步（P1）:")
    print("- [ ] 替换 utils/config/devices.yaml 为你的设备 IP")
    print("- [ ] pip install python-miio (或在 Docker 中运行)")
    print("- [ ] python -m commands.lamp on 测试开灯")
    print("=" * 60)

def exists(path_str):
    """检查路径是否为文件"""
    path = Path(path_str)
    if not isinstance(path, str):
        return path
    try:
        return path.exists() and path.stat().st_size > 0
    except FileNotFoundError:
        return False

if __name__ == "__main__":
    main()