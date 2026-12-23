"""BGE 使用首个标记的向量，执行 L2 归一化。"""
import base64
import os
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
from fastapi import FastAPI, HTTPException

app = FastAPI()
tokenizer = Tokenizer.from_file("tokenizer.json")
tokenizer.enable_padding()
options = ort.SessionOptions()
options.intra_op_num_threads = int(os.getenv("EMBED_THREADS", "2"))
session = ort.InferenceSession("model.onnx", options, providers=["CPUExecutionProvider"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/embeddings")
def embed(body: dict):
    items = body.get("input")
    if isinstance(items, str):
        items = [items]
    if not isinstance(items, list) or not 1 <= len(items) <= 16 or not all(
        isinstance(s, str) and 0 < len(s) <= 4096 for s in items
    ):
        raise HTTPException(400)
    tokens = tokenizer.encode_batch(items)
    if len(tokens[0].ids) > 512:
        raise HTTPException(400)
    fields = {"input_ids": "ids", "attention_mask": "attention_mask", "token_type_ids": "type_ids"}
    inputs = {v.name: np.array([getattr(t, fields[v.name]) for t in tokens], dtype=np.int64)
              for v in session.get_inputs()}
    vec = session.run(None, inputs)[0][:, 0, :]
    vec /= np.linalg.norm(vec, axis=1, keepdims=True)
    count = int(inputs["attention_mask"].sum())
    data = []
    for i, row in enumerate(vec):
        value = base64.b64encode(row.tobytes()).decode() if body.get("encoding_format") == "base64" else row.tolist()
        data.append(dict(object="embedding", index=i, embedding=value))
    return dict(object="list", model="ava-embedding", data=data,
                usage=dict(prompt_tokens=count, total_tokens=count))
