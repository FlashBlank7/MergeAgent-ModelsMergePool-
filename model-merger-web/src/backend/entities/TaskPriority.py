from enum import IntEnum

class TaskPriority(IntEnum):
    CUTIN = 0    # 最高优先级：插队 + 可打断
    SYSTEM = 1   # 系统级 / 实验关键任务
    COMMON = 2   # 默认任务
    TEMP = 3     # 预留，不启用
