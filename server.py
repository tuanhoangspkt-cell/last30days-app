import base64
import csv
import hmac
import io
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
IS_CLOUD = bool(
    os.environ.get("RENDER")
    or os.environ.get("PORT")
    or os.environ.get("RAILWAY_ENVIRONMENT")
    or os.environ.get("FLY_APP_NAME")
)
_custom_data_dir = os.environ.get("LAST30DAYS_DATA_DIR", "").strip()
DATA_DIR = Path(_custom_data_dir).resolve() if _custom_data_dir else APP_DIR
USAGE_FILE = DATA_DIR / "usage.json"
WATCHLIST_FILE = DATA_DIR / "watchlist.json"
BOOKMARKS_FILE = DATA_DIR / "bookmarks.json"
KEY_POOL_FILE = DATA_DIR / "key_pool.json"
SETTINGS_FILE = DATA_DIR / "settings.json"

SKILL_SCRIPT_CANDIDATES = [
    APP_DIR / "vendor_skill" / "skills" / "last30days" / "scripts" / "last30days.py",
    Path.home() / ".gemini" / "config" / "skills" / "last30days" / "scripts" / "last30days.py",
    Path(r"d:\AI\last30days-skill\skills\last30days\scripts\last30days.py"),
]
ENV_FILE = (DATA_DIR / ".env") if _custom_data_dir else (Path.home() / ".config" / "last30days" / ".env")
SAVE_DIR = (DATA_DIR / "reports") if _custom_data_dir else (Path.home() / "Documents" / "Last30Days")
CACHE_DIR = SAVE_DIR / ".app_cache"

