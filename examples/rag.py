"""小规模内存检索示例，无需数据库或额外服务。"""
from os import environ
from openai import OpenAI

client = OpenAI(api_key=environ["API_KEY"], base_url=environ["BASE_URL"])
docs = ["样品采购单由采购主管审批。", "仓库每周五执行库存盘点。"]
query = "谁审批样品采购单？"
vectors = client.embeddings.create(model="ava-embedding", input=[query, *docs]).data
scores = [sum(x*y for x, y in zip(vectors[0].embedding, v.embedding)) for v in vectors[1:]]
context = docs[scores.index(max(scores))]
answer = client.chat.completions.create(model="ava-text", temperature=0, max_tokens=80,
    messages=[{"role":"user", "content":f"仅依据资料回答。资料：{context} 问题：{query}"}])
print(answer.choices[0].message.content)
