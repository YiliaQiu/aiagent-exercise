# 文件说明
- agent.py      #只有run_agent, execute_tool, client, tools - 纯库，无__main__
- cli.py        #单条调试入口: python cli.py "上海天气"
- run_eval.py   #批量测评 python run_eval.py
- test_cases.py #测试数据
- test_tools.py #测试计算工具
- app_gradio.py #简单网页端: 执行文件后，手动打开本地网页端（因为自动调用被http_proxy设置拦截了）

# 单 Agent 练习项目已有内容
- Agent 循环：模型决策 → 工具执行 → 结果回流，含 max_steps 硬停止
- 5 个工具：时间、天气、加减乘除，含参数校验和错误兜底
- 日志：agent_runs.jsonl 逐步落盘，可按 run_id 还原
- 评测：11 条测试集，分工具选择/参数/答案三个指标，含幻觉调用检测
- 修过的真问题：算术误路由、未知工具未注册、geocoding 把“火星”匹配到村庄、模型幻觉搜索引擎



# 下一步
- 加 system prompt 约束——让模型不描述“我调用了什么 API”、不补充工具未返回的信息。你日志里 5加6 那条回答还是啰嗦的“通过请求 Python 的 add_numbers 函数……”。