"""Тексты бота (HTML). Короткие: не больше 3-4 строк на сообщение. Те же формулировки - в public/shared/texts.js."""
from __future__ import annotations

from html import escape

from .config import Config
from .engine import Recommendation, Result


def dur(m: int) -> str:
    h, r = divmod(int(m), 60)
    return f"{h} ч {r} мин" if h and r else f"{h} ч" if h else f"{r} мин"


def greeting(cfg: Config) -> str:
    return (f"Здравствуйте! Это бот салона <b>{escape(cfg.business['name'])}</b> ✨\n"
            "Пришлите селфи - подскажу эффект ресниц, цену и время.\n"
            "Или выберите кнопку ниже.")


def menu() -> str:
    return "Пришлите селфи или выберите кнопку 👇"


def selfie_hint() -> str:
    return ("Пришлите селфи анфас при дневном свете 📸\n"
            "Смотрю только форму глаз, фото не сохраняю.")


def no_ai_fallback() -> str:
    return "Селфи получила 👍 Уточню 2 вещи кнопками:"


def unsure() -> str:
    return "Не получилось разглядеть глаза 🙈 Выберите форму сами:"


def eye_q() -> str:
    return "<b>Подбор ресниц</b> · 1/2\nКакая у вас форма глаз?"


def result_q(cfg: Config, eye_shape: str, from_selfie: bool) -> str:
    shape = cfg.option("eye_shapes", eye_shape)["name"].lower()
    head = f"Вижу на фото: {escape(shape)} глаза." if from_selfie else f"Форма глаз: {escape(shape)}."
    return f"{head}\n<b>Подбор ресниц</b> · 2/2\nКакой результат хотите?"


def recommendation(cfg: Config, r: Recommendation) -> str:
    vol = cfg.option("volumes", r.volume)["name"]
    main, alt = r.effects[0], r.effects[1]
    return (f"Вам подойдёт: <b>{escape(main['name'].lower())} эффект {escape(vol)}</b> - {escape(main['about'])}\n"
            f"<b>≈ {main['price']} BYN, ~{dur(main['minutes'])}</b>\n"
            f"Ещё вариант: {escape(alt['name'].lower())}, ≈ {alt['price']} BYN\n"
            "<i>Цена примерная, точно скажет мастер.</i>")


def brows_q() -> str:
    return "<b>Брови</b>\nЧто хотите сделать?"


def brow_answer(b: dict) -> str:
    return (f"<b>{escape(b['name'])}</b> - {escape(b['about'])}\n"
            f"<b>≈ {b['price']} BYN, ~{dur(b['minutes'])}</b>\n"
            "<i>Цена примерная, точно скажет мастер.</i>")


def handoff_client() -> str:
    return "Передаю мастеру - ответ придёт сюда."


def price_list(cfg: Config) -> str:
    out = ["<b>Прайс</b> <i>(примерно, демо)</i>"]
    for c in cfg.raw["categories"]:
        out.append(f"\n<b>{escape(c['name'])}</b>")
        for s in cfg.raw["services"]:
            if s["category"] == c["id"]:
                out.append(f"• {escape(s['name'])} - {s['price']} BYN, ~{dur(s['minutes'])}")
    out.append(f"\n<i>{escape(cfg.raw['price_note'])}</i>")
    return "\n".join(out)


def faq_answer(cfg: Config, fid: str) -> str:
    return escape(cfg.faq_items[fid]["answer"])


def answer(cfg: Config, r: Result) -> str:
    return "\n".join(faq_answer(cfg, f) for f in r.faq)


def unknown() -> str:
    return "Не поняла вопрос 🙈 Пришлите селфи или выберите кнопку."


def master_name(cfg: Config, mid: str) -> str:
    m = cfg.masters.get(mid)
    return m["name"] if m else mid


def reminder(cfg: Config, visit: dict, master: str) -> str:
    return (f"Пора на коррекцию к вашему мастеру ✨\n"
            f"{escape(visit['name'])} - прошло {visit['remind_days'] // 7} нед., {escape(master_name(cfg, master))} ждёт вас.\n"
            "Выберите время:")


def overdue(visit: dict) -> str:
    return (f"Коррекция уже прошла 🙂 Ничего страшного.\n{escape(visit['overdue_text'])}")


def admin_reply_to_client(text: str) -> str:
    return f"💬 <b>Мастер:</b>\n{escape(text)}"


def handoff_admin(name: str, username: str | None, question: str, history: list[tuple[str, str]]) -> str:
    who = escape(name) + (f" (@{escape(username)})" if username else "")
    role = {"client": "👤", "bot": "🤖", "admin": "✨"}
    hist = "\n".join(f"{role.get(r, '•')} {escape(t[:160])}" for r, t in history[-6:])
    return (f"🔔 <b>Вопрос мастеру</b> от {who}\n«{escape(question[:300])}»"
            + (f"\n\n<b>История:</b>\n{hist}" if hist else ""))
