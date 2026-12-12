import json
import os
from pathlib import Path

import httpx

LOCAL_CONFIG = Path(__file__).resolve().parents[1] / "llm_api.json"
PROMPT = "Ask one short question about the role and skills the recruiter wants to assess."
DEFAULT_QUESTION = "Which role and skills are you assessing?"


def clarification_question(message: str) -> str:
    key = os.getenv("OPENAI_API_KEY")
    base = os.getenv("OPENAI_BASE_URL")
    try:
        if not key and not base and LOCAL_CONFIG.is_file():
            config = json.loads(LOCAL_CONFIG.read_text(encoding="utf-8-sig"))
            key, base = config.get("api_key"), config.get("base_url")
        if not key or not base:
            return DEFAULT_QUESTION
        response = httpx.post(
            base.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": "claude-haiku-5.5",
                "messages": [
                    {"role": "system", "content": PROMPT},
                    {"role": "user", "content": message},
                ],
                "max_tokens": 64,
            },
            timeout=3,
        )
        response.raise_for_status()
        question = response.json()["choices"][0]["message"]["content"]
        if isinstance(question, str) and question.strip():
            return question.strip()
    except (OSError, ValueError, KeyError, IndexError, TypeError, httpx.HTTPError):
        pass
    return DEFAULT_QUESTION
