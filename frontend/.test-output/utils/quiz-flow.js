"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.elapsedDuration = elapsedDuration;
exports.appendAnswer = appendAnswer;
exports.buildReportPayload = buildReportPayload;
const scoring_1 = require("./scoring");
function elapsedDuration(startedAt, finishedAt) {
    return Math.max(0, finishedAt - startedAt);
}
function appendAnswer(session, question, selectedAnswers, durationMs) {
    return {
        quiz: session.quiz,
        records: [
            ...session.records,
            {
                question_id: question.id,
                selected_answers: selectedAnswers,
                is_correct: (0, scoring_1.isAnswerCorrect)(selectedAnswers, question.answer),
                duration_ms: durationMs
            }
        ]
    };
}
function buildReportPayload(session) {
    return {
        quiz_id: session.quiz.quiz_id,
        topic: session.quiz.user_input,
        questions: session.quiz.questions,
        answer_records: session.records
    };
}
