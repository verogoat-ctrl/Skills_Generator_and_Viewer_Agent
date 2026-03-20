from __future__ import annotations

import json
from typing import Any

from anthropic import Anthropic


def call_json_object(
    client: Anthropic,
    *,
    model: str,
    system: str,
    user: str,
    temperature: float = 0.2,
    max_tokens: int = 8192,
) -> dict[str, Any]:
    resp = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system,
        messages=[
            {"role": "user", "content": user},
            {"role": "assistant", "content": "{"},
        ],
    )
    raw = resp.content[0].text if resp.content else ""
    content = "{" + raw
    return json.loads(content)


def repair_json_retry(
    client: Anthropic,
    *,
    model: str,
    system: str,
    broken_content: str,
    error: str,
) -> dict[str, Any]:
    fix_user = f"""The previous output was invalid. Error: {error}

Broken output (fix into one valid JSON object only):
{broken_content[:25_000]}

Return only corrected JSON."""
    return call_json_object(
        client, model=model, system=system, user=fix_user, temperature=0.0
    )
