from dataclasses import dataclass
from uuid import uuid4


@dataclass
class StudyTask:
    id: str
    title: str
    status: str = "pending"
    completed_question_count: int = 0


@dataclass
class StudyPlan:
    id: str
    user_id: str
    target_question_count: int = 20
    completed_question_count: int = 0
    reminder_enabled: bool = False
    reminder_time: str | None = None


class StudyService:
    def __init__(self):
        self.tasks: dict[tuple[str, str], StudyTask] = {}
        self.plans: dict[str, StudyPlan] = {}

    async def create_task(self, user_id: str, title: str) -> StudyTask:
        task = StudyTask(id=str(uuid4()), title=title)
        self.tasks[(user_id, task.id)] = task
        return task

    async def complete_task(self, user_id: str, task_id: str) -> StudyTask:
        task = self.tasks[(user_id, task_id)]
        if task.status != "completed":
            task.status = "completed"
            task.completed_question_count = 1
        return task

    async def current_plan(self, user_id: str) -> StudyPlan:
        return self.plans.setdefault(user_id, StudyPlan(id=str(uuid4()), user_id=user_id))

    async def update_plan(self, user_id: str, target_question_count: int, reminder_enabled: bool, reminder_time: str | None = None) -> StudyPlan:
        if not 1 <= target_question_count <= 200:
            raise ValueError("本周目标题数必须在 1 到 200 之间")
        plan = await self.current_plan(user_id)
        plan.target_question_count = target_question_count
        plan.reminder_enabled = reminder_enabled
        plan.reminder_time = reminder_time if reminder_enabled else None
        return plan
