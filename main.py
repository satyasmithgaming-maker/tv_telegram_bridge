from fastapi import FastAPI, Request
import httpx
import os

app = FastAPI()

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"


@app.post("/tv-webhook")
async def tv_webhook(request: Request):
    # Try JSON, fall back to raw text
    try:
        data = await request.json()
        if isinstance(data, dict):
            msg = data.get("message") or data.get("text") or str(data)
        else:
            msg = str(data)
    except Exception:
        # TradingView often sends raw text, not JSON
        raw = await request.body()
        msg = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)

    async with httpx.AsyncClient(timeout=10) as client:
        await client.post(
            TELEGRAM_API_URL,
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": msg,
                "parse_mode": "Markdown",
            },
        )

    return {"status": "ok"}
