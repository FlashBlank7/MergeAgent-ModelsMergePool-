import heapq
import itertools
from typing import Optional, List
from enum import Enum
from entities import MergeTask
from entities import TaskPriority


class TaskQueueManager:
    def __init__(self):
        # heap 中的元素：(priority, enqueue_index, task)
        self._heap: List[tuple] = []

        # 全局递增计数器，保证 FIFO
        self._counter = itertools.count()

        # 当前正在运行的任务（用于 CUTIN）
        self.current_task: Optional[MergeTask] = None

    def add_task(self, task: MergeTask):
        """
        添加任务到队列
        """
        # TEMP 优先级暂不允许进入队列
        if task.priority == TaskPriority.TEMP:
            raise ValueError("TEMP priority task is not enabled yet.")

        enqueue_index = next(self._counter)
        task._enqueue_index = enqueue_index

        heapq.heappush(
            self._heap,
            (task.priority, enqueue_index, task)
        )
    

    def pop_task(self) -> Optional[MergeTask]:
        """
        取出下一个要执行的任务（不处理打断逻辑）
        """
        if not self._heap:
            return None

        _, _, task = heapq.heappop(self._heap)
        self.current_task = task
        return task

    def peek_task(self) -> Optional[MergeTask]:
        """
        查看下一个任务，但不弹出
        """
        if not self._heap:
            return None
        return self._heap[0][2]

    def should_preempt_current(self) -> bool:
        """
        判断是否需要 CUTIN 抢占当前任务
        """
        if self.current_task is None:
            return False

        if not self._heap:
            return False

        next_task: MergeTask = self._heap[0][2]

        # 只有 CUTIN 可以打断
        return (
            next_task.priority == TaskPriority.CUTIN and
            self.current_task.priority != TaskPriority.CUTIN
        )

    def preempt_current_task(self):
        """
        执行抢占逻辑（只负责队列层面的调度，不负责真正中断计算）
        """
        if not self.current_task:
            return

        # 被打断的任务重新入队（保持原优先级，但排到后面）
        interrupted_task = self.current_task
        self.current_task = None

        self.add_task(interrupted_task)

    def has_task(self) -> bool:
        return bool(self._heap)
    
    def status_self_check_preempt(self):
        if self.should_preempt_current():
            next_task = self._heap[0][2]
            print(f"Preempting current task {self.current_task.task_id} with higher priority task {next_task.task_id}")
            # 打断任务并重新入队
            self.preempt_current_task()
            # 执行新的任务
            # 等待实现
            

task_queue_manager = TaskQueueManager()