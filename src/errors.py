"""Turn scary stack traces into short messages a non-technical user can act on."""
import re


def _has_code(text, *codes):
    return any(re.search(rf"\b{c}\b", text) for c in codes)


def explain(e):
    """Return (http_status, message) for an exception raised while answering."""
    low = f"{type(e).__name__}: {e}".lower()

    if isinstance(e, FileNotFoundError) or "chunks.jsonl" in low:
        return 500, "No document index found. Close the app, run 'run.bat ingest', then start it again."
    if "cannot reach ollama" in low:
        return 503, str(e)
    if any(k in low for k in ("getaddrinfo", "connecterror", "name or service not known",
                              "timed out", "timeout", "network is unreachable")):
        return 503, "Can't reach the AI service. Check your internet connection or VPN, then try again."
    if "resource_exhausted" in low or "quota" in low or "rate limit" in low or _has_code(low, "429"):
        return 429, "The free-tier limit was reached. Wait a minute and try again, or switch to a lighter model in .env."
    if ("api key" in low or "api_key" in low or "unauthenticated" in low
            or "permission_denied" in low or _has_code(low, "401", "403")):
        return 401, "The API key was rejected. Check the key in your .env file."
    if "not_found" in low or (_has_code(low, "404") and "model" in low):
        return 400, "The model name was not found. Change GEMINI_MODEL in .env, for example to gemini-3.5-flash-lite."
    return 500, f"Something went wrong ({type(e).__name__}). Check the terminal window for details."
