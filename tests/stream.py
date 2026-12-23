"""测量经公网代理后的首内容时间和完整时间。"""
import os
import time

from openai import OpenAI

sdk = OpenAI(api_key=os.environ["API_KEY"], base_url=os.environ["BASE_URL"], max_retries=0)
start = time.monotonic()
arrivals = []
for part in sdk.chat.completions.create(model="ava-text", stream=True, max_tokens=96,
        messages=[dict(role="user", content="用约八十个汉字解释采购订单的用途。")]):
    if part.choices and part.choices[0].delta.content:
        arrivals.append(time.monotonic()-start)
print("SSE", len(arrivals), arrivals[0], time.monotonic()-start)
assert len(arrivals) > 1
answer = sdk.chat.completions.create(model="ava-text", max_tokens=128, temperature=0,
    messages=[dict(role="user", content="调用工具查询订单A123的状态。")],
    tools=[dict(type="function", function=dict(name="get_order", description="查询订单",
        parameters=dict(type="object", properties={"id":{"type":"string"}}, required=["id"])))],
    tool_choice="required")
tool = answer.choices[0].message.tool_calls[0].function
assert tool.name == "get_order" and "A123" in tool.arguments
print("工具调用参数通过")
