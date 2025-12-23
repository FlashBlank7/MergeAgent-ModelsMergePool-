from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    PROCESSING = "processing"


class MergeTask:
    def __init__(self, task_request: dict):
        self.task_id = task_request["task_id"]
        self.model_ids = task_request["model_ids"]
        self.output_dir = task_request["output_dir"]
        self.merge_config = task_request["merge_config"]

        self.priority: TaskPriority = task_request.get(
            "priority", TaskPriority.COMMON
        )

        # 由 TaskQueueManager 在入队时注入
        self._enqueue_index: int | None = None
        self._status = TaskStatus.PENDING

    @property
    def status(self):
        if self._status == TaskStatus.PENDING:
            return "任务等待中"
        elif self._status == TaskStatus.PROCESSED:
            return "任务完成"
        elif self._status == TaskStatus.PROCESSING:
            return "任务处理中"