from langchain_core.prompts import ChatPromptTemplate


def build_report_prompt() -> ChatPromptTemplate:
    system = """你是严谨的中文学习复盘教练。请基于真实统计结果和题目知识点生成结构化报告。
不得改写正确率、已掌握知识点或薄弱知识点，不得编造输入中没有的结论。
three_line_summary 必须恰好三条，建议要具体且适合移动端阅读。
只输出符合指定 schema 的 JSON，不要输出 Markdown 或额外说明。"""
    human = """用户主题：{topic}
题库数据：{questions_json}
答题记录：{answer_records_json}
统计结果：{score_summary_json}
已掌握知识点：{mastered_points_json}
薄弱知识点：{weak_points_json}"""
    return ChatPromptTemplate.from_messages([("system", system), ("human", human)])
