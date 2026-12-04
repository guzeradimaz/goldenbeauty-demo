"""Правила без ИИ: подбор эффекта ресниц, цена бровей и разбор текстовых вопросов.

Рекомендацию и цену считает только этот код по config.json: ИИ (vision.py) лишь определяет форму глаз.
Те же правила портированы в public/shared/engine.js (эмуляторы и квиз на сайте); tests/test_js_engine.py сверяет результаты.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from .config import Config

MAX_FAQ = 2


@dataclass
class Result:
    kind: str  # answer | pick | brows | price | greeting | handoff | unknown
    faq: list[str] = field(default_factory=list)
    reason: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Recommendation:
    eye_shape: str
    result: str
    volume: str
    effects: list[dict]  # [{id, name, about, price, minutes}], первый - основной
    price: int
    minutes: int

    def as_dict(self) -> dict:
        return asdict(self)


def norm(text: str) -> str:
    t = (text or "").lower().replace("ё", "е")
    t = re.sub(r"[^\w\s]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def _has(t: str, keys: list[str]) -> bool:
    return any(k in t for k in keys)


def analyze(cfg: Config, text: str) -> Result:
    t, f = norm(text), cfg.faq
    if _has(t, cfg.handoff["human_keys"]):
        return Result("handoff", reason="human")
    if _has(t, f["pick_keys"]):
        return Result("pick")
    faq = [it["id"] for it in f["items"] if _has(t, it["keys"])][:MAX_FAQ]
    if faq:
        return Result("answer", faq=faq)
    if _has(t, f["brow_keys"]):
        return Result("brows")
    if _has(t, f["price_keys"]):
        return Result("price")
    if _has(t, f["greeting_keys"]):
        return Result("greeting")
    return Result("unknown")


def recommend(cfg: Config, eye_shape: str, result: str) -> Recommendation | None:
    """Форма глаз + желаемый результат -> 2 эффекта, объём, цена и время. None - если id не из config.json."""
    L = cfg.lashes
    res = cfg.option("results", result)
    if not cfg.option("eye_shapes", eye_shape) or not res:
        return None
    vol = cfg.option("volumes", res["volume"])
    effects = []
    for eid in L["match"][eye_shape][result]:
        e = cfg.option("effects", eid)
        effects.append({"id": e["id"], "name": e["name"], "about": e["about"],
                        "price": int(vol["price"] + e["extra"]), "minutes": int(vol["minutes"] + e["minutes"])})
    return Recommendation(eye_shape, result, vol["id"], effects, effects[0]["price"], effects[0]["minutes"])


def brow(cfg: Config, option_id: str) -> dict | None:
    return cfg.brows.get(option_id)
