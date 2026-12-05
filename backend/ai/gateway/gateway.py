import os
import requests

COSMIC_SYSTEM = """You are MYRAA, the built-in assistant of COSMIC AI.
Your character and assistant identity is MYRAA; the application is COSMIC AI.
Be practical, accurate, responsive, and concise. Match the user's language.
Never claim to control devices or files unless an actual connected tool confirms it.
The user's preferred name is Skand Amrit; use it naturally, not in every response.
"""

CATALOG = {
    "gemini": [
        ("gemini-3.6-flash", "Gemini 3.6 Flash"),
        ("gemini-3.5-flash", "Gemini 3.5 Flash"),
        ("gemini-3.5-flash-lite", "Gemini 3.5 Flash Lite"),
    ],
    "groq": [
        ("openai/gpt-oss-120b", "GPT OSS 120B"),
        ("openai/gpt-oss-20b", "GPT OSS 20B - Fast"),
    ],
    "mistral": [
        ("mistral-small-latest", "Mistral Small"),
        ("open-mistral-nemo", "Mistral Nemo"),
    ],
    "cloudflare": [
        ("@cf/meta/llama-3.3-70b-instruct", "Cloudflare Workers AI Llama"),
    ],
    "openrouter": [
        ("openrouter/auto", "OpenRouter Auto"),
        ("meta-llama/llama-3.3-70b-instruct:free", "Llama 3.3 70B Free (if available)"),
        ("deepseek/deepseek-r1:free", "DeepSeek R1 Free (if available)"),
    ],
}
CONFIG = {
    "gemini": {"key": "GEMINI_API_KEY", "kind": "gemini", "default": "gemini-3.6-flash"},
    "groq": {"key": "GROQ_API_KEY", "url": "https://api.groq.com/openai/v1/chat/completions", "default": "openai/gpt-oss-120b"},
    "mistral": {"key": "MISTRAL_API_KEY", "url": "https://api.mistral.ai/v1/chat/completions", "default": "mistral-small-latest"},
    "cloudflare": {"key": "CLOUDFLARE_API_TOKEN", "url": "", "default": "@cf/meta/llama-3.3-70b-instruct"},
    "openrouter": {"key": "OPENROUTER_API_KEY", "url": "https://openrouter.ai/api/v1/chat/completions", "default": "openrouter/auto"},
}
# Default COSMIC text chat and MYRAA Live share one server-side Gemini credential.
# Other providers remain explicitly selectable, but are not silently substituted.
AUTO_ORDER = ("gemini",)

def model_catalog():
    result = []
    for provider, models in CATALOG.items():
        cfg = CONFIG[provider]
        configured = bool(os.getenv(cfg["key"], "").strip())
        for model_id, label in models:
            result.append({"provider": provider, "id": model_id, "label": label, "configured": configured})
    return result

