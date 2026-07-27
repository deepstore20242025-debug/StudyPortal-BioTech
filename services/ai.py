import json
import urllib.request

from flask import current_app


def local_answer(message: str) -> str:
    return (
        "**StudyPortal AI đang chạy ở chế độ nội bộ.**\n\n"
        f"Bạn vừa hỏi: _{message}_\n\n"
        "Hãy cấu hình `OPENAI_API_KEY` hoặc `GEMINI_API_KEY` trong biến môi trường "
        "để nhận câu trả lời từ mô hình AI."
    )


def ask_openai(message: str) -> str:
    key = current_app.config.get("OPENAI_API_KEY")
    if not key:
        return local_answer(message)
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        response = client.responses.create(
            model=current_app.config.get("OPENAI_MODEL", "gpt-4.1-mini"),
            input=[{
                "role": "system",
                "content": "Bạn là trợ lý học tập chuyên ngành Công nghệ Sinh học, trả lời chính xác, rõ ràng bằng tiếng Việt."
            }, {"role": "user", "content": message}],
        )
        return response.output_text
    except Exception as exc:
        current_app.logger.exception("OpenAI error: %s", exc)
        return "Không thể kết nối OpenAI. Vui lòng kiểm tra API Key và nhật ký hệ thống."


def ask_gemini(message: str) -> str:
    key = current_app.config.get("GEMINI_API_KEY")
    if not key:
        return local_answer(message)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
    payload = json.dumps({"contents": [{"parts": [{"text": message}]}]}).encode()
    request = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode())
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as exc:
        current_app.logger.exception("Gemini error: %s", exc)
        return "Không thể kết nối Gemini. Vui lòng kiểm tra API Key và nhật ký hệ thống."


def ask_ai(message: str) -> tuple[str, str]:
    provider = current_app.config.get("AI_PROVIDER", "openai").lower()
    if provider == "gemini":
        return ask_gemini(message), "gemini"
    return ask_openai(message), "openai"
