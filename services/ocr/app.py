"""将图片归一化后识别，坐标使用旋转后的像素。"""
import io
import os
import numpy as np
from fastapi import FastAPI, Request, HTTPException
from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR

app = FastAPI()
engine = RapidOCR(intra_op_num_threads=int(os.getenv("OCR_THREADS", "2")), inter_op_num_threads=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/ocr")
async def recognize(request: Request):
    try:
        image = Image.open(io.BytesIO(await request.body()), formats=["JPEG", "PNG"])
        if image.width * image.height > int(os.getenv("MAX_PIXELS", "4096000")):
            raise ValueError
        pixels = np.array(ImageOps.exif_transpose(image).convert("RGB"))[:, :, ::-1].copy()
    except Exception:
        raise HTTPException(400, "图片无效")
    lines, _ = engine(pixels)
    return {"lines": [{"box": box, "text": text, "confidence": float(score)}
                      for box, text, score in lines or []]}
