"""Claude vision: селфи -> только форма глаз (id из config.json) и уверенность.

ИИ не выбирает эффект и не называет цену: рекомендацию и цену считает engine.recommend по config.json.

  * ANTHROPIC_API_KEY задан -> официальный SDK `anthropic` (модель из config.json, по умолчанию claude-sonnet-5);
  * ключа нет или ошибка API -> None, бот спрашивает форму глаз кнопками.

Селфи живёт только в памяти на время одного запроса: не пишется на диск и в БД, мастерам не пересылается.
"""
from __future__ import annotations

import base64
import json
import logging
import re
from dataclasses import dataclass

from .config import Config

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты помогаешь лэшмейкеру салона красоты. По селфи клиентки определи ТОЛЬКО форму глаз.
Ты НЕ советуешь эффект, НЕ называешь цену и НЕ отвечаешь клиентке.
Не оценивай внешность, возраст и другие черты лица - только форму и посадку глаз.

Определи:
- eye_shape: один id из списка ниже (самая заметная особенность: нависшее веко и опущенные уголки важнее общей формы);
- confidence: от 0 до 1, насколько уверенно;
- is_face: false, если на фото нет лица анфас с открытыми глазами (очки, профиль, размыто, скриншот и т.п.).

Если сомневаешься - снижай confidence, не выдумывай.
Верни ровно JSON без пояснений:
{"is_face": true, "eye_shape": "<id>", "confidence": 0.0}"""


@dataclass
class VisionResult:
    ok: bool  # True - форма глаз определена уверенно
    eye_shape: str | None
    confidence: float
    reason: str = ""


def catalog(cfg: Config) -> str:
    return "\n".join(f"{o['id']} ({o['name']}: {o['hint']})" for o in cfg.lashes["eye_shapes"])


def make_client(cfg: Config):
    """AsyncAnthropic-клиент или None, если ключа нет."""
    if not cfg.anthropic_key:
        return None
    from anthropic import AsyncAnthropic

    return AsyncAnthropic(api_key=cfg.anthropic_key)


def parse(cfg: Config, raw: str) -> VisionResult:
    m = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(m.group(0) if m else raw)
    conf = float(data.get("confidence", 0) or 0)
    if not data.get("is_face", True):
        return VisionResult(False, None, conf, "not_face")
    shape = data.get("eye_shape")
    if not cfg.option("eye_shapes", shape):
        return VisionResult(False, None, conf, "bad_shape")
    if conf < cfg.lashes["confidence_min"]:
        return VisionResult(False, shape, conf, "low_confidence")
    return VisionResult(True, shape, conf)


async def analyze_selfie(cfg: Config, image: bytes, client, media_type: str = "image/jpeg") -> VisionResult | None:
    """VisionResult или None (нет ключа / ошибка API -> анкета кнопками). Исключения не выпускает."""
    if client is None:
        return None
    try:
        resp = await client.messages.create(
            model=cfg.ai_model,
            max_tokens=cfg.ai_max_tokens,
            system=SYSTEM_PROMPT + "\n\nФормы глаз (id):\n" + catalog(cfg),
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                             "data": base64.standard_b64encode(image).decode("ascii")}},
                {"type": "text", "text": "Селфи клиентки. Верни JSON."},
            ]}],
        )
        if resp.stop_reason == "refusal":
            return VisionResult(False, None, 0.0, "refusal")
        out = "".join(getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text")
        return parse(cfg, out)
    except Exception:  # noqa: BLE001 - любая ошибка API -> анкета, клиентка не остаётся без ответа
        log.exception("vision failed, falling back to questionnaire")
        return None
