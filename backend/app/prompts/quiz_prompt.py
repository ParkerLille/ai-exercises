from langchain_core.prompts import ChatPromptTemplate


def question_distribution(question_count: int) -> tuple[int, int, int]:
    if question_count not in (3, 4, 5):
        raise ValueError("题量必须为 3、4 或 5")
    return question_count - 2, 1, 1


def build_quiz_prompt(question_count: int, difficulty: str) -> ChatPromptTemplate:
    single_count, multiple_count, judge_count = question_distribution(question_count)
    requirements = f"""你是严谨的中文出题助手。根据用户提供的主题或材料生成测验。
题目总数为 {question_count}，必须包含 {single_count} 道单选题、{multiple_count} 道多选题、{judge_count} 道判断题。
难度要求为 {difficulty}。每题必须提供 id、type、stem、options、answer、explanation、knowledge_point、difficulty。
单选题只能有一个答案，多选题至少有两个答案，判断题选项必须是 A-正确、B-错误。
所有题目都要有清晰解析。只输出符合指定 schema 的 JSON，不要输出 Markdown 或额外说明。"""
    json_contract = """
JSON 顶层必须是 title、summary、questions，questions 必须是数组。
每个 question 的 id 必须是字符串，options 必须是 {{"key": "A", "text": "选项内容"}} 对象数组，answer 必须是答案键字符串数组。
输出示例：
{{
 "title": "Python 列表基础",
 "summary": "列表的创建、访问和常用操作",
 "questions": [
   {{
     "id": "q1",
     "type": "single",
     "stem": "列表使用什么符号创建？",
     "options": [{{"key": "A", "text": "[]"}}, {{"key": "B", "text": "{{}}"}}],
     "answer": ["A"],
     "explanation": "Python 使用方括号创建列表。",
     "knowledge_point": "列表创建",
     "difficulty": "easy"
   }}
 ]
}}"""
    system = requirements + json_contract
    return ChatPromptTemplate.from_messages(
        [("system", system), ("human", "用户输入：{user_input}")]
    )
