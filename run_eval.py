import json, time
from test_cases import TEST_CASES
from agent import run_agent

HALLUCINATION_MAKERS = [
    "我需要调用", "调用搜索引擎", "搜索引擎\n", "让我调用",
    "通过搜索引擎", "调用搜索", "需要搜索一下",
]

def looks_like_hallucinated_call(content):
    return any(m in content for m in HALLUCINATION_MAKERS)

def args_match(expected, actual):
    '''
    期望参数是实际参数的子集即可， 允许模型多传无关字段。
    :param expected:
    :param actual:
    :return:
    '''
    return all(actual.get(k) == v for k, v in expected.items())

def evaluate():
    results = []
    for case in TEST_CASES:
        r = run_agent(case["query"], return_trace=True)
        called_tools = [t["name"] for t in r["trace"]]
        expect = case["expect_tool"]

        if expect is None:
            tool_ok = len(called_tools) == 0
            hallucinated = False
            if tool_ok and looks_like_hallucinated_call(r["answer"]):
                tool_ok = False
                hallucinated = True
        else:
            tool_ok = len(called_tools) > 0 and called_tools[0] == expect
            hallucinated = False
        args_ok = True
        if expect and case.get("expect_args") and r["trace"]:
            args_ok = args_match(case["expect_args"], r["trace"][0]["args"])
        answer_ok = True
        if case.get("expect_answer"):
            answer_ok = case["expect_answer"] in r["answer"]
        if case.get("expect_answer_keywords"):
            answer_ok = any(k in r["answer"] for k in case["expect_answer_keywords"])
        results.append({
            "id": case["id"],
            "query": case["query"],
            "expect_tool": expect,
            "called_tools": called_tools,
            "tool_ok": tool_ok,
            "args_ok": args_ok,
            "answer_ok": answer_ok,
            "hallucinated_call": hallucinated,
            "answer": r["answer"],
            "trace": r["trace"],
        })
        time.sleep(1)

    n = len(results)
    tool_acc = sum(r["tool_ok"] for r in results) / n
    args_acc = sum(r["args_ok"] for r in results) / n
    ans_cases = [r for r in results if r["answer_ok"] if not None]
    ans_acc = sum(r["answer_ok"] for r in ans_cases) / len(ans_cases) if ans_cases else None

    print(f"\n=== 评测结果 (n={n}) ===")
    print(f"工具选择准确率: {tool_acc:.1%}")
    print(f"参数正确率:     {args_acc:.1%}")
    if ans_acc is not None:
        print(f"答案准确率:     {ans_acc:.1%}")
    failed = [r for r in results if not r["tool_ok"] or not r["args_ok"]]
    if failed:
        print(f"\n=== 失败案例 ({len(failed)}) ===")
        for f in failed:
            print(f"[{f['id']}] {f['query']}")
            print(f"  期望工具: {f['expect_tool']}  实际: {f['called_tools']}")
            print(f"  tool_ok={f['tool_ok']} args_ok={f['args_ok']}")

    # 落盘
    with open("eval_results.json", "w", encoding="utf-8") as fp:
        json.dump(results, fp, ensure_ascii=False, indent=2)
    return results

if __name__ == "__main__":
    evaluate()