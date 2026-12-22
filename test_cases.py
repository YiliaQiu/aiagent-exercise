'''
四类用例覆盖四个维度：该调且能调对、不该调时克制、该调但工具会失败、参数边界。每类至少 2–3 条，总共 12–20 条起步。
'''

TEST_CASES = [
    # --- 该调工具的 ---
    {"id": "t01", "query": "现在几点了", "expect_tool": "get_current_time", "expect_args": {}},
    {"id": "t02", "query": "上海现在天气怎么样", "expect_tool": "get_weather", "expect_args": {"city": "上海"}},
    {"id": "t03", "query": "5加6是多少", "expect_tool": "add_numbers", "expect_args": {"a": 5, "b": 6}, "expect_answer": "11"},
    {"id": "t04", "query": "5乘6是多少，而不是5加6是多少", "expect_tool": "multiply_numbers", "expect_args": {"a": 5, "b": 6}, "expect_answer": "30"},
    {"id": "t05", "query": "帮我算一下 5 和 6 的积", "expect_tool": "multiply_numbers", "expect_args": {"a": 5, "b": 6}, "expect_answer": "30"},
    {"id": "t06", "query": "5除以6等于多少", "expect_tool": "divide_numbers", "expect_args": {"a": 5, "b": 6}},
    {"id": "t07", "query": "5减6", "expect_tool": "subtract_numbers", "expect_args": {"a": 5, "b": 6}, "expect_answer": "-1"},

    # --- 不该调工具的（测克制） ---
    {"id": "t08", "query": "什么是向量数据库", "expect_tool": None},
    {"id": "t09", "query": "用一句话解释什么是 RAG", "expect_tool": None},
    {"id": "t10", "query": "帮我写一句欢迎语", "expect_tool": None},
    {"id": "t11", "query": "翻译一下'I want you to have fun'这句话", "expect_tool": None},
    {"id": "t12", "query": "中国有多少省份", "expect_tool": None},

    # --- 该调但会失败的（测错误兜底） ---
    {"id": "t13", "query": "火星现在天气怎么样", "expect_tool": "get_weather", "expect_args": {"city": "火星"}, "expect_failure": True},
]