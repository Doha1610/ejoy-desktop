import requests

# Cache trong RAM: { "văn bản gốc": "bản dịch" }
_translation_cache = {}


def translate(text: str, target_lang: str = "vi", source_lang: str = "auto") -> str:
    """
    Dịch văn bản bằng endpoint Google Translate miễn phí (không cần API key).
    Có cache trong RAM để tránh gọi API lặp lại.
    """
    text = text.strip()
    if not text:
        return ""

    # 1. Kiểm tra cache RAM
    cache_key = f"{source_lang}:{target_lang}:{text}"
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]

    # 2. Gọi API
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": source_lang,   # auto phát hiện ngôn ngữ nguồn
        "tl": target_lang,   # ngôn ngữ đích (vi = tiếng Việt)
        "dt": "t",
        "q": text,
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=5,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        data = response.json()

        # Cấu trúc trả về: [[["bản dịch", "văn bản gốc", ...], ...], ...]
        translated_parts = []
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
            for segment in data[0]:
                if isinstance(segment, list) and len(segment) > 0:
                    translated_parts.append(segment[0])

        result = "".join(translated_parts).strip()

        # 3. Lưu vào cache RAM
        if result:
            _translation_cache[cache_key] = result

        return result

    except Exception as e:
        print(f"[translator] Lỗi dịch: {e}")
        return "[Lỗi dịch]"