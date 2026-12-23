"""仅使用合成数据，测量首个非空内容和完整响应。"""
import json, time, urllib.request, os

url = os.getenv("BASE_URL","http://127.0.0.1:8080/v1")
for stream, prompt in [(True,"中国的首都是哪里？用一句中文回答。"),(False,'输出JSON对象，提取订单号和数量，字段为id和qty。订单A123，数量42件。')]:
    data = dict(model="ava-text",messages=[dict(role="user",content=prompt)],temperature=0,max_tokens=96,stream=stream)
    if not stream:
        data["response_format"] = {"type":"json_object"}
    req = urllib.request.Request(url+"/chat/completions",json.dumps(data).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+os.getenv("API_KEY","")})
    start = time.monotonic()
    answer = ""
    first = None
    with urllib.request.urlopen(req,timeout=120) as res:
        if stream:
            for line in res:
                if line.startswith(b"data: [DONE]"):
                    break
                if line.startswith(b"data: "):
                    obj=json.loads(line[6:])
                    answer+=obj["choices"][0]["delta"].get("content") or ""
                    if answer and first is None:
                        first=time.monotonic()-start
        else:
            obj=json.load(res)
            answer=obj["choices"][0]["message"]["content"]
    print("BENCH",answer,first,time.monotonic()-start,obj.get("timings"),flush=True)
    assert "北京" in answer if stream else json.loads(answer)=={"id":"A123","qty":42}
