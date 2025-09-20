"""LLM wrapper (mock/RAG)."""
from __future__ import annotations
import os
from typing import Dict, Any
from . import kb

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore


def answer_question(question: str) -> Dict[str, Any]:
    retrieval = kb.retrieve(question)
    confidence = retrieval.confidence
    used = retrieval.snippets
    if used:
        answer_text = used[0]
    else:
        answer_text = "抱歉，暂时无法从知识库找到相关答案。"

    api_key = os.getenv('OPENAI_API_KEY')
    model = os.getenv('OPENAI_MODEL')
    if api_key and OpenAI and model and used:
        try:  # pragma: no cover
            client = OpenAI(api_key=api_key)
            prompt = f"基于以下知识片段回答：\n{used[0]}\n\n问题：{question}"
            resp = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            answer_text = resp.choices[0].message.content or answer_text
        except Exception:
            pass

    return {
        "answer": answer_text,
        "usedKbSnippets": used,
        "confidence": confidence,
    }