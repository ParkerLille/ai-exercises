from app.models.quiz import AnswerRecord, Question
from app.models.report import ScoreSummary


def score_answers(
    questions: list[Question], records: list[AnswerRecord]
) -> ScoreSummary:
    question_ids = [question.id for question in questions]
    record_ids = [record.question_id for record in records]

    if len(set(question_ids)) != len(question_ids):
        raise ValueError("题目编号不能重复")
    if len(set(record_ids)) != len(record_ids):
        raise ValueError("每题只能有一条答题记录")
    if set(record_ids) != set(question_ids):
        raise ValueError("答题记录包含未知或缺失的题目编号")

    records_by_id = {record.question_id: record for record in records}
    correct_count = sum(
        set(records_by_id[question.id].selected_answers) == set(question.answer)
        for question in questions
    )
    total_count = len(questions)
    return ScoreSummary(
        correct_count=correct_count,
        total_count=total_count,
        accuracy=round(correct_count / total_count * 100, 2),
        xp=correct_count * 20,
        coins=correct_count * 5,
    )
