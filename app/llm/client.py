import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from google import genai
from google.genai import errors, types

from app.config import settings

# Module-level state so RPM pacing persists across tasks and API calls in the same process
_rate_limit_lock = threading.Lock()
_last_request_at = 0.0


def _extract_retry_delay(err: Exception) -> float | None:
    """Extracts server-suggested wait seconds from a 429 error message, if present."""
    msg = str(err)
    match = re.search(r"retry in (\d+(?:\.\d+)?)s", msg, flags=re.IGNORECASE)
    if not match:
        match = re.search(r"retryDelay['\"]?\s*:\s*['\"]?(\d+(?:\.\d+)?)s", msg)
    if match:
        return min(float(match.group(1)) + 1.0, 65.0)
    return None


@dataclass
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass
class LLMResponse:
    content: types.Content
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    prompt_tokens: int = 0
    output_tokens: int = 0


class LLMClient:
    def __init__(
        self,
        model_name: str | None = None,
        min_request_interval_sec: float = 4.3,
    ):
        self.model_name = model_name or settings.model_name
        # ~4.3s between requests caps burst rate near ~14 RPM (under the 15 RPM free-tier limit)
        self.min_request_interval_sec = min_request_interval_sec
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def generate(
        self,
        messages: list[types.Content],
        system_instruction: str | None = None,
        tools: list[types.Tool] | None = None,
        temperature: float = 0.2,
    ) -> LLMResponse:
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=tools,
            temperature=temperature,
        )

        response = self._call_with_retry(messages, config)
        return self._parse_response(response)

    def _pace_request(self) -> None:
        """Sleeps just long enough to stay below per-minute request burst caps."""
        if self.min_request_interval_sec <= 0:
            return

        global _last_request_at
        with _rate_limit_lock:
            if _last_request_at > 0:
                elapsed = time.perf_counter() - _last_request_at
                wait_needed = self.min_request_interval_sec - elapsed
                if wait_needed > 0:
                    time.sleep(wait_needed)
            _last_request_at = time.perf_counter()

    def _call_with_retry(
        self,
        messages: list[types.Content],
        config: types.GenerateContentConfig,
    ) -> Any:
        # Try primary model first, then fallback if it stays 503/429
        models_to_try = [self.model_name]
        if self.model_name != "gemini-3.5-flash-lite":
            models_to_try.append("gemini-3.5-flash-lite")

        last_error: errors.APIError | None = None
        for model in models_to_try:
            for attempt in range(settings.max_retries):
                self._pace_request()
                try:
                    return self.client.models.generate_content(
                        model=model,
                        contents=messages,
                        config=config,
                    )
                except errors.APIError as e:
                    last_error = e
                    is_daily_quota = e.code == 429 and "PerDay" in str(e)
                    retryable = e.code in {429, 500, 503} and not is_daily_quota

                    if retryable and attempt < settings.max_retries - 1:
                        server_delay = _extract_retry_delay(e) if e.code == 429 else None
                        wait_seconds = server_delay if server_delay is not None else 2 ** (attempt + 1)
                        print(f"[LLM] {model} error {e.code}. Retrying in {wait_seconds:.1f}s...")
                        time.sleep(wait_seconds)
                        continue
                    if (retryable or is_daily_quota) and model != models_to_try[-1]:
                        reason = "daily quota reached" if is_daily_quota else "unavailable"
                        print(f"[LLM] {model} {reason}. Falling back to {models_to_try[-1]}...")
                        break
                    raise

        if last_error is not None:
            raise last_error
        raise RuntimeError("No models configured for LLMClient.")

    def _parse_response(self, response: Any) -> LLMResponse:
        candidate = response.candidates[0]
        content = candidate.content

        text_parts: list[str] = []
        tool_calls: list[ToolCall] = []

        if content and content.parts:
            for part in content.parts:
                if part.text:
                    text_parts.append(part.text)
                if part.function_call:
                    tool_calls.append(
                        ToolCall(
                            name=part.function_call.name,
                            args=dict(part.function_call.args or {}),
                        )
                    )

        usage = response.usage_metadata
        return LLMResponse(
            content=content,
            text="\n".join(text_parts).strip(),
            tool_calls=tool_calls,
            prompt_tokens=getattr(usage, "prompt_token_count", 0) or 0,
            output_tokens=getattr(usage, "candidates_token_count", 0) or 0,
        )