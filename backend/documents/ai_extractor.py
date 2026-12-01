from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

try:
    import certifi

    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except Exception:
    _SSL_CONTEXT = ssl.create_default_context()


ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT_DIR / ".env"

# Smart Cooldown: tạm bỏ qua model vừa gặp lỗi 429/5xx/404 trong 60 giây để không làm chậm demo
_COOLDOWN_UNTIL: dict[str, float] = {}
COOLDOWN_SECONDS = 60.0

OPENROUTER_VISION_MODELS = [
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "openrouter/free",
]

OPENROUTER_TEXT_MODELS = [
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
    "openrouter/free",
]

GROQ_TEXT_MODELS = [
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]

SYSTEM_PROMPT = """Bạn là trợ lý AI phân tích chứng từ thanh toán và phát hiện lừa đảo chuyển khoản tiếng Việt cho hệ thống SafePay Pulse.
Nhiệm vụ của bạn CHỈ là trích xuất thông tin và nhận diện dấu hiệu thao túng từ nội dung/hình ảnh người dùng cung cấp (KHÔNG tự bịa số liệu nếu không thấy trong tài liệu).

Trả về ĐÚNG 1 đối tượng JSON hợp lệ (không markdown, không giải thích ngoài JSON) theo schema sau:
{
  "extracted_amount": <số nguyên VND hoặc null nếu không thấy số tiền trong tài liệu>,
  "extracted_recipient": "<tên người nhận/chủ tài khoản/đơn vị thụ hưởng ghi trong tài liệu, hoặc null>",
  "urgent_phrases": ["<CHỈ liệt kê cụm từ thúc ép, đe dọa khóa TK, yêu cầu xác minh TK hoặc giữ bí mật thực sự có; nếu KHÔNG có thì BẮT BUỘC trả mảng rỗng []>"],
  "manipulation_detected": <true nếu có ý định lừa đảo/thao túng tâm lý/giả mạo cơ quan chức năng/bệnh viện/ngân hàng/ép chuyển gấp, ngược lại false>,
  "manipulation_reason": "<giải thích ngắn gọn bằng tiếng Việt vì sao có dấu hiệu thao túng, hoặc chuỗi rỗng>",
  "document_summary": "<tóm tắt 1-2 câu tiếng Việt nội dung thật sự thấy trong ảnh/tài liệu>",
  "ai_advisory": "<lời khuyên 1-2 câu bằng tiếng Việt tự nhiên cho người dùng dựa trên đối chiếu giữa lệnh chuyển và tài liệu>"
}"""


def _load_dotenv_once() -> dict[str, str]:
    values: dict[str, str] = {}
    if ENV_PATH.exists():
        for raw in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            values[k.strip()] = v.strip().strip('"').strip("'")
    return values


def _get_env(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val:
        return val.strip()
    return _load_dotenv_once().get(key, default).strip()


def _is_on_cooldown(model_key: str) -> bool:
    return time.monotonic() < _COOLDOWN_UNTIL.get(model_key, 0.0)


def _mark_cooldown(model_key: str, seconds: float = COOLDOWN_SECONDS) -> None:
    _COOLDOWN_UNTIL[model_key] = time.monotonic() + seconds


def _parse_json_object(raw_text: str) -> dict[str, Any] | None:
    if not raw_text:
        return None
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if not match:
            return None
        try:
            parsed = json.loads(match.group(0))
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None


def _normalize_ai_result(data: dict[str, Any], provider_label: str) -> dict[str, Any]:
    raw_amt = data.get("extracted_amount")
    amount: float | None = None
    if isinstance(raw_amt, (int, float)) and raw_amt >= 1000:
        amount = float(raw_amt)
    elif isinstance(raw_amt, str):
        digits = re.sub(r"[^\d]", "", raw_amt)
        if digits and float(digits) >= 1000:
            amount = float(digits)

    rec = data.get("extracted_recipient")
    recipient = str(rec).strip()[:80] if isinstance(rec, str) and rec.strip() else None

    phrases_raw = data.get("urgent_phrases")
    ignore_tokens = {"khong", "khong co", "none", "null", "n/a", "khong phat hien", "khong co dau hieu"}
    phrases = []
    if isinstance(phrases_raw, list):
        for p in phrases_raw:
            s = str(p).strip()
            norm_s = re.sub(r"\s+", " ", s.lower().replace("đ", "d"))
            if s and norm_s not in ignore_tokens and not norm_s.startswith(("không có", "khong co", "không phát hiện", "khong phat hien", "none")):
                phrases.append(s)

    manipulation_detected = bool(data.get("manipulation_detected"))
    manipulation_reason = str(data.get("manipulation_reason") or "").strip()
    if not manipulation_detected:
        phrases = []
    elif manipulation_reason and not phrases:
        phrases.append(manipulation_reason[:120])

    return {
        "extracted_amount": amount,
        "extracted_recipient": recipient,
        "urgent_phrases": phrases[:5],
        "manipulation_detected": manipulation_detected,
        "manipulation_reason": manipulation_reason,
        "document_summary": str(data.get("document_summary") or "").strip() or None,
        "ai_advisory": str(data.get("ai_advisory") or "").strip() or None,
        "ai_provider": provider_label,
    }


def _call_openrouter(
    *,
    api_key: str,
    model: str,
    prompt_text: str,
    file_bytes: bytes | None = None,
    mime_type: str | None = None,
) -> dict[str, Any] | None:
    model_key = f"openrouter:{model}"
    if _is_on_cooldown(model_key):
        return None

    user_content: Any
    if file_bytes and mime_type and mime_type.startswith("image/"):
        b64 = base64.b64encode(file_bytes).decode("ascii")
        user_content = [
            {"type": "text", "text": prompt_text},
            {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
        ]
    else:
        user_content = prompt_text

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.1,
        "max_tokens": 1500,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "SafePay Pulse",
            "User-Agent": "SafePayPulse/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=22, context=_SSL_CONTEXT) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
        msg = body.get("choices", [{}])[0].get("message", {})
        content = msg.get("content") or ""
        if isinstance(content, list):
            content = "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
        parsed = _parse_json_object(str(content))
        if parsed:
            actual_model = body.get("model") or model
            print(f"[SafePay AI] OpenRouter OK -> {actual_model}")
            return _normalize_ai_result(parsed, f"openrouter:{actual_model}")
        print(f"[SafePay AI] OpenRouter non-JSON response from {model}")
        return None
    except urllib.error.HTTPError as e:
        print(f"[SafePay AI] OpenRouter HTTP {e.code} on {model}")
        if e.code in (402, 404, 429, 500, 502, 503):
            _mark_cooldown(model_key)
        return None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as e:
        print(f"[SafePay AI] OpenRouter error on {model}: {e}")
        return None


def _call_groq_text(*, api_key: str, model: str, prompt_text: str) -> dict[str, Any] | None:
    model_key = f"groq:{model}"
    if _is_on_cooldown(model_key):
        return None

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text},
        ],
        "temperature": 0.1,
        "max_tokens": 500,
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "SafePayPulse/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=16, context=_SSL_CONTEXT) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
        msg = body.get("choices", [{}])[0].get("message", {})
        content = msg.get("content") or ""
        parsed = _parse_json_object(content)
        if parsed:
            print(f"[SafePay AI] Groq OK -> {model}")
            return _normalize_ai_result(parsed, f"groq:{model}")
        print(f"[SafePay AI] Groq non-JSON response from {model}")
        return None
    except urllib.error.HTTPError as e:
        print(f"[SafePay AI] Groq HTTP {e.code} on {model}")
        if e.code in (404, 429, 500, 502, 503):
            _mark_cooldown(model_key)
        return None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as e:
        print(f"[SafePay AI] Groq error on {model}: {e}")
        return None


