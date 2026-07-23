import os
import math
import time
from datetime import datetime, timedelta

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

FINNHUB_KEY = os.environ.get("FINNHUB_API_KEY", "")
BASE = "https://finnhub.io/api/v1"

app = FastAPI(title="HB Market Intelligence API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_cache = {}
CACHE_TTL = 60


async def fh_get(client: httpx.AsyncClient, path: str, params: dict):
    params = dict(params or {})
    params["token"] = FINNHUB_KEY
    r = await client.get(f"{BASE}/{path}", params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def ema(values, period):
    if len(values) < period:
        return None
    k = 2 / (period + 1)
    e = sum(values[:period]) / period
    for v in values[period:]:
        e = v * k + e * (1 - k)
    return round(e, 2)


def rsi(values, period=14):
    if len(values) < period + 1:
        return None
    gains, losses = [], []
    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 1)


@app.get("/api/report/{ticker}")
async def report(ticker: str):
    if not FINNHUB_KEY:
        raise HTTPException(500, "FINNHUB_API_KEY غير مضبوط على السيرفر")

    ticker = ticker.upper().strip()
    cache_key = ticker
    now = time.time()
    if cache_key in _cache and now - _cache[cache_key]["t"] < CACHE_TTL:
        return _cache[cache_key]["data"]

    async with httpx.AsyncClient() as client:
        to_d = datetime.utcnow()
        from_d = to_d - timedelta(days=10)
        earn_to = to_d + timedelta(days=90)
        quote, profile, news, rec, target, earnings, candles = await (
            _gather(client, ticker, from_d, to_d, earn_to)
        )

    if not quote or quote.get("c") in (None, 0):
        raise HTTPException(404, "لا توجد بيانات لهذا الرمز — تأكد أنه رمز سوق أمريكي صحيح")

    technicals = {"available": False}
    if candles and candles.get("s") == "ok" and len(candles.get("c", [])) > 20:
        closes = candles["c"]
        technicals = {
            "available": True,
            "ema20": ema(closes, 20),
            "ema50": ema(closes, 50),
            "ema200": ema(closes, 200) if len(closes) >= 200 else None,
            "rsi14": rsi(closes, 14),
            "support": round(min(closes[-30:]), 2),
            "resistance": round(max(closes[-30:]), 2),
        }

    result = {
        "ticker": ticker,
        "quote": quote,
        "profile": profile,
        "news": (news or [])[:6],
        "recommendation": (rec or [None])[0],
        "priceTarget": target,
        "earnings": ((earnings or {}).get("earningsCalendar") or [None])[0],
        "technicals": technicals,
        "generatedAt": datetime.utcnow().isoformat(),
    }
    _cache[cache_key] = {"t": now, "data": result}
    return result


async def _gather(client, ticker, from_d, to_d, earn_to):
    async def safe(coro):
        try:
            return await coro
        except Exception:
            return None

    to_ts = int(to_d.timestamp())
    from_ts = int((to_d - timedelta(days=400)).timestamp())

    quote = await safe(fh_get(client, "quote", {"symbol": ticker}))
    profile = await safe(fh_get(client, "stock/profile2", {"symbol": ticker}))
    news = await safe(fh_get(client, "company-news", {
        "symbol": ticker, "from": from_d.date().isoformat(), "to": to_d.date().isoformat()
    }))
    rec = await safe(fh_get(client, "stock/recommendation", {"symbol": ticker}))
    target = await safe(fh_get(client, "stock/price-target", {"symbol": ticker}))
    earnings = await safe(fh_get(client, "calendar/earnings", {
        "symbol": ticker, "from": to_d.date().isoformat(), "to": earn_to.date().isoformat()
    }))
    candles = await safe(fh_get(client, "stock/candle", {
        "symbol": ticker, "resolution": "D", "from": from_ts, "to": to_ts
    }))
    return quote, profile, news, rec, target, earnings, candles


@app.get("/api/health")
async def health():
    return {"status": "ok", "hasKey": bool(FINNHUB_KEY)}


@app.get("/api/debug/{ticker}")
async def debug(ticker: str):
    ticker = ticker.upper().strip()
    try:
        async with httpx.AsyncClient() as client:
            url = f"{BASE}/quote"
            params = {"symbol": ticker, "token": FINNHUB_KEY}
            r = await client.get(url, params=params, timeout=15)
            return {
                "requested_url": str(r.request.url).replace(FINNHUB_KEY, "***KEY***"),
                "status_code": r.status_code,
                "response_text": r.text,
            }
    except Exception as e:
        return {"error_type": type(e).__name__, "error_message": str(e)}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
