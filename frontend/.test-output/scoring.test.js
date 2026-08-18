"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const scoring_1 = require("./scoring");
function assertEqual(actual, expected, message) {
    if (actual !== expected)
        throw new Error(`${message}: expected ${expected}, got ${actual}`);
}
function assertJsonEqual(actual, expected, message) {
    const actualJson = JSON.stringify(actual);
    const expectedJson = JSON.stringify(expected);
    if (actualJson !== expectedJson)
        throw new Error(`${message}: expected ${expectedJson}, got ${actualJson}`);
}
assertEqual((0, scoring_1.isAnswerCorrect)(['B', 'A'], ['A', 'B']), true, 'answer order should not matter');
assertEqual((0, scoring_1.isAnswerCorrect)(['A'], ['A', 'B']), false, 'partial multiple answer should be incorrect');
assertEqual((0, scoring_1.isAnswerCorrect)(['A', 'A'], ['A']), false, 'duplicate selections should be incorrect');
assertJsonEqual((0, scoring_1.calculateScore)(3, 2), {
    correctCount: 2,
    totalCount: 3,
    accuracy: 66.67,
    xp: 40,
    coins: 10
}, 'score should match backend rules');