def extract_with_ai(
    *,
    text: str,
    filename: str,
    document_type: str,
    expected_amount: float | None = None,
    expected_recipient: str | None = None,
    file_bytes: bytes | None = None,
) -> dict[str, Any] | None:
    """
    Multi-Model Free Waterfall Router (có Smart Cooldown 60s khi gặp 429/lỗi):
    - Ảnh (PNG/JPG): OpenRouter Free Vision (Gemma 4 31B -> Gemma 4 26B -> Nemotron 3.5 Super VL -> openrouter/free).
    - Văn bản / PDF text / Ghi chú: Groq (Qwen 3.8 27B -> GPT-OSS 120B -> 20B) -> OpenRouter Free Text.
    Tự động bỏ qua trong pytest offline trừ khi bật SAFEPAY_FORCE_AI=1.
    """
    if _get_env("SAFEPAY_DISABLE_AI") == "1":
        return None
    if os.getenv("PYTEST_CURRENT_TEST") and _get_env("SAFEPAY_FORCE_AI") != "1":
        return None

    mime_type, _ = mimetypes.guess_type(filename)
    is_image = bool(file_bytes and mime_type and mime_type.startswith("image/"))

    prompt_text = (
        f"Loại tài liệu: {document_type}\n"
        f"Tên tệp: {filename}\n"
        f"Số tiền lệnh chuyển dự kiến: {expected_amount if expected_amount is not None else 'Không rõ'} VND\n"
        f"Người nhận dự kiến: {expected_recipient or 'Không rõ'}\n"
        f"Nội dung văn bản / ghi chú kèm theo:\n{text or '(Hãy đọc trực tiếp chữ và ngữ cảnh bên trong hình ảnh đính kèm)'}"
    )

    openrouter_key = _get_env("OPENROUTER_API_KEY")
    groq_key = _get_env("GROQ_API_KEY")
    if not openrouter_key and not groq_key:
        print("[SafePay AI] No OPENROUTER_API_KEY or GROQ_API_KEY found in .env")
        return None

    # 1. Đầu vào là ẢNH -> chạy OpenRouter Free Vision Waterfall (mạnh nhất -> dự phòng)
    if is_image and openrouter_key:
        for vmodel in OPENROUTER_VISION_MODELS:
            result = _call_openrouter(
                api_key=openrouter_key,
                model=vmodel,
                prompt_text=prompt_text,
                file_bytes=file_bytes,
                mime_type=mime_type,
            )
            if result:
                return result

    # 2. Đầu vào là VĂN BẢN / PDF text / Ghi chú -> ưu tiên Groq (siêu nhanh ~1s)
    if groq_key and text.strip() and not is_image:
        for qmodel in GROQ_TEXT_MODELS:
            result = _call_groq_text(api_key=groq_key, model=qmodel, prompt_text=prompt_text)
            if result:
                return result

    # 3. Backup cho văn bản sang OpenRouter Free Text Waterfall
    if openrouter_key and text.strip():
        for tmodel in OPENROUTER_TEXT_MODELS:
            result = _call_openrouter(
                api_key=openrouter_key,
                model=tmodel,
                prompt_text=prompt_text,
            )
            if result:
                return result

    return None
