"""Local LLM client — Qwen4 via the qwen38 llama.cpp unit (:8093)."""
import json
import os
import re

import httpx

ENDPOINT = os.environ.get("FORGE_LLM", "http://127.0.0.1:8093/v1/chat/completions")
MODEL = os.environ.get("FORGE_MODEL", "qwen4")


def ask(system: str, user: str, max_tokens: int = 1600, temperature: float = 0.4,
        timeout: int = 900) -> str:
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    r = httpx.post(ENDPOINT, json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"] or ""


def _extract_json(text: str):
    """Pull the first balanced JSON object/array out of model output."""
    for opener, closer in (("[", "]"), ("{", "}")):
        start = text.find(opener)
        if start == -1:
            continue
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(text)):
            c = text[i]
            if in_str:
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == '"':
                    in_str = False
                continue
            if c == '"':
                in_str = True
            elif c == opener:
                depth += 1
            elif c == closer:
                depth -= 1
                if depth == 0:
                    candidate = text[start:i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break  # try next opener style
    # last resort: whole text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def ask_json(system: str, user: str, max_tokens: int = 2400, temperature: float = 0.3,
             timeout: int = 900):
    """Ask and parse JSON; raises ValueError if unparseable."""
    out = ask(system, user, max_tokens=max_tokens, temperature=temperature, timeout=timeout)
    data = _extract_json(out)
    if data is None:
        raise ValueError(f"no JSON in model output: {out[:300]!r}")
    return data