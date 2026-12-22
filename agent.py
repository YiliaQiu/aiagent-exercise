import json
import os
import time

from openai import OpenAI
from dotenv import load_dotenv
import requests

load_dotenv()

client = OpenAI(
    api_key=os.getenv("ZAI_API_KEY"),
    base_url="https://open.bigmodel.cn/api/paas/v4",
)

# 1. tool function
def get_current_time():
    import datetime
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def add_numbers(a, b):
    return a+b

def subtract_numbers(a, b):
    return a-b

def multiply_numbers(a, b):
    return a*b

def divide_numbers(a, b):
    return a/b

def get_weather(city):
    geo = requests.get(
        "http://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "zh", "format": "json"},
        timeout= 10,
    ).json()
    if not geo.get("results"):
        return f"未找到城市: {city}"
    results = geo["results"]
    loc = max(results, key=lambda x: x.get("population") or 0)

    pop = loc.get("population") or 0
    fcode = loc.get("feature_code", "")
    is_city = fcode in ("PPLC", "PPLA", "PPLA2", "PPLA3", "PPLC4") or pop >= 10000
    if not is_city:
        return (
            f"未找到城市: {city}"
            f"(匹配到{loc.get('name')}, feature_code={fcode}, 人口={pop}, 不是城市级)"
        )
    lat, lon = loc["latitude"], loc["longitude"]
    name = loc.get("name", city)

    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,weather_code",
            "timezone": "auto",
        },
        timeout=10,
    ).json()
    cur = weather.get("current", {})
    temp = cur.get("temperature_2m")
    code = cur.get("weather_code")
    code_map = {
        0: "晴", 1: "大部晴朗", 2: "多云", 3: "阴",
        45: "雾", 48: "雾凇",
        51: "小毛毛雨", 53: "毛毛雨", 55: "大毛毛雨",
        61: "小雨", 63: "中雨", 65: "大雨",
        71: "小雪", 73: "中雪", 75: "大雪",
        80: "阵雨", 81: "强阵雨", 82: "暴雨",
        95: "雷暴", 96: "雷暴伴冰雹", 99: "强雷暴伴冰雹",

    }
    desc = code_map.get(code, f"天气代码{code}")
    return f"{name}当前{desc}, 气温{temp}°C"

# 2. tool scheme(tell model the ability
tools = [
    {"type": "function", "function": {
        "name": "get_current_time",
        "description": "获取当前的日期和时间",
        "parameters": {"type": "object", "properties": {}},
    }},
    {"type": "function", "function": {
        "name": "add_numbers",
        "description": "计算两个整数的和, 仅用于加法运算，不适用于乘法、除法、减法",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "第一个整数"},
                "b": {"type": "integer", "description": "第二个整数"},
            },
            "required": ["a", "b"],
        },
    }},
    {"type": "function", "function": {
        "name": "subtract_numbers",
        "description": "计算两个整数的差, 仅用于减法运算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "第一个整数"},
                "b": {"type": "integer", "description": "第二个整数"},
            },
            "required": ["a", "b"],
        },
    }},
    {"type": "function", "function": {
        "name": "multiply_numbers",
        "description": "计算两个整数的积, 仅用于乘法运算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "第一个整数"},
                "b": {"type": "integer", "description": "第二个整数"},
            },
            "required": ["a", "b"],
        },
    }},
    {"type": "function", "function": {
        "name": "divide_numbers",
        "description": "计算两个整数的商, 仅用于除法运算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "第一个整数"},
                "b": {"type": "integer", "description": "第二个整数"},
            },
            "required": ["a", "b"],
        },
    }},
    {"type": "function", "function": {
       "name": "get_weather",
        "description": "查询指定城市的天气。当用户问某个城市现在天气、气温、是否下雨时使用。",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "城市名，例如 北京、上海"}
            },
            "required": ["city"],
        }
    }},
]

# 3. tool executer(by name route)
def execute_tool(name, args):
    if name == "get_current_time":
        return get_current_time()
    if name == "add_numbers":
        return str(add_numbers(args["a"], args["b"]))
    if name == "subtract_numbers":
        return str(subtract_numbers(args["a"], args["b"]))
    if name == "multiply_numbers":
        return str(multiply_numbers(args["a"], args["b"]))
    if name == "divide_numbers":
        b = int(args["b"])
        if b == 0:
            return "除数不能为0"
        result = divide_numbers(args["a"], args["b"])
        return f"{result:.4f}".rstrip("0").rstrip(".")
    if name == "get_weather":
        try:
            return get_weather(args["city"])
        except Exception as e:
            return f"天气查询失败:{e}"
    return f"未知工具{name}"

# 4.record log
import uuid
def log_event(run_id, step, event, **payload):
    record = {"run_id": run_id, "step": step, "event": event, "ts": time.time(), **payload}
    print(json.dumps(record, ensure_ascii=False))
    with open("agent_runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

# 5. agent main loop
'''
3类：
1）工具能答的，已经写上的，走工具
2）不走工具、模型本身能答的，如：常识问答、概念解释（什么是RAG），写作、翻译、总结，写代码、改代码，简单心算
3）不走工具、且模型本身答不好的，如：实时数据，精确计算，需要外部系统的操作（发邮件、查数据库、下单），需要精确日期的计算（三天后是几号）
'''
def run_agent(user_query, max_steps = 5, return_trace=False):
    messages = [{"role": "user", "content": user_query}]
    run_id = uuid.uuid4().hex[:8]
    t_start = time.time()
    trace = []
    log_event(run_id, 0, "user_query", query=user_query)

    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model="glm-4-flash",
            messages=messages,
            tools=tools,
            temperature=0.1, # 降低模型行为摇摆，急剧放大高概率的词优势，减少模型随机性
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if msg.tool_calls:
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)

                t1 = time.time()
                result = execute_tool(fn_name, fn_args)
                latency = round(time.time() - t1, 3)
                log_event(run_id, step, "tool_call", name=fn_name, args=fn_args, result=result, latency=latency)
                trace.append({"name": fn_name, "args": fn_args, "result": result})
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
        else:
            log_event(run_id, step, "final_answer", content=msg.content, total_latency=round(time.time() - t_start, 3))
            if return_trace:
                return {"run_id": run_id, "answer": msg.content, "trace": trace}
            return msg.content
    log_event(run_id, max_steps, "stop", reason="max_steps")
    if return_trace:
        return {"run_id": run_id, "answer": "已达最大步数", "trace": trace, "stopped": True}
    return "已达到最大步数，任务停止"


