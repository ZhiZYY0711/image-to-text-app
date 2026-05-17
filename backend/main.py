import os
import json
from typing import Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="Image to Text API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def normalize_qwen_base_url(base_url: str) -> str:
    return base_url.rstrip("/")


def get_qwen_model(env: dict[str, str] = os.environ) -> str:
    return env.get("QWEN_MODEL", "qwen3-vl-plus")


DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
QWEN_BASE_URL = normalize_qwen_base_url(
    os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
)
QWEN_MODEL = get_qwen_model()
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "10485760"))
QWEN_HTTP_CLIENT = httpx.AsyncClient


class AnalyzeRequest(BaseModel):
    image: str
    mime_type: str = "image/png"


class AnalyzeResponse(BaseModel):
    success: bool
    description: Optional[str] = None
    error: Optional[str] = None


PROMPT = """你是专业的图像分析和文字识别助手。
请只用中文回答。
请分析图片内容并给出清晰、结构化的 Markdown 结果。
如果图片里有文字，请尽量逐字提取。
如果图片是图表、流程图或数据可视化，请说明关键数据、关系和结论。
请具体、准确，不要编造图片中不存在的信息。"""


def build_qwen_payload(image_base64: str, mime_type: str, stream: bool = False) -> dict:
    payload = {
        "model": QWEN_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_base64}",
                        },
                    },
                ],
            }
        ],
    }
    if stream:
        payload["stream"] = True
        payload["stream_options"] = {"include_usage": True}
    return payload


def extract_qwen_response_text(response_json: dict) -> str:
    choices = response_json.get("choices") or []
    if not choices:
        return ""
    content = choices[0].get("message", {}).get("content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        text_blocks = [
            item.get("text", "").strip()
            for item in content
            if item.get("type") == "text" and item.get("text", "").strip()
        ]
        return "\n\n".join(text_blocks)
    return ""


def extract_qwen_stream_delta(line: str) -> str:
    if not line.startswith("data:"):
        return ""
    data = line.removeprefix("data:").strip()
    if not data or data == "[DONE]":
        return ""
    try:
        payload = json.loads(data)
    except json.JSONDecodeError:
        return ""
    choices = payload.get("choices") or []
    if not choices:
        return ""
    return choices[0].get("delta", {}).get("content") or ""


def validate_image_size(image_base64: str) -> bool:
    padding = image_base64.count("=")
    size_bytes = (len(image_base64) * 3) // 4 - padding
    return size_bytes <= MAX_FILE_SIZE


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "provider": "qwen",
        "model": QWEN_MODEL,
        "api_key_configured": bool(DASHSCOPE_API_KEY),
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_image(request: AnalyzeRequest):

    if not validate_image_size(request.image):
        return AnalyzeResponse(
            success=False,
            error=f"Image too large. Maximum size is {MAX_FILE_SIZE // 1048576}MB"
        )

    if not DASHSCOPE_API_KEY:
        return AnalyzeResponse(success=False, error="DASHSCOPE_API_KEY is not configured")

    try:
        async with QWEN_HTTP_CLIENT(timeout=60) as http_client:
            response = await http_client.post(
                f"{QWEN_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=build_qwen_payload(request.image, request.mime_type),
            )
            response.raise_for_status()

        description = extract_qwen_response_text(response.json())
        if not description:
            return AnalyzeResponse(success=False, error="Qwen returned no text content for this image")
        return AnalyzeResponse(success=True, description=description)
    except httpx.HTTPStatusError as e:
        return AnalyzeResponse(success=False, error=f"Qwen API error: {e.response.text}")
    except httpx.HTTPError as e:
        return AnalyzeResponse(success=False, error=f"Qwen connection error: {e}")


@app.post("/api/analyze/stream")
async def analyze_image_stream(request: AnalyzeRequest):
    if not validate_image_size(request.image):
        return StreamingResponse(
            iter([f"错误：图片过大，最大支持 {MAX_FILE_SIZE // 1048576}MB"]),
            media_type="text/plain; charset=utf-8",
        )

    if not DASHSCOPE_API_KEY:
        return StreamingResponse(
            iter(["错误：DASHSCOPE_API_KEY 未配置"]),
            media_type="text/plain; charset=utf-8",
        )

    async def stream_text():
        try:
            async with QWEN_HTTP_CLIENT(timeout=60) as http_client:
                async with http_client.stream(
                    "POST",
                    f"{QWEN_BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json=build_qwen_payload(request.image, request.mime_type, stream=True),
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        delta = extract_qwen_stream_delta(line)
                        if delta:
                            yield delta
        except httpx.HTTPStatusError as e:
            yield f"\n\n错误：千问接口返回异常：{e.response.text}"
        except httpx.HTTPError as e:
            yield f"\n\n错误：千问连接异常：{e}"

    return StreamingResponse(stream_text(), media_type="text/plain; charset=utf-8")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
