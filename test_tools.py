from agent import execute_tool

def test_divide_by_zero():
    result = execute_tool("divide_numbers", {"a": 5, "b": 0})
    assert "不能为0" in result or "不能为 0" in result, f"实际返回:{result}"
    print("✅除零保护：", result)

def test_divide_by_normal():
    result = execute_tool("divide_numbers", {"a": 5, "b": 2})
    assert result == "2.5", f"实际返回:{result}"
    print("✅正确除法：", result)


if __name__ == "__main__":
    test_divide_by_zero()
    test_divide_by_normal()