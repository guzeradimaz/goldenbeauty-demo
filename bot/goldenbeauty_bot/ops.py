"""Общие действия: отправка с записью в историю, передача мастеру, напоминания о коррекции и о пропущенной коррекции."""
from __future__ import annotations

import logging
import re

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, User

from . import keyboards as kb
from . import texts
from .config import Config
from .db import Repo

log = logging.getLogger(__name__)


def plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def user_name(u: User) -> str:
    return " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)


async def send(bot: Bot, repo: Repo, uid: int, html: str, markup: InlineKeyboardMarkup | None = None,
               role: str = "bot") -> None:
    await bot.send_message(uid, html, reply_markup=markup)
    repo.log(uid, role, plain(html))


async def handoff(bot: Bot, cfg: Config, repo: Repo, user: User, question: str) -> int:
    """Клиентке - «передаю мастеру», каждому админу - вопрос с историей и кнопками."""
    hid = repo.open_handoff(user.id, question)
    await send(bot, repo, user.id, texts.handoff_client(), kb.answer_kb(cfg))
    card = texts.handoff_admin(user_name(user), user.username, question,
                               repo.history(user.id, cfg.handoff["history_messages"]))
    if not cfg.admin_ids:
        log.warning("handoff #%s: ADMIN_IDS пуст, вопрос никому не отправлен", hid)
    for aid in cfg.admin_ids:
        try:
            await bot.send_message(aid, card, reply_markup=kb.handoff_admin_kb(user.id, hid))
        except Exception:  # noqa: BLE001 - один недоступный админ не должен ронять остальных
            log.exception("cannot notify admin %s", aid)
    return hid


async def _safe(bot: Bot, repo: Repo, uid: int, html: str, cfg: Config) -> None:
    try:
        await send(bot, repo, uid, html, kb.answer_kb(cfg))
    except Exception:  # noqa: BLE001 - клиентка заблокировала бота и т.п.
        log.exception("reminder to %s failed", uid)


async def send_reminders(bot: Bot, cfg: Config, repo: Repo) -> int:
    """По расписанию: «Пора на коррекцию» после remind_days и мягкое «Записать на снятие?»,
    если после этого прошло ещё overdue_days, а новый визит так и не отмечен.
    Если бот был выключен и подошли оба срока, уходит только второе сообщение."""
    now, n = cfg.now(), 0
    for v in repo.due_overdue(now):
        await _safe(bot, repo, v.user_id, texts.overdue(cfg.visits[v.kind]), cfg)
        repo.mark_overdue_sent(v.id)
        n += 1
    for v in repo.due_reminders(now):
        await _safe(bot, repo, v.user_id, texts.reminder(cfg, cfg.visits[v.kind], v.master), cfg)
        repo.mark_sent(v.id)
        n += 1
    return n


async def force_reminder(bot: Bot, cfg: Config, repo: Repo, uid: int, overdue: bool = False) -> int:
    """Демо: отправить пользователю напоминание (или «пропустили коррекцию») сразу, не дожидаясь срока."""
    n = 0
    for v in repo.open_visits(uid):
        if overdue:
            await _safe(bot, repo, uid, texts.overdue(cfg.visits[v.kind]), cfg)
            repo.mark_overdue_sent(v.id)
        elif v.sent_at is None:
            await _safe(bot, repo, uid, texts.reminder(cfg, cfg.visits[v.kind], v.master), cfg)
            repo.mark_sent(v.id)
        else:
            continue
        n += 1
    return n
