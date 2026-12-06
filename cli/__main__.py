"""
HomeCenter · CLI 命令行工具（lamp, tv, schedule 等子命令）
"""
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent.parent.parent
CLI_ENTRY = PROJECT_ROOT / "cli/__main__.py" if (PROJECT_ROOT / "cli/__main__.py").exists() else None

def main():
    version = "0.1.0"
    print(f"HomeCenter CLI v{version}")
    if CLI_ENTRY:
        print(f"运行：python -m {CLI_ENTRY.name}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
