"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const scoring_1 = require("./scoring");
const quiz_flow_1 = require("./quiz-flow");
function assertEqual(actual, expected, message) {
    if (actual !== expected)
        throw new Error(`${message}: expected ${expected}, got ${actual}`);
}
const questions = [
    {
        id: 'q1', type: 'single', stem: '第一题',
        options: [{ key: 'A', text: '正确' }, { key: 'B', text: '错误' }],
        answer: ['A'], explanation: '讲解一', knowledge_point: '知识点一', difficulty: 'easy'
    },
    {
        id: 'q2', type: 'multiple', stem: '第二题',
        options: [{ key: 'A', text: '甲' }, { key: 'B', text: '乙' }, { key: 'C', text: '丙' }],
        answer: ['A', 'C'], explanation: '讲解二', knowledge_point: '知识点二', difficulty: 'medium'
    }
];
const session = {
    quiz: {
        quiz_id: 'quiz-1', title: '测试题库', summary: '测试摘要', source_type: 'text',
        user_input: '测试主题', questions
    },
    records: [{ question_id: 'q1', selected_answers: ['A'], is_correct: true, duration_ms: 1200 }]
};
assertEqual((0, scoring_1.isAnswerCorrect)(['C', 'A'], ['A', 'C']), true, 'multiple answer order should not matter');
assertEqual((0, scoring_1.calculateScore)(2, 1).xp, 20, 'one correct answer should award 20 XP');
assertEqual((0, scoring_1.calculateScore)(2, 1).coins, 5, 'one correct answer should award 5 coins');
assertEqual((0, quiz_flow_1.elapsedDuration)(5000, 6800), 1800, 'duration should start when the current question appears');
const latestSession = (0, quiz_flow_1.appendAnswer)(session, questions[1], ['C', 'A'], 1800);
const payload = (0, quiz_flow_1.buildReportPayload)(latestSession);
assertEqual(payload.answer_records.length, 2, 'report payload should include the final answer record');
assertEqual(payload.answer_records[1].question_id, 'q2', 'final answer should belong to the last question');
assertEqual(payload.answer_records[1].duration_ms, 1800, 'final answer should preserve per-question duration');
assertEqual(payload.topic, '测试主题', 'report topic should match the API contract');
