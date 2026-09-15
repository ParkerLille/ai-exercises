import pytest

from app.services.mistake_service import MistakeService
from app.services.study_service import StudyService


@pytest.mark.asyncio
async def test_mistake_aggregates_repeated_wrong_answers():
    service = MistakeService()
    question = {"id": "q1", "stem": "题目", "knowledge_point": "函数", "answer": ["A"]}

    await service.record_answer("u1", question, ["B"])
    item = await service.record_answer("u1", question, ["C"])

    assert item.wrong_count == 2
    assert len(await service.list("u1")) == 1


@pytest.mark.asyncio
async def test_correct_answer_marks_mistake_mastered():
    service = MistakeService()
    question = {"id": "q1", "stem": "题目", "knowledge_point": "函数", "answer": ["A"]}
    await service.record_answer("u1", question, ["B"])

    item = await service.record_answer("u1", question, ["A"])

    assert item.correct_count == 1
    assert item.status == "mastered"


@pytest.mark.asyncio
async def test_study_task_completion_is_idempotent():
    service = StudyService()
    task = await service.create_task("u1", "错题复习")

    first = await service.complete_task("u1", task.id)
    second = await service.complete_task("u1", task.id)

    assert first.completed_question_count == 1
    assert second.completed_question_count == 1


@pytest.mark.asyncio
async def test_mistake_detail_and_practice_return_owned_question_snapshots():
    service = MistakeService()
    questions = [
        {
            "id": f"q{index}",
            "type": "single",
            "stem": f"题目 {index}",
            "options": [{"key": "A", "text": "答案"}, {"key": "B", "text": "干扰项"}],
            "answer": ["A"],
            "explanation": "讲解",
            "knowledge_point": "知识点",
            "difficulty": "easy",
        }
        for index in range(1, 4)
    ]
    for question in questions:
        await service.record_answer("u1", question, ["B"])

    item = await service.detail("u1", service.fingerprint(questions[0]))
    quiz = await service.practice("u1", [service.fingerprint(question) for question in questions], 3)

    assert item.question["id"] == "q1"
    assert quiz.user_input == "错题专项复习"
    assert [item.id for item in quiz.questions] == ["q1", "q2", "q3"]


@pytest.mark.asyncio
async def test_study_plan_update_persists_the_current_plan():
    service = StudyService()

    plan = await service.update_plan("u1", 12, True, "20:00")

    assert plan.target_question_count == 12
    assert plan.reminder_enabled is True
    assert plan.reminder_time == "20:00"
    assert await service.current_plan("u1") == plan
