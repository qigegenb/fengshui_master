"""LLM 调用封装（OpenAI 兼容接口，支持本地/云端，可配置）。

通过环境变量配置:
- LLM_API_KEY: API Key
- LLM_BASE_URL: 接口地址 (默认 https://api.openai.com/v1)
- LLM_MODEL: 模型名称 (默认 gpt-4o-mini)

兼容推理模型 (deepseek-v4-pro / o1 等):
- 自动处理 reasoning_content 字段
- 推理模型不支持 temperature 时自动回退
"""

import json
import os


def _extract_content(message: dict) -> str:
    """从响应 message 中提取文本，兼容推理模型。

    推理模型 (deepseek-v4-pro, o1 等) 可能将最终回答放在 content，
    推理过程放在 reasoning_content。若 content 为空则回退到 reasoning_content。
    """
    content = message.get("content") or ""
    if not content.strip():
        content = message.get("reasoning_content") or ""
    return content


def _build_payload(
    model: str,
    messages: list[dict],
    temperature: float,
    max_tokens: int,
) -> dict:
    """构建请求体，推理模型自动省略 temperature。"""
    payload: dict = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
    }
    # 推理模型通常不支持 temperature，先带上，失败后回退
    payload["temperature"] = temperature
    return payload


def call_llm(
    messages: list[dict],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 4000,
    timeout: int = 90,
) -> dict | None:
    """调用 LLM (OpenAI 兼容接口)。

    返回:
        解析后的 JSON dict, 或 None (调用失败时)。
        如果 LLM 返回非 JSON 文本, 包装为 {"_raw_text": ...} 结构。
    """
    key = api_key or os.getenv("LLM_API_KEY", "")
    if not key:
        return None

    try:
        import httpx

        url = base_url or os.getenv("LLM_BASE_URL", "") or "https://api.openai.com/v1"
        url = f"{url.rstrip('/')}/chat/completions"
        mdl = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        payload = _build_payload(mdl, messages, temperature, max_tokens)

        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                url,
                headers={"Authorization": f"Bearer {key}"},
                json=payload,
            )
            # 推理模型可能拒绝 temperature，回退重试
            if resp.status_code == 400 and "temperature" in resp.text:
                payload.pop("temperature", None)
                resp = client.post(
                    url,
                    headers={"Authorization": f"Bearer {key}"},
                    json=payload,
                )
            resp.raise_for_status()
            data = resp.json()
            content = _extract_content(data["choices"][0]["message"])

            # 尝试解析 JSON
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return {"_raw_text": content}

    except Exception:
        return None


def call_llm_text(
    messages: list[dict],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 1000,
    timeout: int = 60,
) -> str | None:
    """调用 LLM 并返回原始文本 (用于追问场景)。"""
    key = api_key or os.getenv("LLM_API_KEY", "")
    if not key:
        return None

    try:
        import httpx

        url = base_url or os.getenv("LLM_BASE_URL", "") or "https://api.openai.com/v1"
        url = f"{url.rstrip('/')}/chat/completions"
        mdl = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        payload = _build_payload(mdl, messages, temperature, max_tokens)

        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                url,
                headers={"Authorization": f"Bearer {key}"},
                json=payload,
            )
            if resp.status_code == 400 and "temperature" in resp.text:
                payload.pop("temperature", None)
                resp = client.post(
                    url,
                    headers={"Authorization": f"Bearer {key}"},
                    json=payload,
                )
            resp.raise_for_status()
            data = resp.json()
            return _extract_content(data["choices"][0]["message"])

    except Exception:
        return None
