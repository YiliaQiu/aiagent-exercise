import gradio as gr
from agent import run_agent

def answer(q):
    r = run_agent(q, return_trace=True)
    return r["answer"], r["trace"]

gr.Interface(
    fn=answer,
    inputs=gr.Textbox(label="问题"),
    outputs=[gr.Textbox(label="回答"), gr.JSON(label="工具调用轨迹")],
).launch()