MANAGED_KEYS = [
    {"name": "SCRAPECREATORS_API_KEY", "label": "ScrapeCreators (TikTok, IG, YouTube, Threads)", "free_note": "10,000 calls miễn phí"},
    {"name": "GEMINI_API_KEY", "label": "Google Gemini (AI Tóm tắt tiếng Việt)", "free_note": "aistudio.google.com"},
    {"name": "OPENAI_API_KEY", "label": "OpenAI (AI Tóm tắt tiếng Việt)", "free_note": "platform.openai.com"},
    {"name": "XAI_API_KEY", "label": "xAI (X / Twitter search)", "free_note": "api.x.ai"},
    {"name": "PERPLEXITY_API_KEY", "label": "Perplexity (Tìm kiếm & tổng hợp web)", "free_note": "perplexity.ai"},
    {"name": "BRAVE_API_KEY", "label": "Brave Search (Tìm kiếm web)", "free_note": "brave.com/search/api"},
]
ALLOWED_KEY_NAMES = {k["name"] for k in MANAGED_KEYS}
POOL_KEY_NAMES = {"SCRAPECREATORS_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "XAI_API_KEY"}
ALLOWED_REGISTERS = {"default", "exec", "dev", "creator", "eli5"}
ALLOWED_SOURCES = {"x", "tiktok", "youtube", "reddit", "instagram", "hackernews", "polymarket", "github", "threads", "pinterest"}

JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()
USAGE_LOCK = threading.Lock()
WATCHLIST_LOCK = threading.Lock()
BOOKMARKS_LOCK = threading.Lock()
KEY_POOL_LOCK = threading.Lock()
SETTINGS_LOCK = threading.Lock()


def find_engine_script() -> Path:
    override = os.environ.get("LAST30DAYS_SCRIPT", "").strip()
    if override and Path(override).is_file():
        return Path(override)
    for path in SKILL_SCRIPT_CANDIDATES:
        if path.is_file():
            return path
    raise FileNotFoundError("Không tìm thấy last30days.py trong thư mục skill.")


def _subprocess_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    if _custom_data_dir:
        env["LAST30DAYS_CONFIG_DIR"] = str(DATA_DIR)
    return env


def mask_secret(val: str) -> str:
    val = val.strip()
    if not val:
        return ""
    if len(val) <= 8:
        return val[:2] + "…" + val[-2:] if len(val) > 4 else "****"
    return val[:4] + "…" + val[-4:]


def read_env_dict() -> dict[str, str]:
    data: dict[str, str] = {}
    if not ENV_FILE.is_file():
        return data
    for raw_line in ENV_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def upsert_env_key(key_name: str, key_value: str) -> None:
    ENV_FILE.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    if ENV_FILE.is_file():
        lines = ENV_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    new_lines: list[str] = []
    replaced = False
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            k = stripped.split("=", 1)[0].strip()
            if k == key_name:
                if key_value:
                    new_lines.append(f"{key_name}={key_value}")
                replaced = True
                continue
        new_lines.append(line)
    if not replaced and key_value:
        new_lines.append(f"{key_name}={key_value}")
    ENV_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def load_usage() -> dict:
    with USAGE_LOCK:
        if USAGE_FILE.is_file():
            try:
                return json.loads(USAGE_FILE.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"scrapecreators_runs": 0, "scrapecreators_exhausted": False, "last_key_mask": ""}


def save_usage(data: dict) -> None:
    with USAGE_LOCK:
        USAGE_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def record_run_usage(exhausted: bool) -> None:
    env_map = read_env_dict()
    sc_mask = mask_secret(env_map.get("SCRAPECREATORS_API_KEY", ""))
    usage = load_usage()
    if sc_mask and usage.get("last_key_mask") != sc_mask:
        usage["scrapecreators_runs"] = 0
        usage["scrapecreators_exhausted"] = False
        usage["last_key_mask"] = sc_mask
    if sc_mask:
        usage["scrapecreators_runs"] = int(usage.get("scrapecreators_runs", 0)) + 1
    if exhausted:
        usage["scrapecreators_exhausted"] = True
    save_usage(usage)


def load_watchlist() -> list[dict]:
    with WATCHLIST_LOCK:
        if WATCHLIST_FILE.is_file():
            try:
                data = json.loads(WATCHLIST_FILE.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []


def save_watchlist(items: list[dict]) -> None:
    with WATCHLIST_LOCK:
        WATCHLIST_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def update_watchlist_stats(topic: str, count: int) -> None:
    items = load_watchlist()
    changed = False
    for item in items:
        if item.get("topic", "").lower() == topic.lower():
            item["last_run_at"] = int(time.time())
            item["last_count"] = count
            changed = True
    if changed:
        save_watchlist(items)


def load_bookmarks() -> list[dict]:
    with BOOKMARKS_LOCK:
        if BOOKMARKS_FILE.is_file():
            try:
                data = json.loads(BOOKMARKS_FILE.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []


def save_bookmarks(items: list[dict]) -> None:
    with BOOKMARKS_LOCK:
        BOOKMARKS_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def load_key_pool() -> dict[str, list[str]]:
    with KEY_POOL_LOCK:
        if KEY_POOL_FILE.is_file():
            try:
                data = json.loads(KEY_POOL_FILE.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return {k: [str(v) for v in vals if str(v).strip()] for k, vals in data.items() if k in POOL_KEY_NAMES and isinstance(vals, list)}
            except Exception:
                pass
        return {k: [] for k in POOL_KEY_NAMES}


def save_key_pool(pool: dict[str, list[str]]) -> None:
    with KEY_POOL_LOCK:
        KEY_POOL_FILE.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")


def load_settings() -> dict:
    with SETTINGS_LOCK:
        if SETTINGS_FILE.is_file():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return {"ai_provider": data.get("ai_provider", "auto")}
            except Exception:
                pass
        return {"ai_provider": "auto"}


def save_settings(data: dict) -> dict:
    ai_p = str(data.get("ai_provider", "auto")).strip().lower()
    if ai_p not in {"auto", "gemini", "openai", "xai"}:
        ai_p = "auto"
    out = {"ai_provider": ai_p}
    with SETTINGS_LOCK:
        SETTINGS_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def test_api_key(key_name: str) -> dict:
    env_map = read_env_dict()
    val = env_map.get(key_name) or os.environ.get(key_name, "")
    if not val:
        return {"ok": False, "message": "Chưa cấu hình key này"}
    t0 = time.time()
    try:
        if key_name == "GEMINI_API_KEY":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={val}"
            resp = _http_post_json(
                url,
                {},
                {
                    "contents": [{"parts": [{"text": "Reply OK"}]}],
                    "generationConfig": {"thinkingConfig": {"thinkingBudget": 0}},
                },
                timeout=15,
            )
            ok = bool(resp.get("candidates"))
            msg = "Gemini 2.5 Flash phản hồi tốt" if ok else "Không nhận được phản hồi"
        elif key_name == "OPENAI_API_KEY":
            resp = _http_post_json(
                "https://api.openai.com/v1/chat/completions",
                {"Authorization": f"Bearer {val}"},
                {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": "OK"}], "max_tokens": 5},
                timeout=15,
            )
            ok = bool(resp.get("choices"))
            msg = "OpenAI gpt-4o-mini phản hồi tốt" if ok else "Không nhận được phản hồi"
        elif key_name == "XAI_API_KEY":
            resp = _http_post_json(
                "https://api.x.ai/v1/chat/completions",
                {"Authorization": f"Bearer {val}"},
                {"model": "grok-3-mini", "messages": [{"role": "user", "content": "OK"}], "max_tokens": 5},
                timeout=15,
            )
            ok = bool(resp.get("choices"))
            msg = "xAI Grok phản hồi tốt (X/Twitter & AI sẵn sàng)" if ok else "Không nhận được phản hồi"
        elif key_name == "SCRAPECREATORS_API_KEY":
            ok = len(val) >= 8
            usage = load_usage()
            if usage.get("scrapecreators_exhausted"):
                ok = False
                msg = "Key đang bị đánh dấu hết credit (HTTP 402)"
            else:
                msg = f"Key hợp lệ (đã chạy {usage.get('scrapecreators_runs', 0)} lượt, chưa báo hết credit)"
        else:
            ok = True
            msg = "Đã lưu key trong cấu hình"
        return {"ok": ok, "latency_ms": int((time.time() - t0) * 1000), "message": msg}
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            raw = exc.read().decode("utf-8", errors="replace")
            j = json.loads(raw)
            err_obj = j.get("error")
            if isinstance(err_obj, dict):
                detail = str(err_obj.get("message") or "")
            elif isinstance(err_obj, str):
                detail = err_obj
        except Exception:
            pass
        hint = ""
        if exc.code == 429:
            hint = "Hết hạn mức / chưa nạp credit hoặc quá tốc độ (HTTP 429)"
        elif exc.code == 403:
            hint = "Bị từ chối quyền / tài khoản chưa có credit (HTTP 403)"
        elif exc.code == 401:
            hint = "API key không hợp lệ (HTTP 401)"
        else:
            hint = f"HTTP {exc.code}"
        msg = f"{hint}: {detail[:140]}" if detail else hint
        return {"ok": False, "latency_ms": int((time.time() - t0) * 1000), "message": msg}
    except Exception as exc:
        return {"ok": False, "latency_ms": int((time.time() - t0) * 1000), "message": f"Lỗi kết nối: {exc}"}


def get_masked_key_pool() -> dict[str, list[dict]]:
    pool = load_key_pool()
    env_map = read_env_dict()
    out: dict[str, list[dict]] = {}
    for k in sorted(POOL_KEY_NAMES):
        active_val = env_map.get(k, "")
        vals = pool.get(k, [])
        out[k] = [
            {"index": i, "masked": mask_secret(v), "active": bool(active_val and v == active_val)}
            for i, v in enumerate(vals)
        ]
    return out


def rotate_scrapecreators_key(log_cb=None) -> str | None:
    pool = load_key_pool()
    candidates = pool.get("SCRAPECREATORS_API_KEY", [])
    if not candidates:
        return None
    env_map = read_env_dict()
    current = env_map.get("SCRAPECREATORS_API_KEY", "")
    next_key = None
    if current in candidates:
        idx = candidates.index(current)
        if idx + 1 < len(candidates):
            next_key = candidates[idx + 1]
    else:
        next_key = candidates[0]
    if not next_key or next_key == current:
        return None
    upsert_env_key("SCRAPECREATORS_API_KEY", next_key)
    os.environ["SCRAPECREATORS_API_KEY"] = next_key
    usage = load_usage()
    usage["scrapecreators_runs"] = 0
    usage["scrapecreators_exhausted"] = False
    usage["last_key_mask"] = mask_secret(next_key)
    save_usage(usage)
    if log_cb:
        log_cb(f"🔄 Key ScrapeCreators hết credit — tự động chuyển sang key dự phòng ({mask_secret(next_key)}) và thử lại...")
    return next_key


def save_rich_history(job_payload: dict) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    rich_id = f"{int(time.time())}-{uuid.uuid4().hex[:6]}"
    record = {
        "rich_id": rich_id,
        "mode": job_payload.get("mode", "single"),
        "topic": job_payload.get("topic", ""),
        "depth": job_payload.get("depth", "default"),
        "data": job_payload.get("data"),
        "ai_summary": job_payload.get("ai_summary"),
        "insights": job_payload.get("insights"),
        "quotes": job_payload.get("quotes", []),
        "elapsed_seconds": job_payload.get("elapsed_seconds", 0),
        "created_at": int(time.time()),
    }
    (CACHE_DIR / f"{rich_id}.json").write_text(
        json.dumps(record, ensure_ascii=False),
        encoding="utf-8",
    )
    return rich_id


def _http_post_json(url: str, headers: dict[str, str], payload: dict, timeout: int = 30) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) last30days-app/2.0",
            **headers,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def generate_ai_summary(topic: str, report_or_pair: dict, is_comparison: bool = False, register: str = "default") -> dict:
    env_map = read_env_dict()
    pool = load_key_pool()
    has_gem = bool(env_map.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY") or pool.get("GEMINI_API_KEY"))
    has_oai = bool(env_map.get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY") or pool.get("OPENAI_API_KEY"))
    has_xai = bool(env_map.get("XAI_API_KEY") or os.environ.get("XAI_API_KEY") or pool.get("XAI_API_KEY"))

    if not has_gem and not has_oai and not has_xai:
        return {"available": False, "provider": None, "text": ""}

    reg_hints = {
        "exec": "Viết theo phong cách báo cáo cho Giám đốc (Executive): đi thẳng vào kết luận quyết định, con số quy mô và tác động kinh doanh.",
        "creator": "Viết theo phong cách Nhà sáng tạo nội dung (Creator): nổi bật các góc nhìn gây tranh cãi, câu nói viral và ý tưởng làm video/bài viết.",
        "dev": "Viết theo phong cách Kỹ sư công nghệ (Dev): ưu tiên chi tiết kỹ thuật, công cụ, so sánh hiệu năng, lỗi thực tế và kiến trúc.",
        "eli5": "Viết cực kỳ dễ hiểu như giải thích cho người mới hoàn toàn (ELI5): câu ngắn, tránh thuật ngữ khó, có ví dụ gần gũi.",
        "default": "Viết ngắn gọn, cân bằng, dễ quét trong 10 giây.",
    }
    style_note = reg_hints.get(register, reg_hints["default"])

    if is_comparison:
        a_rep = report_or_pair.get("a") or {}
        b_rep = report_or_pair.get("b") or {}
        prompt = (
            f"Bạn là chuyên gia phân tích xu hướng. {style_note}\nHãy so sánh ngắn gọn bằng tiếng Việt hai chủ đề:\n"
            f"A: {a_rep.get('query', '')} ({len(a_rep.get('results', []))} kết quả)\n"
            f"Clusters A: {json.dumps((a_rep.get('clusters') or [])[:5], ensure_ascii=False)}\n\n"
            f"B: {b_rep.get('query', '')} ({len(b_rep.get('results', []))} kết quả)\n"
            f"Clusters B: {json.dumps((b_rep.get('clusters') or [])[:5], ensure_ascii=False)}\n\n"
            f"Trả lời bằng 4-5 gạch đầu dòng súc tích: điểm giống, khác biệt nổi bật và bên nào đang được chú ý hơn."
        )
    else:
        clusters = (report_or_pair.get("clusters") or [])[:6]
        results = (report_or_pair.get("results") or [])[:10]
        compact_items = [
            {
                "source": r.get("source"),
                "title": r.get("title"),
                "summary": r.get("summary"),
                "engagement": r.get("engagement"),
            }
            for r in results
        ]
        prompt = (
            f"Bạn là chuyên gia tổng hợp xu hướng cộng đồng. {style_note}\n"
            f"Dựa vào dữ liệu về chủ đề '{topic}', "
            f"hãy viết bản tóm tắt tiếng Việt gồm 4-5 gạch đầu dòng (mỗi ý nêu rõ xu hướng/con số/nguồn nếu có) "
            f"và 1 câu kết luận tổng quan.\n\n"
            f"Clusters: {json.dumps(clusters, ensure_ascii=False)}\n"
            f"Top items: {json.dumps(compact_items, ensure_ascii=False)}"
        )

    text, provider = _call_llm_text(prompt)
    if text:
        return {"available": True, "provider": provider, "text": text}
    return {"available": False, "provider": None, "text": ""}


def _call_llm_text(prompt: str, preferred: str | None = None) -> tuple[str | None, str | None]:
    env_map = read_env_dict()
    pool = load_key_pool()
    pref = (preferred or load_settings().get("ai_provider") or "auto").lower()

    def collect(name: str) -> list[str]:
        out: list[str] = []
        for k in [env_map.get(name, ""), os.environ.get(name, ""), *pool.get(name, [])]:
            if k and k not in out:
                out.append(k)
        return out

    def try_gemini() -> tuple[str | None, str | None]:
        for gkey in collect("GEMINI_API_KEY"):
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gkey}"
                resp = _http_post_json(
                    url,
                    {},
                    {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"thinkingConfig": {"thinkingBudget": 0}},
                    },
                    timeout=30,
                )
                text = resp.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                if text:
                    return text, "Gemini"
            except Exception:
                continue
        return None, None

    def try_openai() -> tuple[str | None, str | None]:
        for okey in collect("OPENAI_API_KEY"):
            try:
                resp = _http_post_json(
                    "https://api.openai.com/v1/chat/completions",
                    {"Authorization": f"Bearer {okey}"},
                    {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3},
                    timeout=30,
                )
                text = resp.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                if text:
                    return text, "OpenAI"
            except Exception:
                continue
        return None, None

    def try_xai() -> tuple[str | None, str | None]:
        for xkey in collect("XAI_API_KEY"):
            try:
                resp = _http_post_json(
                    "https://api.x.ai/v1/chat/completions",
                    {"Authorization": f"Bearer {xkey}"},
                    {"model": "grok-3-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3},
                    timeout=30,
                )
                text = resp.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                if text:
                    return text, "xAI Grok"
            except Exception:
                continue
        return None, None

    runners = {"gemini": try_gemini, "openai": try_openai, "xai": try_xai}
    order = ["gemini", "openai", "xai"]
    if pref in runners:
        order = [pref] + [p for p in order if p != pref]

    for pname in order:
        text, prov = runners[pname]()
        if text:
            return text, prov
    return None, None


def answer_followup_question(question: str, job_payload: dict, history: list[dict] | None = None) -> dict:
    topic = job_payload.get("topic", "")
    data = job_payload.get("data") or {}
    quotes = job_payload.get("quotes") or []
    if job_payload.get("mode") == "compare":
        items = ((data.get("a") or {}).get("results") or [])[:10] + ((data.get("b") or {}).get("results") or [])[:10]
        clusters = ((data.get("a") or {}).get("clusters") or [])[:4] + ((data.get("b") or {}).get("clusters") or [])[:4]
    else:
        items = (data.get("results") or [])[:18]
        clusters = (data.get("clusters") or [])[:6]

    history_block = ""
    if history:
        turns = history[-6:]
        history_block = "\nLịch sử hội thoại trước đó:\n" + "\n".join(
            f"{'Người dùng' if t.get('role') == 'user' else 'Trợ lý'}: {str(t.get('text',''))[:400]}"
            for t in turns
        ) + "\n"

    compact = [{"source": r.get("source"), "title": r.get("title"), "summary": r.get("summary"), "url": r.get("url")} for r in items]
    prompt = (
        f"Bạn là trợ lý nghiên cứu trả lời câu hỏi tiếp nối dựa trên dữ liệu đã thu thập về '{topic}'.\n"
        f"Chỉ sử dụng thông tin trong dữ liệu dưới đây, trả lời súc tích bằng tiếng Việt (markdown gạch đầu dòng dễ đọc, trích dẫn tên nguồn nếu có).\n"
        f"{history_block}"
        f"Câu hỏi hiện tại: {question}\n\n"
        f"Clusters: {json.dumps(clusters, ensure_ascii=False)}\n"
        f"Items: {json.dumps(compact, ensure_ascii=False)}\n"
        f"Quotes: {json.dumps(quotes[:6], ensure_ascii=False)}"
    )
    ans, provider = _call_llm_text(prompt)
    if ans:
        return {"answer": ans, "provider": provider}

    # Local keyword fallback when no AI key is set
    tokens = [t.lower() for t in re.findall(r"\w{2,}", question)]
    scored: list[tuple[int, dict]] = []
    for r in items:
        hay = f"{r.get('title','')} {r.get('summary','')}".lower()
        hits = sum(1 for t in tokens if t in hay)
        if hits > 0:
            scored.append((hits, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [x[1] for x in scored[:4]] or items[:3]
    lines = ["Các thông tin liên quan nhất trong báo cáo vừa tìm được:"]
    for r in top:
        lines.append(f"• [{r.get('source','')}] {r.get('title') or r.get('url')} — {(r.get('summary') or '')[:160]}")
    return {"answer": "\n".join(lines), "provider": "Tìm kiếm cục bộ"}


POSITIVE_CUES = [
    "tăng mạnh", "bùng nổ", "tích cực", "cơ hội", "hồi phục", "khởi sắc", "cởi trói",
    "tốt nhất", "đáng mua", "thành công", "vượt trội", "hút vốn", "kỷ lục", "tiềm năng",
    "bullish", "breakthrough", "growth", "surge", "record", "great", "best", "love",
    "amazing", "win", "boom", "rally", "opportunity", "recommend", "upgrade", "profit",
]
NEGATIVE_CUES = [
    "giảm giá", "cắt lỗ", "khó khăn", "rủi ro", "nợ xấu", "lo ngại", "sụt giảm",
    "toang", "bong bóng", "lừa đảo", "phá sản", "bế tắc", "đóng cửa", "mất việc",
    "thả nổi", "áp lực", "cảnh báo", "tranh cãi", "tẩy chay", "crash", "risk",
    "drop", "bubble", "scam", "ban", "fail", "worst", "debt", "warning", "layoff",
    "slump", "plunge", "crisis", "lawsuit", "delay", "expensive", "overpriced",
]


def analyze_sentiment_and_insights(topic: str, data: dict, quotes: list[dict] | None = None) -> dict:
    results = (data or {}).get("results") or []
    clusters = (data or {}).get("clusters") or []
    quotes = quotes or []
    if not results and not clusters:
        return {
            "positive_pct": 33,
            "neutral_pct": 34,
            "negative_pct": 33,
            "verdict": "Chưa đủ dữ liệu",
            "trend": "Chưa ghi nhận đủ thảo luận nổi bật trong 30 ngày qua.",
            "opportunity": "Thử mở rộng từ khóa hoặc chọn thêm nguồn để lấy thêm tín hiệu.",
            "risk": "Dữ liệu mỏng nên chưa đánh giá được rủi ro chính.",
            "provider": "Cục bộ",
        }

    compact = [
        {"source": r.get("source"), "title": r.get("title"), "summary": (r.get("summary") or "")[:240]}
        for r in results[:14]
    ]
    prompt = (
        f"Phân tích sâu cảm xúc cộng đồng, mâu thuẫn giữa các nguồn và khuyến nghị hành động trong 30 ngày qua cho chủ đề '{topic}' dựa trên dữ liệu sau. "
        f"Trả về ĐÚNG 1 JSON object hợp lệ (không markdown, không giải thích thêm) gồm các khóa:\n"
        f'- "positive_pct": số nguyên 0-100\n'
        f'- "neutral_pct": số nguyên 0-100\n'
        f'- "negative_pct": số nguyên 0-100 (tổng 3 số = 100)\n'
        f'- "verdict": chuỗi ngắn 2-4 chữ bằng tiếng Việt (vd: "Thận trọng & Phân hóa", "Rất tích cực", "Tranh cãi gay gắt")\n'
        f'- "trend": 1-2 câu tiếng Việt về xu hướng lớn nhất\n'
        f'- "opportunity": 1-2 câu tiếng Việt về điểm sáng / cơ hội nổi bật\n'
        f'- "risk": 1-2 câu tiếng Việt về cảnh báo / rủi ro / tranh cãi chính\n'
        f'- "debates": mảng 2-3 chuỗi tiếng Việt nêu rõ điểm mâu thuẫn/tranh cãi giữa các nền tảng hoặc giữa truyền thông vs người dùng thực\n'
        f'- "actions": mảng 3 chuỗi tiếng Việt ngắn gọn nêu 3 hành động cụ thể nên làm ngay dựa trên dữ liệu này\n'
        f'- "suggested_questions": mảng đúng 3 câu hỏi đào sâu thông minh, ngắn gọn bằng tiếng Việt sát đúng nội dung báo cáo\n\n'
        f"Clusters: {json.dumps(clusters[:5], ensure_ascii=False)}\n"
        f"Items: {json.dumps(compact, ensure_ascii=False)}\n"
        f"Quotes: {json.dumps(quotes[:5], ensure_ascii=False)}"
    )
    llm_out, provider = _call_llm_text(prompt)
    if llm_out:
        cleaned = re.sub(r"^```(?:json)?|```$", "", llm_out.strip(), flags=re.MULTILINE).strip()
        try:
            obj = json.loads(cleaned)
            pos = max(0, min(100, int(obj.get("positive_pct", 33))))
            neg = max(0, min(100, int(obj.get("negative_pct", 33))))
            neu = max(0, 100 - pos - neg)
            debates = [str(x).strip() for x in (obj.get("debates") or []) if str(x).strip()][:3]
            actions = [str(x).strip() for x in (obj.get("actions") or []) if str(x).strip()][:3]
            sq = [str(x).strip() for x in (obj.get("suggested_questions") or []) if str(x).strip()][:3]
            return {
                "positive_pct": pos,
                "neutral_pct": neu,
                "negative_pct": neg,
                "verdict": str(obj.get("verdict") or "Đa chiều"),
                "trend": str(obj.get("trend") or ""),
                "opportunity": str(obj.get("opportunity") or ""),
                "risk": str(obj.get("risk") or ""),
                "debates": debates,
                "actions": actions,
                "suggested_questions": sq,
                "provider": provider or "AI",
            }
        except Exception:
            pass

    # Bilingual lexicon fallback when no AI key is configured
    pos_count = 0
    neg_count = 0
    neu_count = 0
    best_pos_item = None
    best_pos_score = 0
    best_neg_item = None
    best_neg_score = 0

    texts_pool = [
        {"title": r.get("title") or "", "summary": r.get("summary") or "", "source": r.get("source") or ""}
        for r in results
    ] + [{"title": q.get("text") or "", "summary": "", "source": "community"} for q in quotes]

    for entry in texts_pool:
        blob = f"{entry['title']} {entry['summary']}".lower()
        p = sum(1 for cue in POSITIVE_CUES if cue in blob)
        n = sum(1 for cue in NEGATIVE_CUES if cue in blob)
        if p > n:
            pos_count += 1
            if p > best_pos_score and entry["title"]:
                best_pos_score = p
                best_pos_item = entry
        elif n > p:
            neg_count += 1
            if n > best_neg_score and entry["title"]:
                best_neg_score = n
                best_neg_item = entry
        else:
            neu_count += 1

    total = max(1, pos_count + neg_count + neu_count)
    pos_pct = round(pos_count * 100 / total)
    neg_pct = round(neg_count * 100 / total)
    neu_pct = max(0, 100 - pos_pct - neg_pct)

    if pos_pct >= neg_pct + 15:
        verdict = "Tích cực / Kỳ vọng"
    elif neg_pct >= pos_pct + 15:
        verdict = "Thận trọng / Lo ngại"
    elif pos_pct >= 25 and neg_pct >= 25:
        verdict = "Tranh cãi hai chiều"
    else:
        verdict = "Trung lập / Quan sát"

    top_cluster = clusters[0] if clusters else None
    trend_text = (
        f"Tâm điểm thảo luận xoay quanh: {top_cluster.get('title', '')}"
        if top_cluster and top_cluster.get("title")
        else f"Ghi nhận {len(results)} bài viết và video thảo luận về {topic} trong 30 ngày qua."
    )
    opp_text = (
        f"Tín hiệu tích cực nổi bật ({best_pos_item['source']}): {best_pos_item['title'][:150]}"
        if best_pos_item
        else "Chưa có nhóm tín hiệu tích cực áp đảo; cộng đồng đang ưu tiên giá trị thực và kiểm chứng thông tin."
    )
    risk_text = (
        f"Mối lo ngại được nhắc nhiều ({best_neg_item['source']}): {best_neg_item['title'][:150]}"
        if best_neg_item
        else "Chưa ghi nhận khủng hoảng lớn, nhưng vẫn nên theo dõi sát biến động từ các bình luận cộng đồng."
    )
    return {
        "positive_pct": pos_pct,
        "neutral_pct": neu_pct,
        "negative_pct": neg_pct,
        "verdict": verdict,
        "trend": trend_text,
        "opportunity": opp_text,
        "risk": risk_text,
        "debates": [
            f"Góc nhìn đa nền tảng đang phân hóa ({pos_pct}% tích cực vs {neg_pct}% lo ngại) xung quanh {topic}."
        ],
        "actions": [
            f"Đối chiếu các nguồn có tương tác cao nhất trước khi ra quyết định về {topic}.",
            "Theo dõi thêm bình luận cộng đồng thực tế thay vì chỉ đọc tiêu đề tin tức.",
        ],
        "suggested_questions": [
            f"Cộng đồng đang tranh cãi gay gắt nhất điều gì về {topic}?",
            f"Những con số hoặc sự kiện quan trọng nhất của {topic} trong tháng qua?",
            f"Nếu theo dõi {topic}, cần lưu ý rủi ro nào trước tiên?",
        ],
        "provider": "Phân tích tự động",
    }


def generate_content_draft(format_type: str, tone: str, job_payload: dict) -> dict:
    topic = job_payload.get("topic") or "Xu hướng 30 ngày qua"
    data = job_payload.get("data") or {}
    quotes = job_payload.get("quotes") or []
    insights = job_payload.get("insights") or {}

    if job_payload.get("mode") == "compare":
        a = data.get("a") or {}
        b = data.get("b") or {}
        clusters = (a.get("clusters") or [])[:3] + (b.get("clusters") or [])[:3]
        results = (a.get("results") or [])[:6] + (b.get("results") or [])[:6]
    else:
        clusters = (data.get("clusters") or [])[:5]
        results = (data.get("results") or [])[:10]

    format_prompts = {
        "facebook": (
            f"Viết 1 bài đăng Facebook / LinkedIn cực cuốn bằng tiếng Việt về chủ đề '{topic}' dựa trên dữ liệu 30 ngày qua. "
            f"Cấu trúc: Câu mở đầu (Hook) gây tò mò -> 3-4 gạch đầu dòng sự thật/con số cụ thể từ dữ liệu -> 1 trích dẫn cộng đồng nổi bật (nếu có) -> Câu hỏi kết mở tương tác + 4 hashtag."
        ),
        "tiktok": (
            f"Viết 1 kịch bản video ngắn 60 giây (TikTok / Reels / Shorts) bằng tiếng Việt về '{topic}' dựa trên dữ liệu 30 ngày qua. "
            f"Chia rõ mốc thời gian: [0-5s] HOOK (gây dừng cuộn), [5-45s] 3 ĐIỂM NÓNG (kèm con số/ví dụ thực tế), [45-60s] KẾT LUẬN & KÊU GỌI BÌNH LUẬN."
        ),
        "email": (
            f"Viết 1 bản tin Email chuyên nghiệp, súc tích bằng tiếng Việt gửi đồng nghiệp/khách hàng tổng hợp diễn biến 30 ngày qua về '{topic}'. "
            f"Gồm: Tiêu đề Email, Chào mở đầu ngắn, 3-4 điểm chính cần nắm, Đánh giá cơ hội/rủi ro, và danh sách 3 link nguồn tham khảo."
        ),
    }
    base_instruction = format_prompts.get(format_type, format_prompts["facebook"])
    tone_line = f"\nGiọng điệu / đối tượng mục tiêu: {tone}" if tone else ""

    compact = [
        {
            "source": r.get("source"),
            "title": r.get("title"),
            "summary": (r.get("summary") or "")[:200],
            "url": r.get("url"),
            "engagement": r.get("engagement"),
        }
        for r in results
    ]
    prompt = (
        f"{base_instruction}{tone_line}\n"
        f"Chỉ dựa vào dữ liệu thật dưới đây, không bịa đặt số liệu:\n"
        f"Insights: {json.dumps(insights, ensure_ascii=False)}\n"
        f"Clusters: {json.dumps(clusters, ensure_ascii=False)}\n"
        f"Items: {json.dumps(compact, ensure_ascii=False)}\n"
        f"Quotes: {json.dumps(quotes[:4], ensure_ascii=False)}"
    )
    text, provider = _call_llm_text(prompt)
    if text:
        return {"text": text, "provider": provider}

    # Structured Vietnamese fallback template when no AI key is set
    bullets = []
    for c in clusters[:4]:
        title = c.get("title") or ""
        if title:
            bullets.append(f"• {title}")
    if not bullets:
        for r in results[:4]:
            bullets.append(f"• [{r.get('source','')}] {r.get('title') or r.get('url')}")
    bullet_block = "\n".join(bullets) or f"• Cộng đồng đang bàn luận sôi nổi về {topic}."
    quote_line = f'\n💬 Một bình luận đáng chú ý từ cộng đồng:\n"{quotes[0]["text"]}" — {quotes[0]["author"]}\n' if quotes else ""
    links_block = "\n".join(f"- {r.get('title') or r.get('url')}: {r.get('url')}" for r in results[:3] if r.get("url"))
    slug_tag = re.sub(r"[^a-zA-Z0-9]+", "", topic.title())[:24] or "XuHuong"

    if format_type == "tiktok":
        draft = (
            f"🎬 KỊCH BẢN VIDEO 60S: {topic.upper()}\n\n"
            f"[0-5s | HOOK]\n"
            f"30 ngày qua, cộng đồng đang xôn xao điều gì về {topic}? Đây là bức tranh thật không phải ai cũng nói cho bạn biết!\n\n"
            f"[5-45s | 3 ĐIỂM NÓNG TỪ DỮ LIỆU]\n"
            f"{bullet_block}\n"
            f"{quote_line}\n"
            f"[45-60s | KẾT & CTA]\n"
            f"Tâm lý chung hiện tại: {insights.get('verdict', 'Phân hóa rõ nét')}. "
            f"Bạn thuộc phe lạc quan hay đứng ngoài quan sát? Bình luận bên dưới nhé!"
        )
    elif format_type == "email":
        draft = (
            f"Tiêu đề: [Điểm tin 30 ngày] Cập nhật nhanh về {topic}\n\n"
            f"Chào anh/chị,\n\n"
            f"Dưới đây là tổng hợp nhanh các diễn biến và phản ứng cộng đồng đáng chú ý nhất trong 30 ngày qua về {topic} ({len(results)} nguồn tin tổng hợp):\n\n"
            f"1. Điểm nóng nổi bật:\n{bullet_block}\n\n"
            f"2. Nhận định nhanh:\n"
            f"- Tâm lý chung: {insights.get('verdict', 'Đa chiều')}\n"
            f"- Cơ hội: {insights.get('opportunity', 'Đang mở ra cho người có chiến lược dài hạn.')}\n"
            f"- Rủi ro cần lưu ý: {insights.get('risk', 'Cần theo dõi sát các phản hồi trái chiều.')}\n\n"
            f"3. Nguồn tham khảo:\n{links_block}\n\n"
            f"Trân trọng,"
        )
    else:
        draft = (
            f"🔥 {topic.upper()} TRONG 30 NGÀY QUA: CỘNG ĐỒNG ĐANG NÓI GÌ?\n\n"
            f"Mình vừa quét {len(results)} nguồn thảo luận & video từ TikTok, YouTube, Reddit trong tháng qua. Dưới đây là những điểm nóng nhất:\n\n"
            f"{bullet_block}\n"
            f"{quote_line}\n"
            f"👉 Nhịp cảm xúc thị trường: {insights.get('verdict', 'Phân hóa rõ rệt')}.\n"
            f"Góc nhìn của bạn về {topic} giai đoạn này thế nào? Cùng thảo luận bên dưới nhé!\n\n"
            f"#{slug_tag} #XuHuong30Ngay #PhanTichThiTruong #Last30Days"
        )
    return {"text": draft, "provider": "Mẫu tự động (thêm Gemini/OpenAI key để AI viết sáng tạo hơn)"}


def _google_translate_vi(text: str) -> str:
    text = text.strip()
    if not text:
        return ""
    q = urllib.parse.quote(text[:1200])
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=vi&dt=t&q={q}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    return "".join(seg[0] for seg in (data[0] or []) if seg and seg[0])


def translate_items_to_vi(items: list[dict]) -> dict[str, dict]:
    subset = items[:20]
    prompt = (
        "Dịch trường 'title' và 'summary' của danh sách JSON sau sang tiếng Việt tự nhiên. "
        "Giữ nguyên 'id'. Trả về JSON array hợp lệ, không giải thích thêm:\n"
        + json.dumps(subset, ensure_ascii=False)
    )
    llm_out, _ = _call_llm_text(prompt)
    if llm_out:
        cleaned = re.sub(r"^```(?:json)?|```$", "", llm_out.strip(), flags=re.MULTILINE).strip()
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                return {str(x["id"]): {"title": x.get("title", ""), "summary": x.get("summary", "")} for x in parsed if "id" in x}
        except Exception:
            pass

    out: dict[str, dict] = {}
    for it in subset:
        tid = str(it.get("id", ""))
        if not tid:
            continue
        try:
            t_vi = _google_translate_vi(it.get("title", "")) if it.get("title") else ""
            s_vi = _google_translate_vi(it.get("summary", "")) if it.get("summary") else ""
            out[tid] = {"title": t_vi, "summary": s_vi}
        except Exception:
            out[tid] = {"title": it.get("title", ""), "summary": it.get("summary", "")}
    return out


TASK_NAME = "Last30DaysWatchlistDaily"


def get_schedule_status() -> dict:
    if sys.platform != "win32":
        return {"enabled": False, "supported": False, "time": "08:00"}
    proc = subprocess.run(
        ["schtasks", "/Query", "/TN", TASK_NAME, "/FO", "LIST", "/V"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return {"enabled": False, "supported": True, "time": "08:00"}
    m = re.search(r"Start Time:\s*(\d{1,2}:\d{2})", proc.stdout)
    return {"enabled": True, "supported": True, "time": m.group(1) if m else "08:00"}


def set_daily_schedule(hhmm: str) -> dict:
    if sys.platform != "win32":
        raise RuntimeError("Lịch chạy tự động Windows chỉ khả dụng khi chạy cục bộ trên Windows.")
    if not re.match(r"^\d{2}:\d{2}$", hhmm):
        raise ValueError("Giờ phải có định dạng HH:MM (vd: 08:00)")
    runner = APP_DIR / "run_watchlist_once.py"
    tr_cmd = f'"{sys.executable}" "{runner}"'
    proc = subprocess.run(
        ["schtasks", "/Create", "/SC", "DAILY", "/TN", TASK_NAME, "/TR", tr_cmd, "/ST", hhmm, "/F"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "Không tạo được lịch tự động")
    return {"enabled": True, "supported": True, "time": hhmm}


def delete_daily_schedule() -> dict:
    if sys.platform != "win32":
        return {"enabled": False, "supported": False, "time": "08:00"}
    subprocess.run(
        ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {"enabled": False, "supported": True, "time": "08:00"}


def run_diagnose() -> dict:
    script = find_engine_script()
    env = _subprocess_env()
    proc = subprocess.run(
        [sys.executable, str(script), "--diagnose"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=20,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "Diagnose failed")
    return json.loads(proc.stdout)


def run_doctor(live: bool = False) -> dict:
    script = find_engine_script()
    env = _subprocess_env()
    args = [sys.executable, str(script), "doctor", "--probe" if live else "--cached", "--json"]
    proc = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=45 if live else 20,
    )
    if not proc.stdout.strip():
        raise RuntimeError(proc.stderr.strip() or "Doctor failed")
    return json.loads(proc.stdout)


def check_corpus_dir(raw_path: str) -> dict:
    if IS_CLOUD:
        return {"valid": False, "path": raw_path, "files": 0, "error": "Thư mục tài liệu cục bộ chỉ khả dụng khi chạy trên máy tính cá nhân."}
    p = Path(raw_path.strip()).expanduser()
    if not raw_path.strip() or not p.is_dir():
        return {"valid": False, "path": raw_path, "files": 0, "error": "Thư mục không tồn tại"}
    exts = {".md", ".txt", ".pdf"}
    count = 0
    for f in p.rglob("*"):
        if f.is_file() and f.suffix.lower() in exts:
            count += 1
            if count >= 500:
                break
    return {"valid": True, "path": str(p.resolve()), "files": count}


def compute_history_diff(old_id: str, new_id: str) -> dict:
    old_path = (CACHE_DIR / f"{old_id}.json").resolve()
    new_path = (CACHE_DIR / f"{new_id}.json").resolve()
    if (
        CACHE_DIR.resolve() not in old_path.parents
        or CACHE_DIR.resolve() not in new_path.parents
        or not old_path.is_file()
        or not new_path.is_file()
    ):
        raise FileNotFoundError("Không tìm thấy 1 trong 2 báo cáo cần so sánh")

    old_rec = json.loads(old_path.read_text(encoding="utf-8"))
    new_rec = json.loads(new_path.read_text(encoding="utf-8"))

    old_data = old_rec.get("data") or {}
    new_data = new_rec.get("data") or {}
    old_res = old_data.get("results") or []
    new_res = new_data.get("results") or []
    old_clusters = old_data.get("clusters") or []
    new_clusters = new_data.get("clusters") or []

    old_ins = old_rec.get("insights") or analyze_sentiment_and_insights(old_rec.get("topic", ""), old_data, old_rec.get("quotes") or [])
    new_ins = new_rec.get("insights") or analyze_sentiment_and_insights(new_rec.get("topic", ""), new_data, new_rec.get("quotes") or [])

    def sum_metrics(items: list[dict]) -> dict:
        views = sum(int((r.get("engagement") or {}).get("views") or 0) for r in items)
        likes = sum(int((r.get("engagement") or {}).get("likes") or (r.get("engagement") or {}).get("score") or (r.get("engagement") or {}).get("points") or 0) for r in items)
        return {"count": len(items), "views": views, "likes": likes}

    m_old = sum_metrics(old_res)
    m_new = sum_metrics(new_res)

    old_urls = {r.get("url") for r in old_res if r.get("url")}
    old_titles_norm = {re.sub(r"\W+", "", (c.get("title") or "").lower())[:36] for c in old_clusters}
    new_titles_norm = {re.sub(r"\W+", "", (c.get("title") or "").lower())[:36] for c in new_clusters}

    emerging_clusters = [
        c for c in new_clusters
        if re.sub(r"\W+", "", (c.get("title") or "").lower())[:36] not in old_titles_norm
    ][:6]
    faded_clusters = [
        c for c in old_clusters
        if re.sub(r"\W+", "", (c.get("title") or "").lower())[:36] not in new_titles_norm
    ][:6]
    new_items = [r for r in new_res if r.get("url") not in old_urls][:8]

    prompt = (
        f"So sánh biến động giữa 2 thời điểm cho chủ đề '{new_rec.get('topic','')}' bằng tiếng Việt (3-4 gạch đầu dòng ngắn):\n"
        f"Cũ ({old_rec.get('created_at')}): cảm xúc {old_ins.get('verdict')} (tích cực {old_ins.get('positive_pct')}%, tiêu cực {old_ins.get('negative_pct')}%), cụm: {[c.get('title') for c in old_clusters[:4]]}\n"
        f"Mới ({new_rec.get('created_at')}): cảm xúc {new_ins.get('verdict')} (tích cực {new_ins.get('positive_pct')}%, tiêu cực {new_ins.get('negative_pct')}%), cụm: {[c.get('title') for c in new_clusters[:4]]}\n"
        f"Chỉ ra rõ điểm mới nổi bật nhất và hướng dịch chuyển tâm lý cộng đồng."
    )
    ai_text, ai_provider = _call_llm_text(prompt)

    return {
        "old": {
            "rich_id": old_id,
            "topic": old_rec.get("topic", ""),
            "created_at": old_rec.get("created_at", 0),
            "metrics": m_old,
            "insights": old_ins,
        },
        "new": {
            "rich_id": new_id,
            "topic": new_rec.get("topic", ""),
            "created_at": new_rec.get("created_at", 0),
            "metrics": m_new,
            "insights": new_ins,
        },
        "deltas": {
            "count": m_new["count"] - m_old["count"],
            "views": m_new["views"] - m_old["views"],
            "likes": m_new["likes"] - m_old["likes"],
            "positive_pct": int(new_ins.get("positive_pct", 0)) - int(old_ins.get("positive_pct", 0)),
            "negative_pct": int(new_ins.get("negative_pct", 0)) - int(old_ins.get("negative_pct", 0)),
        },
        "emerging_clusters": emerging_clusters,
        "faded_clusters": faded_clusters,
        "new_items": new_items,
        "ai_summary": {"available": bool(ai_text), "provider": ai_provider, "text": ai_text or ""},
    }


def extract_quotes_from_saved_md(started_at: float) -> list[dict]:
    if not SAVE_DIR.is_dir():
        return []
    recent_files = [
        p for p in SAVE_DIR.glob("*.md")
        if p.stat().st_mtime >= started_at - 2
    ]
    if not recent_files:
        return []
    latest = max(recent_files, key=lambda p: p.stat().st_mtime)
    text = latest.read_text(encoding="utf-8", errors="replace")
    marker = "## Top Community Comments"
    if marker not in text:
        return []
    section = text.split(marker, 1)[1]
    if "\n## " in section:
        section = section.split("\n## ", 1)[0]
    quotes: list[dict] = []
    for raw_line in section.splitlines():
        line = raw_line.strip()
        if not line.startswith('- "'):
            continue
        m = re.match(r'^-\s+"(.+?)"\s+(?:🎵|🔴|🟠|🔵|🟡|📸)?\s*(.+?)\s+—\s+(https?://\S+)', line)
        if m:
            quotes.append({
                "text": m.group(1),
                "author": m.group(2).strip(),
                "url": m.group(3).strip(),
            })
        if len(quotes) >= 6:
            break
    return quotes


def _register_proc(job_id: str, proc: subprocess.Popen) -> None:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if job is not None:
            job.setdefault("procs", []).append(proc)


def _is_cancelled(job_id: str) -> bool:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        return bool(job and job.get("cancelled"))


def execute_engine_command(job_id: str, args: list[str], log_cb, allow_retry: bool = True) -> tuple[dict, bool]:
    script = find_engine_script()
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(script), *args]

    env = _subprocess_env()

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    _register_proc(job_id, proc)
    collected_logs: list[str] = []

    def read_stderr() -> None:
        assert proc.stderr is not None
        for raw_line in proc.stderr:
            line = raw_line.strip()
            if not line:
                continue
            collected_logs.append(line)
            log_cb(line)

    stderr_thread = threading.Thread(target=read_stderr, daemon=True)
    stderr_thread.start()
    stdout_text, _ = proc.communicate()
    stderr_thread.join(timeout=5)

    if _is_cancelled(job_id):
        raise RuntimeError("Đã hủy theo yêu cầu người dùng.")

    logs_text = "\n".join(collected_logs).lower()
    exhausted = (
        "payment-required" in logs_text
        or "credits exhausted" in logs_text
        or "http 402" in logs_text
        or "out of credits" in logs_text
    )

    if proc.returncode != 0:
        if exhausted and allow_retry and rotate_scrapecreators_key(log_cb):
            return execute_engine_command(job_id, args, log_cb, allow_retry=False)
        tail = "\n".join(collected_logs[-5:]) if collected_logs else ""
        record_run_usage(exhausted)
        raise RuntimeError(f"Engine thoát với mã {proc.returncode}. {tail}".strip())

    data = json.loads(stdout_text)
    src_status = data.get("source_status") or {}
    if any(v == "payment-required" for v in src_status.values()):
        exhausted = True
    if exhausted and allow_retry and rotate_scrapecreators_key(log_cb):
        return execute_engine_command(job_id, args, log_cb, allow_retry=False)
    record_run_usage(exhausted)
    return data, exhausted


def build_research_args(
    topic: str,
    depth: str,
    sources: list[str] | None = None,
    *,
    days: int = 30,
    register: str = "default",
    corpus_dir: str = "",
    x_handle: str = "",
    hiring_signals: bool = False,
    competitors: int = 0,
    competitors_list: str = "",
) -> list[str]:
    clean_handle = x_handle.strip().lstrip("@")
    if not clean_handle and re.match(r"^@[A-Za-z0-9_]{1,20}$", topic.strip()):
        clean_handle = topic.strip().lstrip("@")
    args = [
        topic,
        "--emit=json",
        "--json-profile=agent",
        "--auto-resolve",
        "--no-browser-cookies",
        f"--save-dir={SAVE_DIR}",
    ]
    if depth == "quick":
        args.append("--quick")
    elif depth == "deep":
        args.append("--deep")
    if days in {7, 14, 30, 90} and days != 30:
        args.extend(["--days", str(days)])
    if register in ALLOWED_REGISTERS and register != "default":
        args.extend(["--register", register])
    if corpus_dir and not IS_CLOUD:
        p = Path(corpus_dir.strip()).expanduser()
        if p.is_dir():
            args.extend(["--corpus", str(p.resolve())])
    if clean_handle:
        args.extend(["--x-handle", clean_handle])
    if hiring_signals:
        args.append("--hiring-signals")
    if competitors_list.strip():
        args.extend(["--competitors-list", competitors_list.strip()])
    elif competitors and 1 <= competitors <= 4:
        args.extend(["--competitors", str(competitors)])
    if sources:
        clean = [s for s in sources if s in ALLOWED_SOURCES]
        if clean:
            args.extend(["--search", ",".join(clean)])
    return args


def append_job_log(job_id: str, line: str) -> None:
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            return
        job["logs"].append(line)
        if len(job["logs"]) > 140:
            job["logs"] = job["logs"][-140:]


def run_research_worker(
    job_id: str,
    topic: str,
    depth: str,
    sources: list[str] | None,
    days: int = 30,
    register: str = "default",
    corpus_dir: str = "",
    x_handle: str = "",
) -> None:
    try:
        started_at = JOBS[job_id]["started_at"]
        data, exhausted = execute_engine_command(
            job_id,
            build_research_args(topic, depth, sources, days=days, register=register, corpus_dir=corpus_dir, x_handle=x_handle),
            lambda l: append_job_log(job_id, l),
        )
        append_job_log(job_id, "Đang tạo tóm tắt tiếng Việt (nếu có AI key)...")
        quotes = extract_quotes_from_saved_md(started_at)
        ai_summary = generate_ai_summary(topic, data, is_comparison=False, register=register)
        insights = analyze_sentiment_and_insights(topic, data, quotes)
        update_watchlist_stats(topic, len(data.get("results") or []))
        elapsed = round(time.time() - started_at, 1)
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            job["data"] = data
            job["ai_summary"] = ai_summary
            job["insights"] = insights
            job["quotes"] = quotes
            job["api_warning"] = exhausted
            job["elapsed_seconds"] = elapsed
            rich_id = save_rich_history(job)
            job["rich_id"] = rich_id
            job["status"] = "done"
    except Exception as exc:
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            if job.get("cancelled"):
                job["status"] = "cancelled"
            else:
                job["status"] = "error"
                job["error"] = str(exc)


def run_company_worker(
    job_id: str,
    company: str,
    depth: str,
    days: int,
    register: str,
    hiring_signals: bool,
    with_competitors: bool,
    competitors_list: str,
) -> None:
    try:
        started_at = JOBS[job_id]["started_at"]
        data, exhausted = execute_engine_command(
            job_id,
            build_research_args(
                company,
                depth,
                None,
                days=days,
                register=register,
                hiring_signals=hiring_signals,
                competitors=2 if (with_competitors and not competitors_list) else 0,
                competitors_list=competitors_list if with_competitors else "",
            ),
            lambda l: append_job_log(job_id, l),
        )
        quotes = extract_quotes_from_saved_md(started_at)
        if data.get("comparison") and isinstance(data.get("results"), list):
            # Multi-competitor comparison payload from --competitors
            entities = data.get("results") or []
            primary_rep = (entities[0].get("report") if entities else {}) or {}
            ai_summary = generate_ai_summary(
                f"{company} & đối thủ",
                {"a": primary_rep, "b": (entities[1].get("report") if len(entities) > 1 else {}) or {}},
                is_comparison=True,
                register=register,
            )
            insights = analyze_sentiment_and_insights(company, primary_rep, quotes)
            mode_out = "company_competitors"
        else:
            ai_summary = generate_ai_summary(company, data, is_comparison=False, register=register)
            insights = analyze_sentiment_and_insights(company, data, quotes)
            mode_out = "single"
        elapsed = round(time.time() - started_at, 1)
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["mode"] = mode_out
            job["finished_at"] = time.time()
            job["data"] = data
            job["ai_summary"] = ai_summary
            job["insights"] = insights
            job["quotes"] = quotes
            job["api_warning"] = exhausted
            job["elapsed_seconds"] = elapsed
            job["rich_id"] = save_rich_history(job)
            job["status"] = "done"
    except Exception as exc:
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            if job.get("cancelled"):
                job["status"] = "cancelled"
            else:
                job["status"] = "error"
                job["error"] = str(exc)


def run_compare_worker(
    job_id: str,
    topic_a: str,
    topic_b: str,
    depth: str,
    sources: list[str] | None,
    days: int = 30,
    register: str = "default",
) -> None:
    try:
        started_at = JOBS[job_id]["started_at"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_a = pool.submit(
                execute_engine_command,
                job_id,
                build_research_args(topic_a, depth, sources, days=days, register=register),
                lambda l: append_job_log(job_id, f"[A] {l}"),
            )
            fut_b = pool.submit(
                execute_engine_command,
                job_id,
                build_research_args(topic_b, depth, sources, days=days, register=register),
                lambda l: append_job_log(job_id, f"[B] {l}"),
            )
            data_a, exh_a = fut_a.result()
            data_b, exh_b = fut_b.result()

        pair = {"a": data_a, "b": data_b}
        append_job_log(job_id, "Đang tạo phân tích so sánh...")
        ai_summary = generate_ai_summary(f"{topic_a} vs {topic_b}", pair, is_comparison=True, register=register)
        elapsed = round(time.time() - started_at, 1)

        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            job["data"] = pair
            job["ai_summary"] = ai_summary
            job["api_warning"] = exh_a or exh_b
            job["elapsed_seconds"] = elapsed
            job["rich_id"] = save_rich_history(job)
            job["status"] = "done"
    except Exception as exc:
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            if job.get("cancelled"):
                job["status"] = "cancelled"
            else:
                job["status"] = "error"
                job["error"] = str(exc)


def run_trending_worker(job_id: str, domain: str, depth: str) -> None:
    try:
        started_at = JOBS[job_id]["started_at"]
        args = ["--discover"]
        if domain:
            args.append(domain)
        args.extend(["--emit=json", "--no-browser-cookies"])
        if depth == "quick":
            args.append("--discover-shallow")
        data, exhausted = execute_engine_command(
            job_id,
            args,
            lambda l: append_job_log(job_id, l),
        )
        elapsed = round(time.time() - started_at, 1)
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            job["data"] = data
            job["api_warning"] = exhausted
            job["elapsed_seconds"] = elapsed
            job["rich_id"] = save_rich_history(job)
            job["status"] = "done"
    except Exception as exc:
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            if job.get("cancelled"):
                job["status"] = "cancelled"
            else:
                job["status"] = "error"
                job["error"] = str(exc)


def run_watchlist_batch_worker(job_id: str) -> None:
    try:
        items = load_watchlist()
        total = len(items)
        batch_results: list[dict] = []
        any_exh = False
        for idx, item in enumerate(items, start=1):
            if _is_cancelled(job_id):
                raise RuntimeError("Đã hủy theo yêu cầu.")
            topic = item.get("topic", "").strip()
            depth = item.get("depth", "default")
            if not topic:
                continue
            append_job_log(job_id, f"[{idx}/{total}] Đang cập nhật: {topic}")
            t0 = time.time()
            try:
                data, exh = execute_engine_command(
                    job_id,
                    build_research_args(topic, depth, None),
                    lambda l: append_job_log(job_id, f"  {l}"),
                )
                any_exh = any_exh or exh
                quotes = extract_quotes_from_saved_md(t0)
                ai_summary = generate_ai_summary(topic, data, is_comparison=False)
                insights = analyze_sentiment_and_insights(topic, data, quotes)
                count = len(data.get("results") or [])
                update_watchlist_stats(topic, count)
                rich_id = save_rich_history(
                    {
                        "mode": "single",
                        "topic": topic,
                        "depth": depth,
                        "data": data,
                        "ai_summary": ai_summary,
                        "insights": insights,
                        "quotes": quotes,
                        "elapsed_seconds": round(time.time() - t0, 1),
                    }
                )
                batch_results.append({"topic": topic, "count": count, "rich_id": rich_id, "error": None})
            except Exception as exc:
                if _is_cancelled(job_id):
                    raise
                batch_results.append({"topic": topic, "count": 0, "rich_id": None, "error": str(exc)})

        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            job["data"] = {"items": batch_results}
            job["api_warning"] = any_exh
            job["status"] = "done"
    except Exception as exc:
        with JOBS_LOCK:
            job = JOBS[job_id]
            job["finished_at"] = time.time()
            if job.get("cancelled"):
                job["status"] = "cancelled"
            else:
                job["status"] = "error"
                job["error"] = str(exc)


def build_export_html(job: dict) -> str:
    import html as html_lib

    esc = html_lib.escape
    topic = esc(job.get("topic", ""))
    ai = job.get("ai_summary") or {}
    ai_html = ""
    if ai.get("text"):
        ai_html = f"""
        <section class="card ai">
          <h2>✨ Tóm tắt AI ({esc(ai.get('provider') or '')})</h2>
          <div class="pre">{esc(ai['text'])}</div>
        </section>"""

    if job.get("mode") == "compare":
        pair = job.get("data") or {}
        a = pair.get("a") or {}
        b = pair.get("b") or {}
        def render_col(rep: dict) -> str:
            items_html = "".join(
                f'<li><a href="{esc(r.get("url",""))}" target="_blank">{esc(r.get("title") or r.get("url",""))}</a> '
                f'<span class="tag">{esc(r.get("source",""))}</span></li>'
                for r in (rep.get("results") or [])[:15]
            )
            return f'<div class="card"><h3>{esc(rep.get("query",""))} ({len(rep.get("results",[]))} kết quả)</h3><ul>{items_html}</ul></div>'
        body_html = f'<div class="grid2">{render_col(a)}{render_col(b)}</div>'
    elif job.get("mode") == "trending":
        rep = job.get("data") or {}
        items_html = "".join(
            f'<div class="card"><h3>#{r.get("rank","")} {esc(r.get("topic",""))}</h3>'
            f'<p>{esc(r.get("why_spiking",""))}</p></div>'
            for r in (rep.get("results") or [])
        )
        body_html = f'<h2>🔥 Xu hướng nổi bật</h2>{items_html}'
    else:
        rep = job.get("data") or {}
        clusters_html = "".join(
            f'<div class="card"><h3>{esc(c.get("title",""))}</h3><p>{esc(c.get("summary",""))}</p></div>'
            for c in (rep.get("clusters") or [])[:8]
        )
        items_html = "".join(
            f'<li><span class="tag">{esc(r.get("source",""))}</span> '
            f'<a href="{esc(r.get("url",""))}" target="_blank">{esc(r.get("title") or r.get("url",""))}</a>'
            f'<p>{esc(r.get("summary",""))}</p></li>'
            for r in (rep.get("results") or [])
        )
        body_html = f'<h2>🔥 Chủ đề nổi bật</h2>{clusters_html}<h2>📌 Chi tiết nguồn tin</h2><ul>{items_html}</ul>'

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<title>last30days - {topic}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 900px; margin: 32px auto; padding: 0 20px; color: #1c1917; background: #faf9f6; line-height: 1.7; }}
.card {{ background: #fff; border: 1px solid #e7e5e4; border-radius: 12px; padding: 16px; margin-bottom: 14px; }}
.ai {{ border-left: 4px solid #4f46e5; }}
.pre {{ white-space: pre-wrap; }}
.tag {{ background: #f3f1ec; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
</style>
</head>
<body>
<h1>📰 {topic}</h1>
<p style="color:#78716c">Báo cáo tổng hợp 30 ngày qua • {time.strftime("%Y-%m-%d %H:%M")}</p>
{ai_html}
{body_html}
</body>
</html>"""


def build_export_csv(job: dict) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Nguồn", "Tiêu đề", "Ngày đăng", "Lượt xem", "Lượt thích / Điểm", "Bình luận", "Tóm tắt", "Link"])

    def write_results(items: list[dict], prefix: str = "") -> None:
        for r in items:
            eng = r.get("engagement") or {}
            views = eng.get("views") or 0
            likes = eng.get("likes") or eng.get("score") or eng.get("points") or 0
            cmts = eng.get("num_comments") or eng.get("comments") or 0
            src = f"{prefix}{r.get('source', '')}"
            writer.writerow([
                src,
                r.get("title") or r.get("url") or "",
                (r.get("published_at") or "")[:10],
                views,
                likes,
                cmts,
                (r.get("summary") or "").replace("\n", " "),
                r.get("url") or "",
            ])

    data = job.get("data") or {}
    if job.get("mode") == "compare":
        write_results((data.get("a") or {}).get("results") or [], "[A] ")
        write_results((data.get("b") or {}).get("results") or [], "[B] ")
    elif job.get("mode") == "company_competitors":
        for ent in (data.get("results") or []):
            write_results((ent.get("report") or {}).get("results") or [], f"[{ent.get('entity','')}] ")
    else:
        write_results(data.get("results") or [])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def build_export_slides(job: dict) -> str:
    import html as html_lib

    esc = html_lib.escape
    topic = esc(job.get("topic", "last30days"))
    data = job.get("data") or {}
    ai = job.get("ai_summary") or {}
    ins = job.get("insights") or {}
    quotes = job.get("quotes") or []

    if job.get("mode") == "compare":
        results = ((data.get("a") or {}).get("results") or []) + ((data.get("b") or {}).get("results") or [])
        clusters = ((data.get("a") or {}).get("clusters") or [])[:3] + ((data.get("b") or {}).get("clusters") or [])[:3]
    else:
        results = data.get("results") or []
        clusters = data.get("clusters") or []

    total_views = sum(int((r.get("engagement") or {}).get("views") or 0) for r in results)
    total_likes = sum(int((r.get("engagement") or {}).get("likes") or (r.get("engagement") or {}).get("score") or (r.get("engagement") or {}).get("points") or 0) for r in results)

    slides: list[str] = []
    # Slide 1: Cover
    slides.append(f"""
    <section class="slide cover">
      <div class="kicker">BÁO CÁO CỘNG ĐỒNG 30 NGÀY QUA • LAST30DAYS</div>
      <h1>{topic}</h1>
      <div class="kpi-row">
        <div class="kpi"><strong>{len(results)}</strong><span>Nguồn thảo luận</span></div>
        <div class="kpi"><strong>{total_views:,}</strong><span>Tổng lượt xem</span></div>
        <div class="kpi"><strong>{total_likes:,}</strong><span>Lượt thích / Điểm</span></div>
      </div>
      <div class="foot-note">Tạo ngày {time.strftime("%d/%m/%Y %H:%M")} • Nhấn phím ← → để chuyển slide</div>
    </section>""")

    # Slide 2: Executive Brief
    if ai.get("text"):
        slides.append(f"""
        <section class="slide">
          <div class="kicker">TÓM TẮT ĐIỀU HÀNH ({esc(ai.get('provider') or 'AI')})</div>
          <h2>Bức tranh nhanh trong 10 giây</h2>
          <div class="brief-text">{esc(ai['text'])}</div>
        </section>""")

    # Slide 3: Sentiment + 3 Pillars
    if ins:
        pos = int(ins.get("positive_pct", 33))
        neu = int(ins.get("neutral_pct", 34))
        neg = int(ins.get("negative_pct", 33))
        slides.append(f"""
        <section class="slide">
          <div class="kicker">NHỊP CẢM XÚC CỘNG ĐỒNG • {esc(ins.get('verdict') or '')}</div>
          <h2>Xu hướng, Cơ hội &amp; Rủi ro</h2>
          <div class="sbar">
            <div style="width:{pos}%;background:#10b981"></div>
            <div style="width:{neu}%;background:#94a3b8"></div>
            <div style="width:{neg}%;background:#f43f5e"></div>
          </div>
          <div class="slegend">Tích cực {pos}% • Trung lập {neu}% • Lo ngại {neg}%</div>
          <div class="cols3">
            <div class="box"><h3>📈 Xu hướng chính</h3><p>{esc(ins.get('trend') or '')}</p></div>
            <div class="box"><h3>💡 Cơ hội</h3><p>{esc(ins.get('opportunity') or '')}</p></div>
            <div class="box"><h3>⚠️ Rủi ro</h3><p>{esc(ins.get('risk') or '')}</p></div>
          </div>
        </section>""")

    # Slide 4: Debates & Actions
    debates = ins.get("debates") or []
    actions = ins.get("actions") or []
    if debates or actions:
        d_li = "".join(f"<li>{esc(x)}</li>" for x in debates)
        a_li = "".join(f"<li>{esc(x)}</li>" for x in actions)
        slides.append(f"""
        <section class="slide">
          <div class="kicker">GÓC NHÌN PHẢN BIỆN &amp; HÀNH ĐỘNG</div>
          <h2>Mâu thuẫn đa nguồn &amp; Khuyến nghị</h2>
          <div class="cols2">
            <div class="box"><h3>⚖️ Điểm tranh cãi giữa các nguồn</h3><ul>{d_li}</ul></div>
            <div class="box"><h3>🎯 Khuyến nghị hành động</h3><ul>{a_li}</ul></div>
          </div>
        </section>""")

    # Slide 5: Top Stories
    if clusters:
        c_cards = "".join(
            f'<div class="box"><h3>{i+1}. {esc(c.get("title",""))}</h3><p>{esc((c.get("summary") or "")[:220])}</p></div>'
            for i, c in enumerate(clusters[:4])
        )
        slides.append(f"""
        <section class="slide">
          <div class="kicker">CÂU CHUYỆN ĐÁNG CHÚ Ý</div>
          <h2>Các chủ đề dẫn dắt tháng qua</h2>
          <div class="cols2">{c_cards}</div>
        </section>""")

    # Slide 6: Community Quotes
    if quotes:
        q_cards = "".join(
            f'<blockquote class="qbox"><p>“{esc(q.get("text",""))}”</p><footer>{esc(q.get("author",""))}</footer></blockquote>'
            for q in quotes[:4]
        )
        slides.append(f"""
        <section class="slide">
          <div class="kicker">TIẾNG NÓI NGƯỜI DÙNG THỰC</div>
          <h2>Cộng đồng đang nói gì?</h2>
          <div class="cols2">{q_cards}</div>
        </section>""")

    # Slide 7: Top Links
    links_li = "".join(
        f'<li><span class="tag">{esc(r.get("source",""))}</span> <a href="{esc(r.get("url",""))}" target="_blank">{esc(r.get("title") or r.get("url",""))}</a></li>'
        for r in results[:8]
    )
    slides.append(f"""
    <section class="slide">
      <div class="kicker">NGUỒN THAM KHẢO CHÍNH</div>
      <h2>Top đường dẫn nổi bật</h2>
      <ul class="ref-list">{links_li}</ul>
    </section>""")

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<title>Slides — {topic}</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b0d12; color: #f3f4f6; overflow: hidden; }}
.deck {{ width: 100vw; height: 100vh; position: relative; }}
.slide {{ position: absolute; inset: 0; padding: 56px 76px; display: none; flex-direction: column; justify-content: center; background: radial-gradient(ellipse 80% 55% at 50% -10%, rgba(99,102,241,0.22), #0b0d12 70%); }}
.slide.active {{ display: flex; }}
.kicker {{ font-size: 13px; font-weight: 800; letter-spacing: 0.1em; color: #818cf8; margin-bottom: 12px; }}
h1 {{ font-size: 52px; margin: 0 0 28px; line-height: 1.15; max-width: 960px; }}
h2 {{ font-size: 34px; margin: 0 0 22px; }}
h3 {{ font-size: 18px; margin: 0 0 10px; color: #fff; }}
.kpi-row {{ display: flex; gap: 28px; margin-bottom: 32px; flex-wrap: wrap; }}
.kpi {{ background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 16px; padding: 18px 26px; min-width: 190px; }}
.kpi strong {{ display: block; font-size: 34px; color: #fff; }}
.kpi span {{ font-size: 13px; color: #9ca3af; }}
.brief-text {{ font-size: 20px; line-height: 1.7; white-space: pre-wrap; max-width: 980px; color: #e2e8f0; background: rgba(255,255,255,0.04); padding: 26px 30px; border-radius: 18px; border-left: 4px solid #818cf8; overflow-y: auto; max-height: 66vh; }}
.sbar {{ height: 14px; border-radius: 999px; overflow: hidden; display: flex; gap: 3px; margin-bottom: 10px; max-width: 720px; }}
.slegend {{ font-size: 14px; color: #9ca3af; margin-bottom: 24px; }}
.cols3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
.cols2 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; }}
.box {{ background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 16px; padding: 20px 22px; }}
.box p, .box li {{ font-size: 16px; line-height: 1.6; color: #cbd5e1; margin: 0 0 8px; }}
.box ul {{ padding-left: 18px; margin: 0; }}
.qbox {{ margin: 0; background: rgba(251,191,36,0.08); border-left: 4px solid #fbbf24; border-radius: 14px; padding: 20px 22px; }}
.qbox p {{ font-size: 17px; font-style: italic; margin: 0 0 10px; color: #fef3c7; }}
.qbox footer {{ font-size: 13px; color: #9ca3af; }}
.ref-list {{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; }}
.ref-list a {{ color: #93c5fd; text-decoration: none; font-size: 17px; }}
.tag {{ background: rgba(129,140,248,0.2); color: #c7d2fe; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; margin-right: 8px; }}
.foot-note {{ position: absolute; bottom: 26px; left: 76px; font-size: 13px; color: #64748b; }}
.controls {{ position: fixed; right: 28px; bottom: 22px; display: flex; align-items: center; gap: 10px; z-index: 20; }}
.controls button {{ background: rgba(255,255,255,0.1); color: #fff; border: 1px solid rgba(255,255,255,0.16); border-radius: 10px; padding: 8px 14px; font-size: 13px; font-weight: 600; cursor: pointer; }}
.controls button:hover {{ background: rgba(129,140,248,0.35); }}
@media print {{
  body {{ overflow: visible; background: #0b0d12; }}
  .slide {{ position: relative; display: flex !important; page-break-after: always; height: 100vh; }}
  .controls {{ display: none; }}
}}
</style>
</head>
<body>
<div class="deck">{"".join(slides)}</div>
<div class="controls">
  <button onclick="go(-1)">← Trước</button>
  <span id="counter" style="font-size:13px;color:#9ca3af">1 / {len(slides)}</span>
  <button onclick="go(1)">Sau →</button>
  <button onclick="window.print()">🖨️ In PDF</button>
</div>
<script>
const slides = Array.from(document.querySelectorAll('.slide'));
let idx = 0;
function show(i) {{
  idx = Math.max(0, Math.min(slides.length - 1, i));
  slides.forEach((s, n) => s.classList.toggle('active', n === idx));
  document.getElementById('counter').textContent = (idx + 1) + ' / ' + slides.length;
}}
function go(d) {{ show(idx + d); }}
document.addEventListener('keydown', (e) => {{
  if (e.key === 'ArrowRight' || e.key === ' ') go(1);
  if (e.key === 'ArrowLeft') go(-1);
}});
show(0);
</script>
</body>
</html>"""


class AppHandler(BaseHTTPRequestHandler):
    server_version = "Last30DaysApp/2.0"

    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, payload: dict | list, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        ctype, _ = mimetypes.guess_type(str(path))
        if path.suffix == ".js":
            ctype = "application/javascript; charset=utf-8"
        elif path.suffix == ".css":
            ctype = "text/css; charset=utf-8"
        elif path.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        if "vendor" in path.parts:
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Pragma", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def _check_auth(self) -> bool:
        expected_pw = os.environ.get("APP_PASSWORD", "").strip()
        if not expected_pw:
            return True
        expected_user = os.environ.get("APP_USERNAME", "admin").strip() or "admin"
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Basic "):
            try:
                decoded = base64.b64decode(auth[6:].strip()).decode("utf-8", errors="replace")
                user, _, pw = decoded.partition(":")
                if hmac.compare_digest(user, expected_user) and hmac.compare_digest(pw, expected_pw):
                    return True
            except Exception:
                pass
        body = b"Authentication required"
        self.send_response(HTTPStatus.UNAUTHORIZED)
        self.send_header("WWW-Authenticate", 'Basic realm="last30days Web App"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        return False

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in {"/api/ping", "/"}:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8" if parsed.path == "/api/ping" else "text/html; charset=utf-8")
            self.end_headers()
            return
        self.send_response(HTTPStatus.NOT_FOUND)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/ping":
            self._send_json({"ok": True, "cloud": IS_CLOUD})
            return

        if not self._check_auth():
            return

        if path == "/":
            self._send_file(STATIC_DIR / "index.html")
            return

        if path.startswith("/static/"):
            rel = unquote(path[len("/static/"):])
            target = (STATIC_DIR / rel).resolve()
            if STATIC_DIR.resolve() not in target.parents:
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            self._send_file(target)
            return

        if path == "/api/health":
            try:
                diag = run_diagnose()
                usage = load_usage()
                env_map = read_env_dict()
                has_ai = bool(
                    env_map.get("GEMINI_API_KEY")
                    or env_map.get("OPENAI_API_KEY")
                    or env_map.get("XAI_API_KEY")
                    or os.environ.get("GEMINI_API_KEY")
                    or os.environ.get("OPENAI_API_KEY")
                    or os.environ.get("XAI_API_KEY")
                )
                self._send_json(
                    {
                        "ok": True,
                        "available_sources": diag.get("available_sources", []),
                        "has_scrapecreators": bool(diag.get("has_scrapecreators")),
                        "has_ai_key": has_ai,
                        "usage": usage,
                    }
                )
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return

        if path == "/api/keys":
            env_map = read_env_dict()
            usage = load_usage()
            keys_info = []
            for item in MANAGED_KEYS:
                file_val = env_map.get(item["name"], "")
                env_val = os.environ.get(item["name"], "")
                raw_val = file_val or env_val
                src = "file" if file_val else ("env" if env_val else "")
                keys_info.append(
                    {
                        "name": item["name"],
                        "label": item["label"],
                        "free_note": item["free_note"],
                        "present": bool(raw_val),
                        "masked": mask_secret(raw_val),
                        "source": src,
                    }
                )
            self._send_json({"keys": keys_info, "usage": usage, "pool": get_masked_key_pool(), "cloud": IS_CLOUD})
            return

        if path == "/api/doctor":
            live = "live=1" in (parsed.query or "")
            try:
                self._send_json(run_doctor(live=live))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        if path == "/api/watchlist":
            self._send_json({"items": load_watchlist()})
            return

        if path == "/api/bookmarks":
            self._send_json({"items": load_bookmarks()})
            return

        if path == "/api/schedule":
            self._send_json(get_schedule_status())
            return

        if path == "/api/settings":
            self._send_json(load_settings())
            return

        if path.startswith("/api/jobs/") and (path.endswith("/export-html") or path.endswith("/export-csv") or path.endswith("/export-slides")):
            kind = "csv" if path.endswith("/export-csv") else "slides" if path.endswith("/export-slides") else "html"
            suffix = f"/export-{kind}"
            job_id = path[len("/api/jobs/"):-len(suffix)]
            with JOBS_LOCK:
                job = JOBS.get(job_id)
                if not job or job.get("status") != "done":
                    self.send_error(HTTPStatus.NOT_FOUND, "Job not ready")
                    return
                slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", job.get("topic", "report")).strip("-") or "report"
                if kind == "csv":
                    body = build_export_csv(job)
                    ctype = "text/csv; charset=utf-8"
                    disp = f'attachment; filename="last30days-{slug[:40]}.csv"'
                elif kind == "slides":
                    body = build_export_slides(job).encode("utf-8")
                    ctype = "text/html; charset=utf-8"
                    disp = f'inline; filename="last30days-slides-{slug[:40]}.html"'
                else:
                    body = build_export_html(job).encode("utf-8")
                    ctype = "text/html; charset=utf-8"
                    disp = f'attachment; filename="last30days-{slug[:40]}.html"'
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", disp)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/api/jobs/"):
            job_id = path[len("/api/jobs/"):]
            with JOBS_LOCK:
                job = JOBS.get(job_id)
                if not job:
                    self._send_json({"error": "Không tìm thấy tác vụ"}, status=404)
                    return
                end_ts = job.get("finished_at") or time.time()
                payload = {
                    "id": job["id"],
                    "mode": job.get("mode", "single"),
                    "topic": job["topic"],
                    "depth": job["depth"],
                    "status": job["status"],
                    "logs": list(job["logs"]),
                    "data": job["data"],
                    "ai_summary": job.get("ai_summary"),
                    "insights": job.get("insights"),
                    "quotes": job.get("quotes", []),
                    "rich_id": job.get("rich_id"),
                    "error": job["error"],
                    "api_warning": bool(job.get("api_warning")),
                    "elapsed_seconds": round(end_ts - job["started_at"], 1),
                }
            self._send_json(payload)
            return

        if path == "/api/history":
            rich_items = []
            if CACHE_DIR.is_dir():
                for f in sorted(CACHE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:25]:
                    try:
                        obj = json.loads(f.read_text(encoding="utf-8"))
                        rich_items.append(
                            {
                                "type": "rich",
                                "rich_id": obj.get("rich_id"),
                                "mode": obj.get("mode", "single"),
                                "topic": obj.get("topic", f.stem),
                                "created_at": obj.get("created_at", int(f.stat().st_mtime)),
                            }
                        )
                    except Exception:
                        continue
            md_items = []
            if SAVE_DIR.is_dir():
                for f in sorted(SAVE_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:15]:
                    md_items.append(
                        {
                            "type": "md",
                            "name": f.name,
                            "created_at": int(f.stat().st_mtime),
                        }
                    )
            self._send_json({"rich": rich_items, "md": md_items})
            return

        if path.startswith("/api/history/rich/") and (path.endswith("/export-html") or path.endswith("/export-csv") or path.endswith("/export-slides")):
            kind = "csv" if path.endswith("/export-csv") else "slides" if path.endswith("/export-slides") else "html"
            suffix = f"/export-{kind}"
            rich_id = unquote(path[len("/api/history/rich/"):-len(suffix)])
            target = (CACHE_DIR / f"{rich_id}.json").resolve()
            if CACHE_DIR.resolve() not in target.parents or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Report not found")
                return
            saved = json.loads(target.read_text(encoding="utf-8"))
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", saved.get("topic", "report")).strip("-") or "report"
            if kind == "csv":
                body = build_export_csv(saved)
                ctype = "text/csv; charset=utf-8"
                disp = f'attachment; filename="last30days-{slug[:40]}.csv"'
            elif kind == "slides":
                body = build_export_slides(saved).encode("utf-8")
                ctype = "text/html; charset=utf-8"
                disp = f'inline; filename="last30days-slides-{slug[:40]}.html"'
            else:
                body = build_export_html(saved).encode("utf-8")
                ctype = "text/html; charset=utf-8"
                disp = f'attachment; filename="last30days-{slug[:40]}.html"'
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", disp)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/api/history/rich/"):
            rich_id = unquote(path[len("/api/history/rich/"):])
            target = (CACHE_DIR / f"{rich_id}.json").resolve()
            if CACHE_DIR.resolve() not in target.parents or not target.is_file():
                self._send_json({"error": "Không tìm thấy báo cáo"}, status=404)
                return
            self._send_json(json.loads(target.read_text(encoding="utf-8")))
            return

        if path.startswith("/api/history/"):
            filename = unquote(path[len("/api/history/"):])
            target = (SAVE_DIR / filename).resolve()
            if SAVE_DIR.resolve() not in target.parents or not target.is_file():
                self._send_json({"error": "Không tìm thấy tệp"}, status=404)
                return
            content = target.read_text(encoding="utf-8", errors="replace")
            self._send_json({"name": target.name, "content": content})
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_DELETE(self) -> None:
        if not self._check_auth():
            return
        parsed = urlparse(self.path)
        if parsed.path == "/api/schedule":
            self._send_json(delete_daily_schedule())
            return
        if parsed.path.startswith("/api/watchlist/"):
            wid = parsed.path[len("/api/watchlist/"):]
            items = [x for x in load_watchlist() if x.get("id") != wid]
            save_watchlist(items)
            self._send_json({"items": items})
            return
        if parsed.path.startswith("/api/bookmarks/"):
            bid = parsed.path[len("/api/bookmarks/"):]
            items = [x for x in load_bookmarks() if x.get("id") != bid]
            save_bookmarks(items)
            self._send_json({"items": items})
            return
        if parsed.path.startswith("/api/keys/"):
            key_name = unquote(parsed.path[len("/api/keys/"):]).strip()
            if key_name not in ALLOWED_KEY_NAMES:
                self._send_json({"error": "Tên API key không hợp lệ"}, status=400)
                return
            upsert_env_key(key_name, "")
            os.environ.pop(key_name, None)
            if key_name == "SCRAPECREATORS_API_KEY":
                usage = load_usage()
                usage["scrapecreators_runs"] = 0
                usage["scrapecreators_exhausted"] = False
                usage["last_key_mask"] = ""
                save_usage(usage)
            self._send_json({"ok": True, "deleted": key_name})
            return
        if parsed.path.startswith("/api/key-pool/"):
            rest = parsed.path[len("/api/key-pool/"):].split("/")
            if len(rest) == 2 and rest[0] in POOL_KEY_NAMES and rest[1].isdigit():
                pool = load_key_pool()
                idx = int(rest[1])
                vals = pool.get(rest[0], [])
                if 0 <= idx < len(vals):
                    vals.pop(idx)
                    pool[rest[0]] = vals
                    save_key_pool(pool)
                self._send_json({"pool": get_masked_key_pool()})
                return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if not self._check_auth():
            return
        parsed = urlparse(self.path)

        if parsed.path.startswith("/api/jobs/") and parsed.path.endswith("/cancel"):
            job_id = parsed.path[len("/api/jobs/"):-len("/cancel")]
            with JOBS_LOCK:
                job = JOBS.get(job_id)
                if not job:
                    self._send_json({"error": "Không tìm thấy tác vụ"}, status=404)
                    return
                job["cancelled"] = True
                job["status"] = "cancelled"
                procs = list(job.get("procs") or [])
            for p in procs:
                try:
                    p.terminate()
                except Exception:
                    pass
            self._send_json({"ok": True})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"error": "Dữ liệu JSON không hợp lệ"}, status=400)
            return

        if parsed.path == "/api/bookmarks":
            url = str(body.get("url", "")).strip()
            title = str(body.get("title", "")).strip()
            if not url:
                self._send_json({"error": "Thiếu đường dẫn bài viết"}, status=400)
                return
            items = load_bookmarks()
            existing = next((x for x in items if x.get("url") == url), None)
            if existing:
                items = [x for x in items if x.get("url") != url]
                save_bookmarks(items)
                self._send_json({"saved": False, "items": items})
                return
            items.insert(
                0,
                {
                    "id": uuid.uuid4().hex[:8],
                    "url": url,
                    "title": title or url,
                    "source": str(body.get("source", "")),
                    "summary": str(body.get("summary", ""))[:260],
                    "topic": str(body.get("topic", "")),
                    "saved_at": int(time.time()),
                },
            )
            save_bookmarks(items)
            self._send_json({"saved": True, "items": items})
            return

        if parsed.path == "/api/insights":
            payload = body.get("job_payload") or {}
            topic = payload.get("topic", "")
            data = payload.get("data") or {}
            quotes = payload.get("quotes") or []
            self._send_json(analyze_sentiment_and_insights(topic, data, quotes))
            return

        if parsed.path == "/api/content-studio":
            fmt = str(body.get("format", "facebook")).strip().lower()
            tone = str(body.get("tone", "")).strip()
            payload = body.get("job_payload")
            job_id = str(body.get("job_id", "")).strip()
            if not payload and job_id:
                with JOBS_LOCK:
                    payload = JOBS.get(job_id)
            if not payload:
                self._send_json({"error": "Không tìm thấy dữ liệu báo cáo"}, status=404)
                return
            self._send_json(generate_content_draft(fmt, tone, payload))
            return

        if parsed.path == "/api/schedule":
            hhmm = str(body.get("time", "08:00")).strip()
            try:
                self._send_json(set_daily_schedule(hhmm))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if parsed.path == "/api/settings":
            self._send_json(save_settings(body))
            return

        if parsed.path == "/api/keys/test":
            key_name = str(body.get("key_name", "")).strip()
            if key_name not in ALLOWED_KEY_NAMES:
                self._send_json({"ok": False, "message": "Key không hợp lệ"}, status=400)
                return
            self._send_json(test_api_key(key_name))
            return

        if parsed.path == "/api/keys/reveal":
            if IS_CLOUD and not os.environ.get("APP_PASSWORD", "").strip():
                self._send_json(
                    {"ok": False, "error": "Cần đặt biến APP_PASSWORD trên Render để bật sao chép API key an toàn."},
                    status=403,
                )
                return
            key_name = str(body.get("key_name", "")).strip()
            if key_name not in ALLOWED_KEY_NAMES:
                self._send_json({"ok": False, "error": "Key không hợp lệ"}, status=400)
                return
            pool_idx = body.get("pool_index")
            if pool_idx is not None:
                pool = load_key_pool()
                vals = pool.get(key_name, [])
                try:
                    idx = int(pool_idx)
                    val = vals[idx] if 0 <= idx < len(vals) else ""
                except Exception:
                    val = ""
            else:
                env_map = read_env_dict()
                val = env_map.get(key_name) or os.environ.get(key_name, "")
            if not val:
                self._send_json({"ok": False, "error": "Chưa có giá trị cho key này"}, status=404)
                return
            self._send_json({"ok": True, "key_name": key_name, "value": val})
            return

        if parsed.path == "/api/ask":
            question = str(body.get("question", "")).strip()
            job_id = str(body.get("job_id", "")).strip()
            rich_data = body.get("job_payload")
            history = body.get("history") or []
            if not question:
                self._send_json({"error": "Vui lòng nhập câu hỏi"}, status=400)
                return
            payload = rich_data
            if not payload and job_id:
                with JOBS_LOCK:
                    payload = JOBS.get(job_id)
            if not payload:
                self._send_json({"error": "Không tìm thấy dữ liệu báo cáo để hỏi"}, status=404)
                return
            self._send_json(answer_followup_question(question, payload, history=history))
            return

        if parsed.path == "/api/translate":
            items = body.get("items") or []
            if not isinstance(items, list) or not items:
                self._send_json({"translations": {}})
                return
            self._send_json({"translations": translate_items_to_vi(items)})
            return

        if parsed.path == "/api/keys":
            key_name = str(body.get("key_name", "")).strip()
            key_value = str(body.get("key_value", "")).strip()
            if key_name not in ALLOWED_KEY_NAMES:
                self._send_json({"error": "Tên API key không được hỗ trợ"}, status=400)
                return
            if not key_value:
                self._send_json({"error": "Vui lòng dán API key mới"}, status=400)
                return
            upsert_env_key(key_name, key_value)
            os.environ[key_name] = key_value
            if key_name == "SCRAPECREATORS_API_KEY":
                usage = load_usage()
                usage["scrapecreators_runs"] = 0
                usage["scrapecreators_exhausted"] = False
                usage["last_key_mask"] = mask_secret(key_value)
                save_usage(usage)
            self._send_json({"ok": True, "name": key_name, "masked": mask_secret(key_value)})
            return

        if parsed.path == "/api/watchlist/run-all":
            items = load_watchlist()
            if not items:
                self._send_json({"error": "Danh sách theo dõi đang trống"}, status=400)
                return
            job_id = uuid.uuid4().hex[:12]
            with JOBS_LOCK:
                JOBS[job_id] = {
                    "id": job_id,
                    "mode": "watchlist_batch",
                    "topic": f"Cập nhật {len(items)} chủ đề theo dõi",
                    "depth": "default",
                    "status": "running",
                    "logs": [f"Bắt đầu cập nhật {len(items)} chủ đề trong Watchlist..."],
                    "data": None,
                    "ai_summary": None,
                    "error": None,
                    "api_warning": False,
                    "cancelled": False,
                    "procs": [],
                    "started_at": time.time(),
                    "finished_at": None,
                }
            threading.Thread(target=run_watchlist_batch_worker, args=(job_id,), daemon=True).start()
            self._send_json({"job_id": job_id}, status=202)
            return

        if parsed.path == "/api/watchlist":
            topic = str(body.get("topic", "")).strip()
            depth = str(body.get("depth", "default")).strip().lower()
            if not topic:
                self._send_json({"error": "Thiếu tên chủ đề"}, status=400)
                return
            items = load_watchlist()
            if not any(x.get("topic", "").lower() == topic.lower() for x in items):
                items.insert(
                    0,
                    {
                        "id": uuid.uuid4().hex[:8],
                        "topic": topic,
                        "depth": depth if depth in {"quick", "default", "deep"} else "default",
                        "last_run_at": None,
                        "last_count": None,
                    },
                )
                save_watchlist(items)
            self._send_json({"items": items})
            return

        if parsed.path == "/api/trending":
            domain = str(body.get("domain", "")).strip()
            depth = str(body.get("depth", "default")).strip().lower()
            if depth not in {"quick", "default", "deep"}:
                depth = "default"
            job_id = uuid.uuid4().hex[:12]
            label = f"Đang hot: {domain}" if domain else "Đang hot 30 ngày qua (Tổng hợp)"
            with JOBS_LOCK:
                JOBS[job_id] = {
                    "id": job_id,
                    "mode": "trending",
                    "topic": label,
                    "depth": depth,
                    "status": "running",
                    "logs": [f"Đang quét xu hướng: {label}"],
                    "data": None,
                    "ai_summary": None,
                    "error": None,
                    "api_warning": False,
                    "cancelled": False,
                    "procs": [],
                    "started_at": time.time(),
                    "finished_at": None,
                }
            threading.Thread(target=run_trending_worker, args=(job_id, domain, depth), daemon=True).start()
            self._send_json({"job_id": job_id}, status=202)
            return

        if parsed.path == "/api/check-dir":
            self._send_json(check_corpus_dir(str(body.get("path", ""))))
            return

        if parsed.path == "/api/history/diff":
            old_id = str(body.get("old_id", "")).strip()
            new_id = str(body.get("new_id", "")).strip()
            if not old_id or not new_id or old_id == new_id:
                self._send_json({"error": "Vui lòng chọn 2 báo cáo khác nhau để so sánh biến động"}, status=400)
                return
            try:
                self._send_json(compute_history_diff(old_id, new_id))
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if parsed.path == "/api/key-pool":
            key_name = str(body.get("key_name", "")).strip()
            action = str(body.get("action", "add")).strip()
            if key_name not in POOL_KEY_NAMES:
                self._send_json({"error": "Key này không hỗ trợ kho xoay vòng"}, status=400)
                return
            pool = load_key_pool()
            vals = pool.get(key_name, [])
            if action == "activate":
                idx = int(body.get("index", -1))
                if 0 <= idx < len(vals):
                    chosen = vals[idx]
                    upsert_env_key(key_name, chosen)
                    os.environ[key_name] = chosen
                    if key_name == "SCRAPECREATORS_API_KEY":
                        usage = load_usage()
                        usage["scrapecreators_runs"] = 0
                        usage["scrapecreators_exhausted"] = False
                        usage["last_key_mask"] = mask_secret(chosen)
                        save_usage(usage)
                    self._send_json({"ok": True, "pool": get_masked_key_pool()})
                    return
                self._send_json({"error": "Không tìm thấy key trong kho"}, status=404)
                return
            key_value = str(body.get("key_value", "")).strip()
            if not key_value:
                self._send_json({"error": "Vui lòng nhập API key dự phòng"}, status=400)
                return
            env_map = read_env_dict()
            cur = env_map.get(key_name, "")
            if cur and cur not in vals:
                vals.insert(0, cur)
            if key_value not in vals:
                vals.append(key_value)
            pool[key_name] = vals
            save_key_pool(pool)
            self._send_json({"ok": True, "pool": get_masked_key_pool()})
            return

        if parsed.path == "/api/company":
            company = str(body.get("company", "")).strip()
            depth = str(body.get("depth", "default")).strip().lower()
            days = int(body.get("days", 30) or 30)
            register = str(body.get("register", "default")).strip().lower()
            hiring_signals = bool(body.get("hiring_signals", True))
            with_competitors = bool(body.get("with_competitors", False))
            competitors_list = str(body.get("competitors_list", "")).strip()
            if not company:
                self._send_json({"error": "Vui lòng nhập tên công ty hoặc thương hiệu"}, status=400)
                return
            if depth not in {"quick", "default", "deep"}:
                depth = "default"
            job_id = uuid.uuid4().hex[:12]
            label = f"{company} & đối thủ" if with_competitors else company
            with JOBS_LOCK:
                JOBS[job_id] = {
                    "id": job_id,
                    "mode": "single",
                    "topic": label,
                    "depth": depth,
                    "status": "running",
                    "logs": [f"Đang phân tích doanh nghiệp: {label}"],
                    "data": None,
                    "ai_summary": None,
                    "error": None,
                    "api_warning": False,
                    "cancelled": False,
                    "procs": [],
                    "started_at": time.time(),
                    "finished_at": None,
                }
            threading.Thread(
                target=run_company_worker,
                args=(job_id, company, depth, days, register, hiring_signals, with_competitors, competitors_list),
                daemon=True,
            ).start()
            self._send_json({"job_id": job_id}, status=202)
            return

        if parsed.path == "/api/compare":
            topic_a = str(body.get("topic_a", "")).strip()
            topic_b = str(body.get("topic_b", "")).strip()
            depth = str(body.get("depth", "default")).strip().lower()
            sources = body.get("sources") or None
            days = int(body.get("days", 30) or 30)
            register = str(body.get("register", "default")).strip().lower()
            if not topic_a or not topic_b:
                self._send_json({"error": "Vui lòng nhập đủ cả Chủ đề A và Chủ đề B"}, status=400)
                return
            if depth not in {"quick", "default", "deep"}:
                depth = "default"

            job_id = uuid.uuid4().hex[:12]
            with JOBS_LOCK:
                JOBS[job_id] = {
                    "id": job_id,
                    "mode": "compare",
                    "topic": f"{topic_a} vs {topic_b}",
                    "depth": depth,
                    "status": "running",
                    "logs": [f"Đang so sánh song song: {topic_a} vs {topic_b}"],
                    "data": None,
                    "ai_summary": None,
                    "error": None,
                    "api_warning": False,
                    "cancelled": False,
                    "procs": [],
                    "started_at": time.time(),
                    "finished_at": None,
                }
            threading.Thread(
                target=run_compare_worker,
                args=(job_id, topic_a, topic_b, depth, sources, days, register),
                daemon=True,
            ).start()
            self._send_json({"job_id": job_id}, status=202)
            return

        if parsed.path == "/api/research":
            topic = str(body.get("topic", "")).strip()
            depth = str(body.get("depth", "default")).strip().lower()
            sources = body.get("sources") or None
            days = int(body.get("days", 30) or 30)
            register = str(body.get("register", "default")).strip().lower()
            corpus_dir = str(body.get("corpus_dir", "")).strip()
            x_handle = str(body.get("x_handle", "")).strip()
            if not topic and x_handle:
                topic = f"@{x_handle.lstrip('@')}"
            if not topic:
                self._send_json({"error": "Vui lòng nhập chủ đề cần nghiên cứu"}, status=400)
                return
            if depth not in {"quick", "default", "deep"}:
                depth = "default"

            job_id = uuid.uuid4().hex[:12]
            with JOBS_LOCK:
                JOBS[job_id] = {
                    "id": job_id,
                    "mode": "single",
                    "topic": topic,
                    "depth": depth,
                    "status": "running",
                    "logs": [f"Đang khởi tạo nghiên cứu cho: {topic}"],
                    "data": None,
                    "ai_summary": None,
                    "error": None,
                    "api_warning": False,
                    "cancelled": False,
                    "procs": [],
                    "started_at": time.time(),
                    "finished_at": None,
                }

            threading.Thread(
                target=run_research_worker,
                args=(job_id, topic, depth, sources, days, register, corpus_dir, x_handle),
                daemon=True,
            ).start()
            self._send_json({"job_id": job_id}, status=202)
            return

        self.send_error(HTTPStatus.NOT_FOUND)


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    env_port = os.environ.get("PORT", "").strip()
    if env_port:
        host = os.environ.get("HOST", "0.0.0.0")
        port = int(env_port)
        server = ReusableThreadingHTTPServer((host, port), AppHandler)
    else:
        host = os.environ.get("HOST", "127.0.0.1")
        port = int(os.environ.get("LAST30DAYS_APP_PORT", "8765"))
        server = None
        for candidate_port in range(port, port + 10):
            try:
                server = ReusableThreadingHTTPServer((host, candidate_port), AppHandler)
                port = candidate_port
                break
            except OSError:
                continue
        if server is None:
            raise RuntimeError("Không thể mở cổng localhost (8765-8774).")

    url = f"http://{host}:{port}"
    print(f"last30days Web App đang chạy tại: {url}")
    if os.environ.get("APP_PASSWORD", "").strip():
        print("Bảo vệ mật khẩu Basic Auth: ĐANG BẬT (APP_PASSWORD)")
    if not IS_CLOUD and not os.environ.get("NO_BROWSER"):
        print("Nhấn Ctrl+C để dừng ứng dụng.")
        threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server.")
        server.server_close()


if __name__ == "__main__":
    main()
