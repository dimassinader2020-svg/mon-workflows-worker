import os
from typing import Literal

import mistralai.workflows as workflows
from pydantic import BaseModel

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
# The pinned model can be saturated (503) or retired without notice: try siblings on retryable
# outages instead of failing the durable run.
GEMINI_MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.5-flash")
_RETRYABLE_STATUS = (429, 500, 502, 503, 504)
SYSTEM_PROMPT = "Tu es un assistant francophone, concis et pédagogique."
MAX_HISTORY = 20


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AssistantInput(BaseModel):
    prompt: str
    history: list[HistoryMessage] = []


class AssistantOutput(BaseModel):
    reply: str


@workflows.activity()
async def demander_gemini(prompt: str, history: list[HistoryMessage]) -> str:
    import httpx

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY manquante dans l'environnement du worker")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += [{"role": item.role, "content": item.content} for item in history]
    messages.append({"role": "user", "content": prompt})
    async with httpx.AsyncClient(timeout=60) as client:
        for model in GEMINI_MODELS:
            response = await client.post(
                GEMINI_URL,
                headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": messages},
            )
            if response.status_code in _RETRYABLE_STATUS:
                continue
            break
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


@workflows.workflow.define(name="assistant_gemini")
class AssistantGeminiWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, data: AssistantInput) -> AssistantOutput:
        reply = await demander_gemini(data.prompt, data.history[-MAX_HISTORY:])
        return AssistantOutput(reply=reply)
