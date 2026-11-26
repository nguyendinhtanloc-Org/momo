#!/usr/bin/env python3
"""
Kiểm tra nhanh toàn bộ API key & kết nối trong file .env.
Chạy bằng Python chuẩn (không cần cài thêm thư viện):
    python3 scripts/test_apis.py
"""

from __future__ import annotations

import io
import json
import os
import socket
import struct
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import wave
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file {path}")
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        env[key] = value
    return env


def mask_secret(val: str) -> str:
    if not val:
        return "(trống)"
    if len(val) <= 10:
        return "***"
    return f"{val[:6]}...{val[-4:]}"


def http_json(url: str, payload: dict, headers: dict[str, str], timeout: int = 20) -> tuple[int, dict | str, int]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "NguoiThanTrongLuoi-Test/1.0", **headers},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ms = int((time.perf_counter() - t0) * 1000)
            body = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(body), ms
            except json.JSONDecodeError:
                return resp.status, body, ms
    except urllib.error.HTTPError as e:
        ms = int((time.perf_counter() - t0) * 1000)
        body = e.read().decode("utf-8", errors="replace")
        return e.code, body[:400], ms
    except Exception as e:
        ms = int((time.perf_counter() - t0) * 1000)
        return 0, str(e), ms


def test_gemini(label: str, api_key: str, model: str) -> bool:
    if not api_key:
        print(f"  ⚠️  {label}: CHƯA ĐIỀN (bỏ qua)")
        return False
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "contents": [{"parts": [{"text": 'Trả về đúng JSON {"ok": true, "lang": "vi"} và không thêm chữ nào khác.'}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
    }
    status, body, ms = http_json(url, payload, headers={})
    if status == 200 and isinstance(body, dict):
        text = (
            body.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
            .strip()
        )
        print(f"  ✅ {label} [{model}] ({mask_secret(api_key)}) — OK ({ms}ms) → {text}")
        return True
    print(f"  ❌ {label} [{model}] ({mask_secret(api_key)}) — HTTP {status} ({ms}ms): {body}")
    return False


def test_groq_llm(api_key: str, model: str) -> bool:
    if not api_key:
        print("  ⚠️  GROQ_API_KEY (LLM): CHƯA ĐIỀN")
        return False
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": 'Trả về đúng JSON {"ok": true}'}],
        "temperature": 0,
        "max_tokens": 30,
    }
    status, body, ms = http_json(url, payload, headers={"Authorization": f"Bearer {api_key}"})
    if status == 200 and isinstance(body, dict):
        text = body.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        print(f"  ✅ GROQ LLM [{model}] ({mask_secret(api_key)}) — OK ({ms}ms) → {text}")
        return True
    print(f"  ❌ GROQ LLM [{model}] ({mask_secret(api_key)}) — HTTP {status} ({ms}ms): {body}")
    return False


def make_silent_wav_bytes(duration_sec: float = 0.5, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        n_frames = int(sample_rate * duration_sec)
        wf.writeframes(struct.pack(f"<{n_frames}h", *([0] * n_frames)))
    return buf.getvalue()


def test_groq_stt(api_key: str, model: str) -> bool:
    if not api_key:
        print("  ⚠️  GROQ_API_KEY (STT): CHƯA ĐIỀN")
        return False
    boundary = f"----AgyTestBoundary{uuid.uuid4().hex}"
    wav_bytes = make_silent_wav_bytes()

    parts: list[bytes] = []
    for name, val in [("model", model), ("language", "vi")]:
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{val}\r\n".encode("utf-8")
        )
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="test.wav"\r\n'
        f"Content-Type: audio/wav\r\n\r\n".encode("utf-8")
        + wav_bytes
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body_bytes = b"".join(parts)

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        data=body_bytes,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "NguoiThanTrongLuoi-Test/1.0",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            ms = int((time.perf_counter() - t0) * 1000)
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            print(f"  ✅ GROQ STT [{model}] — OK ({ms}ms) → text={data.get('text', '')!r}")
            return True
    except urllib.error.HTTPError as e:
        ms = int((time.perf_counter() - t0) * 1000)
        err = e.read().decode("utf-8", errors="replace")[:400]
        print(f"  ❌ GROQ STT [{model}] — HTTP {e.code} ({ms}ms): {err}")
        return False
    except Exception as e:
        ms = int((time.perf_counter() - t0) * 1000)
        print(f"  ❌ GROQ STT [{model}] — ERROR ({ms}ms): {e}")
        return False


def test_database(db_url: str) -> bool:
    if not db_url:
        print("  ℹ️  DATABASE_URL: Đang để trống (local sẽ dùng SQLite)")
        return True
    parsed = urllib.parse.urlparse(db_url)
    host = parsed.hostname
    port = parsed.port or 5432
    if not host:
        print("  ❌ DATABASE_URL: Sai định dạng URI (không đọc được host)")
        return False

    # 1. Thử kết nối thật nếu có psycopg / psycopg2
    for mod_name in ("psycopg", "psycopg2"):
        try:
            mod = __import__(mod_name)
            t0 = time.perf_counter()
            with mod.connect(db_url, connect_timeout=10) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1;")
                    val = cur.fetchone()
            ms = int((time.perf_counter() - t0) * 1000)
            print(f"  ✅ DATABASE_URL ({host}:{port}) — SELECT 1 OK qua {mod_name} ({ms}ms) → {val}")
            return True
        except ImportError:
            continue
        except Exception as e:
            print(f"  ❌ DATABASE_URL ({host}:{port}) — Lỗi xác thực/kết nối ({mod_name}): {e}")
            return False

    # 2. Fallback: kiểm tra mở cổng TCP tới host:port
    t0 = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=10):
            ms = int((time.perf_counter() - t0) * 1000)
            print(f"  ✅ DATABASE_URL ({host}:{port}) — TCP kết nối OK ({ms}ms) (cài psycopg để test luôn user/password)")
            return True
    except Exception as e:
        print(f"  ❌ DATABASE_URL ({host}:{port}) — Không kết nối được TCP: {e}")
        return False


