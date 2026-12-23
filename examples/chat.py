import os
from openai import OpenAI

client = OpenAI(base_url=os.environ["BASE_URL"], api_key=os.environ["API_KEY"])
for event in client.chat.completions.create(model="ava-text", stream=True,
        messages=[{"role":"user", "content":"用一句话解释采购订单。"}]):
    if event.choices:
        print(event.choices[0].delta.content or "", end="", flush=True)
print()
