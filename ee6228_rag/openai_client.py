from __future__ import annotations

import base64
from dataclasses import dataclass

from .config import Settings

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - optional at runtime
    OpenAI = None


@dataclass
class OpenAIService:
    settings: Settings
    _client: object | None = None

    def is_available(self) -> bool:
        return bool(self.settings.openai_api_key and OpenAI is not None)

    def _require_client(self):
        if not self.settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required for embeddings and model answers.")
        if OpenAI is None:
            raise RuntimeError("The openai package is not installed in the current environment.")
        if self._client is None:
            self._client = OpenAI(api_key=self.settings.openai_api_key)
        return self._client

    def embed_texts(self, texts: list[str], batch_size: int = 64) -> list[list[float]]:
        client = self._require_client()
        vectors: list[list[float]] = []
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            response = client.embeddings.create(
                model=self.settings.openai_embed_model,
                input=batch,
                encoding_format="float",
            )
            ordered = sorted(response.data, key=lambda item: item.index)
            vectors.extend(item.embedding for item in ordered)
        return vectors

    def answer_question(self, question: str, context_blocks: list[str]) -> str:
        client = self._require_client()
        prompt = "\n\n".join(context_blocks)
        response = client.responses.create(
            model=self.settings.openai_chat_model,
            instructions=(
                "你是 EE6228 课程个人知识库助手。"
                "只能依据给定资料作答，不要补充未提供的事实。"
                "默认用中文回答，但保留课程中的英文术语、公式和变量名。"
                "若证据不足，明确说“资料中未找到足够依据”。"
                "回答保持简洁，并在文末用“引用来源：”列出使用到的来源编号。"
            ),
            input=(
                f"用户问题：{question}\n\n"
                f"可用资料：\n{prompt}\n\n"
                "请先直接回答问题，再列出“引用来源：S1, S2 ...”"
            ),
        )
        return response.output_text.strip()

    def ocr_image_bytes(self, image_bytes: bytes, mime_type: str, source_label: str) -> str:
        client = self._require_client()
        encoded = base64.b64encode(image_bytes).decode("ascii")
        response = client.responses.create(
            model=self.settings.openai_vision_model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "请提取这张课程资料图片中的全部可见文字。"
                                "如果包含公式、图表、题目或标注，请按原意整理为可检索文本。"
                                "不要编造不可见内容。"
                                f"来源标识：{source_label}"
                            ),
                        },
                        {
                            "type": "input_image",
                            "image_url": f"data:{mime_type};base64,{encoded}",
                            "detail": "high",
                        },
                    ],
                }
            ],
        )
        return response.output_text.strip()
