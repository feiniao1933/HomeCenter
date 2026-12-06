"""
HomeCenter · 任务调度器（定时/触发器）
用法示例：python -m api.schedulers.set_task --cmd "lamp on" --at "everyday 20:00"
"""
from pathlib import Path

class SchedulerError(Exception):
    pass

def register_task(name: str, trigger: str, callback: callable):
    """注册任务（伪代码，后续用 APScheduler 或 cron）"""
    print(f"[Schedule] 已注册：{name} @ {trigger}")
    
    if trigger == "everyday 20:00":
        # TODO: 集成定时调度逻辑
        pass

def list_tasks():
    """列出已注册任务"""
    return []
