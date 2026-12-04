"""Мини-HTTP API (aiohttp, порт 8832): здоровье, подбор ресниц, цена бровей, разбор селфи и текста.

Задел под Instagram: обработчик вебхука Instagram Messaging API (Meta) отправляет текст в POST /api/answer,
селфи - в POST /api/selfie, и пересылает ответ через Graph API. См. README.
"""
from __future__ import annotations

from aiohttp import web

from . import engine, ops, texts, vision
from .config import Config

MAX_PHOTO = 8 * 1024 * 1024


def create_app(cfg: Config, ai_client=None) -> web.Application:
    app = web.Application(client_max_size=MAX_PHOTO + 1024)

    async def body_json(req: web.Request) -> dict | None:
        try:
            data = await req.json()
        except Exception:  # noqa: BLE001
            return None
        return data if isinstance(data, dict) else None

    async def health(_req):
        return web.json_response({"ok": True, "ai": bool(ai_client), "booking_url": cfg.booking_url})

    async def recommend(req: web.Request):
        data = await body_json(req)
        r = engine.recommend(cfg, str((data or {}).get("eye_shape")), str((data or {}).get("result")))
        if r is None:
            return web.json_response({"error": "unknown eye_shape/result"}, status=400)
        return web.json_response({**r.as_dict(), "text": ops.plain(texts.recommendation(cfg, r)),
                                  "booking_url": cfg.booking_url})

    async def brows(req: web.Request):
        data = await body_json(req)
        b = engine.brow(cfg, str((data or {}).get("option")))
        if b is None:
            return web.json_response({"error": "unknown option"}, status=400)
        return web.json_response({**b, "text": ops.plain(texts.brow_answer(b)), "booking_url": cfg.booking_url})

    async def selfie(req: web.Request):
        body = await req.read()  # в памяти до ответа, никуда не сохраняется
        if not body:
            return web.json_response({"error": "image body expected"}, status=400)
        mt = req.content_type if req.content_type.startswith("image/") else "image/jpeg"
        res = await vision.analyze_selfie(cfg, body, ai_client, mt)
        if res is None or not res.ok:
            return web.json_response({"kind": "ask_eye_shape", "reason": res.reason if res else "no_ai",
                                      "text": ops.plain(texts.eye_q())})
        return web.json_response({"kind": "eye_shape", "eye_shape": res.eye_shape, "confidence": res.confidence,
                                  "text": ops.plain(texts.result_q(cfg, res.eye_shape, True))})

    async def answer(req: web.Request):
        data = await body_json(req)
        if data is None:
            return web.json_response({"error": "json body expected"}, status=400)
        r = engine.analyze(cfg, str(data.get("text", ""))[:1000])
        reply = {"answer": lambda: texts.answer(cfg, r), "price": lambda: texts.price_list(cfg),
                 "pick": texts.selfie_hint, "brows": texts.brows_q, "greeting": lambda: texts.greeting(cfg),
                 "handoff": texts.handoff_client, "unknown": texts.unknown}[r.kind]()
        return web.json_response({**r.as_dict(), "text": ops.plain(reply), "booking_url": cfg.booking_url})

    app.router.add_get("/api/health", health)
    app.router.add_post("/api/recommend", recommend)
    app.router.add_post("/api/brows", brows)
    app.router.add_post("/api/selfie", selfie)
    app.router.add_post("/api/answer", answer)
    return app
