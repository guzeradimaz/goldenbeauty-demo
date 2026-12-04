"""Claude vision определяет только форму глаз. Реальный API не вызывается: клиент - подделка."""
import base64

from goldenbeauty_bot import engine, vision

from .conftest import PHOTO
from .fakes import ALMOND, fake


async def test_no_key_no_client(cfg):
    assert vision.make_client(cfg) is None
    assert await vision.analyze_selfie(cfg, PHOTO, None) is None


async def test_request_shape_and_result(cfg):
    c = fake(text=ALMOND)
    r = await vision.analyze_selfie(cfg, PHOTO, c)
    assert r.ok and r.eye_shape == "almond"
    call = c.messages.calls[0]
    assert call["model"] == "claude-sonnet-5"
    img = call["messages"][0]["content"][0]
    assert img["type"] == "image" and base64.b64decode(img["source"]["data"]) == PHOTO
    assert "ТОЛЬКО форму глаз" in call["system"] and "hooded" in call["system"]


async def test_model_cannot_pick_effect_or_price(cfg):
    # даже если модель «посоветует» эффект и цену, берём только eye_shape; остальное считает engine
    c = fake(text='Вам кукольный за 20 BYN! {"is_face": true, "eye_shape": "almond", "effect": "doll", "price": 20, "confidence": 0.9}')
    r = await vision.analyze_selfie(cfg, PHOTO, c)
    rec = engine.recommend(cfg, r.eye_shape, "noticeable")
    assert rec.effects[0]["id"] == "fox" and rec.price == 65


async def test_low_confidence_not_face_and_errors(cfg):
    low = await vision.analyze_selfie(cfg, PHOTO, fake(text=ALMOND.replace("0.84", "0.3")))
    assert not low.ok and low.reason == "low_confidence"
    nf = await vision.analyze_selfie(cfg, PHOTO, fake(text='{"is_face": false, "confidence": 0.9}'))
    assert not nf.ok and nf.reason == "not_face"
    bad = await vision.analyze_selfie(cfg, PHOTO, fake(text='{"is_face": true, "eye_shape": "cat", "confidence": 0.9}'))
    assert not bad.ok and bad.reason == "bad_shape"
    assert (await vision.analyze_selfie(cfg, PHOTO, fake(text="", stop="refusal"))).reason == "refusal"
    assert await vision.analyze_selfie(cfg, PHOTO, fake(exc=RuntimeError("network"))) is None
    assert await vision.analyze_selfie(cfg, PHOTO, fake(text="не JSON")) is None


def test_make_client_with_key_builds_sdk_client(cfg):
    cfg.anthropic_key = "sk-test-not-real"
    from anthropic import AsyncAnthropic
    assert isinstance(vision.make_client(cfg), AsyncAnthropic)  # объект создаётся, запросов не делаем
