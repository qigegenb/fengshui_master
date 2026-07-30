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


def _parse_json(content: str):
    """解析 LLM 返回的 JSON，兼容 markdown 代码块包裹及前后多余文字。

    大模型经常把 JSON 包在 ```json ... ``` 代码块里，或在前后加说明文字，
    直接 json.loads 会失败。这里逐层剥离后再解析，失败返回 None。
    """
    text = (content or "").strip()
    if not text:
        return None

    # 1. 去除 markdown 代码块包裹 (```json ... ``` 或 ``` ... ```)
    if text.startswith("```"):
        text = text[3:]
        # 去掉 ```json / ```JSON 等语言标记行
        if text.lstrip().lower().startswith("json"):
            text = text.lstrip()[4:]
        text = text.strip()
        if text.endswith("```"):
            text = text[:-3].strip()

    # 2. 直接尝试解析
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 3. 截取第一个 { 到最后一个 } 之间的子串再试 (容忍前后说明文字)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass

    return None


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


def _resolve_model(model: str | None, tier: str) -> str:
    """根据 tier 选择模型：fast=便宜快速，pro=质量优先。"""
    if model:
        return model
    if tier == "fast":
        return os.getenv("LLM_MODEL_FAST", "") or os.getenv("LLM_MODEL", "gpt-4o-mini")
    return os.getenv("LLM_MODEL_PRO", "") or os.getenv("LLM_MODEL", "gpt-4o-mini")


def call_llm(
    messages: list[dict],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 4000,
    timeout: int = 90,
    tier: str = "pro",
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
        mdl = _resolve_model(model, tier)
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

            # 尝试解析 JSON (容忍代码块包裹/前后多余文字)
            parsed = _parse_json(content)
            if parsed is not None:
                return parsed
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
    tier: str = "pro",
) -> str | None:
    """调用 LLM 并返回原始文本 (用于追问场景)。"""
    key = api_key or os.getenv("LLM_API_KEY", "")
    if not key:
        return None

    try:
        import httpx

        url = base_url or os.getenv("LLM_BASE_URL", "") or "https://api.openai.com/v1"
        url = f"{url.rstrip('/')}/chat/completions"
        mdl = _resolve_model(model, tier)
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