def main() -> None:
    print(f"=== KIỂM TRA API & KẾT NỐI TỪ {ENV_PATH} ===\n")
    env = load_env(ENV_PATH)

    gemini_key = env.get("GEMINI_API_KEY", "")
    gemini_backup = env.get("GEMINI_API_KEY_BACKUP", "")
    gemini_primary_model = env.get("GEMINI_PRIMARY_MODEL", "gemini-2.5-flash")
    gemini_fallback_model = env.get("GEMINI_FALLBACK_MODEL", "gemini-2.5-flash-lite")

    groq_key = env.get("GROQ_API_KEY", "")
    groq_stt_model = env.get("GROQ_STT_MODEL", "whisper-large-v3-turbo")
    groq_llm_model = env.get("GROQ_BACKUP_LLM_MODEL", "llama-3.3-70b-versatile")

    db_url = env.get("DATABASE_URL", "")

    print("1) Google Gemini API:")
    ok_g1 = test_gemini("GEMINI_API_KEY (Primary)", gemini_key, gemini_primary_model)
    ok_g1_fb = test_gemini("GEMINI_API_KEY (Fallback model)", gemini_key, gemini_fallback_model)
    if gemini_backup:
        test_gemini("GEMINI_API_KEY_BACKUP", gemini_backup, gemini_primary_model)
    else:
        print("  ℹ️  GEMINI_API_KEY_BACKUP: Chưa điền (khuyến nghị thêm 1 key Gmail phụ để chống 429)")

    print("\n2) Groq API (STT Whisper + Backup LLM):")
    ok_stt = test_groq_stt(groq_key, groq_stt_model)
    ok_gllm = test_groq_llm(groq_key, groq_llm_model)

    print("\n3) Database (Supabase PostgreSQL):")
    ok_db = test_database(db_url)

    print("\n=== TỔNG KẾT ===")
    if ok_g1 and ok_g1_fb and ok_stt and ok_gllm and ok_db:
        print("🎉 Tất cả kết nối lõi đều OK! Sẵn sàng dựng Backend + Frontend.")
    else:
        print("⚠️  Có mục chưa đạt hoặc chưa điền — xem chi tiết dấu ❌ / ⚠️ phía trên.")


if __name__ == "__main__":
    main()
