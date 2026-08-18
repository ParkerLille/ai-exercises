"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.isAnswerCorrect = isAnswerCorrect;
exports.calculateScore = calculateScore;
exports.questionTypeLabel = questionTypeLabel;
function isAnswerCorrect(selected, answer) {
    if (new Set(selected).size !== selected.length || selected.length !== answer.length)
        return false;
    const expected = new Set(answer);
    return selected.every((key) => expected.has(key));
}
function calculateScore(totalCount, correctCount) {
    const accuracy = totalCount > 0 ? Math.round((correctCount / totalCount) * 10000) / 100 : 0;
    return {
        correctCount,
        totalCount,
        accuracy,
        xp: correctCount * 20,
        coins: correctCount * 5
    };
}
function questionTypeLabel(type) {
    return type === 'single' ? '单选题' : type === 'multiple' ? '多选题' : '判断题';
}
