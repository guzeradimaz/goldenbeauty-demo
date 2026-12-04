from aiohttp.test_utils import TestClient, TestServer

from goldenbeauty_bot.api import create_app

from .conftest import PHOTO
from .fakes import ALMOND, fake


async def _client(cfg, ai=None):
    c = TestClient(TestServer(create_app(cfg, ai)))
    await c.start_server()
    return c


async def test_recommend_brows_answer(cfg):
    c = await _client(cfg)
    try:
        d = await (await c.post("/api/recommend", json={"eye_shape": "almond", "result": "noticeable"})).json()
        assert d["effects"][0]["id"] == "fox" and d["price"] == 65 and d["booking_url"] == "https://dikidi.net/973482"
        assert (await c.post("/api/recommend", json={"eye_shape": "x"})).status == 400
        d = await (await c.post("/api/brows", json={"option": "tint"})).json()
        assert d["price"] == 35
        d = await (await c.post("/api/answer", json={"text": "где вы"})).json()
        assert "Скрипникова 21" in d["text"]
        d = await (await c.post("/api/answer", json={"text": "какой эффект мне подойдет?"})).json()
        assert d["kind"] == "pick" and "селфи" in d["text"]
        assert (await (await c.get("/api/health")).json())["ok"]
    finally:
        await c.close()


async def test_selfie_endpoint(cfg):
    c = await _client(cfg)
    try:
        d = await (await c.post("/api/selfie", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json()
        assert d["kind"] == "ask_eye_shape"
    finally:
        await c.close()
    c = await _client(cfg, fake(text=ALMOND))
    try:
        d = await (await c.post("/api/selfie", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json()
        assert d["kind"] == "eye_shape" and d["eye_shape"] == "almond"
    finally:
        await c.close()
