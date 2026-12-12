"""One function, three possible providers. Switch with LLM_PROVIDER in .env."""
import requests

from .config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    LLM_PROVIDER,
    MODEL,
    OLLAMA_MODEL,
    OLLAMA_URL,
)

_anthropic_client = None
_gemini_client = None


def generate(system, user, max_tokens=500):
    """Send a system prompt + user message to the chosen provider, return text."""
    global _anthropic_client, _gemini_client

    if LLM_PROVIDER == "anthropic":
        if _anthropic_client is None:
            import anthropic

            _anthropic_client = anthropic.Anthropic()
        msg = _anthropic_client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return msg.content[0].text.strip()

    if LLM_PROVIDER == "gemini":
        from google import genai
        from google.genai import types

        if _gemini_client is None:
            _gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        resp = _gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=user,
            config=types.GenerateContentConfig(
                system_instruction=system,
                max_output_tokens=max_tokens,
                temperature=0,
            ),
        )
        return (resp.text or "").strip()

    if LLM_PROVIDER == "ollama":
        try:
            r = requests.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "stream": False,
                    "options": {"temperature": 0},
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
                timeout=300,
            )
            r.raise_for_status()
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot reach Ollama. Install it from ollama.com, then run: "
                f"ollama pull {OLLAMA_MODEL}"
            )
        return r.json()["message"]["content"].strip()

    raise ValueError(f"Unknown LLM_PROVIDER '{LLM_PROVIDER}'. Use anthropic, gemini or ollama.")