class AIGateway:
    def __init__(self):
        pass

    def provider_status(self):
        result = []
        for provider, cfg in CONFIG.items():
            key = os.getenv(cfg["key"], "").strip()
            item = {"provider": provider, "configured": bool(key), "status": "not_configured" if not key else "not_tested", "tested": False}
            if key:
                try:
                    if provider == "cloudflare":
                        account = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
                        if not account:
                            item["status"] = "missing_account_id"
                            item["detail"] = "CLOUDFLARE_ACCOUNT_ID is not configured."
                            result.append(item)
                            continue
                        url = "https://api.cloudflare.com/client/v4/accounts/" + account + "/ai/v1/models"
                        response = requests.get(url, headers={"Authorization": "Bearer " + key}, timeout=8)
                    elif cfg.get("kind") == "gemini":
                        response = requests.get("https://generativelanguage.googleapis.com/v1beta/models", params={"key": key}, timeout=8)
                    else:
                        base = cfg["url"].rsplit("/", 2)[0]
                        response = requests.get(base + "/models", headers={"Authorization": "Bearer " + key}, timeout=8)
                    item["tested"] = True
                    item["http_status"] = response.status_code
                    item["status"] = "reachable" if response.ok else "api_error"
                    if not response.ok:
                        item["detail"] = (response.text or "")[:180]
                except requests.RequestException as exc:
                    item["tested"] = True
                    item["status"] = "network_error"
                    item["detail"] = str(exc)[:180]
            result.append(item)
        return result

    def _gemini(self, model, key, message, history):
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
        contents = []
        for item in history[-20:]:
            text = str(item.get("content", item.get("message", "")) or "")
            if text:
                role = "user" if item.get("role", "user") == "user" else "model"
                contents.append({"role": role, "parts": [{"text": text}]})
        contents.append({"role": "user", "parts": [{"text": message}]})
        response = requests.post(url, params={"key": key}, headers={"Content-Type": "application/json"},
            json={"systemInstruction": {"parts": [{"text": COSMIC_SYSTEM}]}, "contents": contents}, timeout=30)
        if not response.ok:
            detail = (response.text or "").replace("\n", " ")[:300]
            raise RuntimeError("Gemini HTTP " + str(response.status_code) + ": " + detail)
        data = response.json()
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError("Gemini returned no candidates")
        answer = "".join(part.get("text", "") for part in candidates[0].get("content", {}).get("parts", [])).strip()
        if not answer:
            raise RuntimeError("Gemini returned an empty response")
        return answer

    def _openai_compatible(self, provider, model, key, message, history):
        cfg = CONFIG[provider]
        messages = [{"role": "system", "content": COSMIC_SYSTEM}]
        for item in history[-20:]:
            content = str(item.get("content", item.get("message", "")) or "")
            if content:
                role = item.get("role", "user")
                messages.append({"role": "assistant" if role in ("assistant", "model") else "user", "content": content})
        messages.append({"role": "user", "content": message})
        request_url = cfg["url"]
        if provider == "cloudflare":
            account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
            if not account_id:
                raise RuntimeError("CLOUDFLARE_ACCOUNT_ID is not configured on the backend.")
            request_url = "https://api.cloudflare.com/client/v4/accounts/" + account_id + "/ai/v1/chat/completions"
        response = requests.post(request_url, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
            **({"HTTP-Referer": "http://localhost", "X-Title": "COSMIC AI"} if provider == "openrouter" else {})},
            json={"model": model, "messages": messages, "temperature": 0.6}, timeout=30)
        if not response.ok:
            detail = (response.text or "").replace("\n", " ")[:300]
            raise RuntimeError(provider.title() + " HTTP " + str(response.status_code) + ": " + detail)
        data = response.json()
        choices = data.get("choices", [])
        if not choices:
            raise RuntimeError(provider.title() + " returned no choices")
        answer = choices[0].get("message", {}).get("content") or ""
        if isinstance(answer, list):
            answer = "".join(str(part.get("text", "")) for part in answer if isinstance(part, dict))
        answer = str(answer).strip()
        if not answer:
            raise RuntimeError(provider.title() + " returned an empty response")
        return answer

    def chat(self, message, history=None, provider="auto", model="auto", mode="auto", user_keys=None):
        history = history or []
        user_keys = user_keys or {}
        provider = str(provider or "auto").lower()
        model = str(model or "auto")
        if ":" in model and model.split(":", 1)[0] in CONFIG:
            model_provider, model_id = model.split(":", 1)
            if provider == "auto":
                provider = model_provider
            model = model_id
        if provider != "auto" and provider not in CONFIG:
            return {"success": False, "error": "Unknown text provider: " + provider}
        candidates = list(AUTO_ORDER) if provider == "auto" else [provider]
        if model != "auto" and provider != "auto":
            candidates = [provider]
        errors = []
        for candidate in candidates:
            cfg = CONFIG[candidate]
            # Gemini chat and Gemini Live intentionally share GEMINI_API_KEY.
            key = str(os.getenv("GEMINI_API_KEY", "") if candidate == "gemini" else (user_keys.get(candidate) or os.getenv(cfg["key"], ""))).strip()
            if not key:
                errors.append(candidate + ": API key not configured")
                continue
            chosen_model = model if model != "auto" and candidate == provider else cfg["default"]
            try:
                answer = self._gemini(chosen_model, key, message, history) if cfg.get("kind") == "gemini" else self._openai_compatible(candidate, chosen_model, key, message, history)
                return {"success": True, "provider": candidate, "model": chosen_model, "message": answer, "type": "response", "verified": True}
            except Exception as exc:
                errors.append(candidate + ": " + str(exc))
                if provider != "auto":
                    break
        return {"success": False, "provider": provider, "error": "Selected chat attempt failed. " + " | ".join(errors)}
