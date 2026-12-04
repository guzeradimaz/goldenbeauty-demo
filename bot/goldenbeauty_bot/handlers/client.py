"""Клиентка: селфи -> форма глаз -> «естественно / заметно / ярко» -> 2 эффекта, объём, цена и время;
подбор без фото, брови, цены/адрес/коррекция, вопрос мастеру. Запись - только кнопкой в DIKIDI."""
from __future__ import annotations

import io

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import engine, ops, texts, vision
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Client

router = Router(name="client")


def _seen(repo: Repo, u) -> None:
    repo.touch_user(u.id, ops.user_name(u), u.username)


async def _menu(bot: Bot, cfg: Config, repo: Repo, uid: int, first: bool = False) -> None:
    await ops.send(bot, repo, uid, texts.greeting(cfg) if first else texts.menu(), kb.main_menu(cfg))


@router.message(CommandStart())
async def start(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", "/start")
    await _menu(bot, cfg, repo, m.from_user.id, first=True)


@router.message(Command("menu"))
async def menu_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    await _menu(bot, cfg, repo, m.from_user.id)


@router.message(Command("price"))
async def price_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    await ops.send(bot, repo, m.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


@router.callback_query(F.data == "m")
async def menu_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    await c.answer()
    await _menu(bot, cfg, repo, c.from_user.id)


@router.callback_query(F.data == "pr")
async def price_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


@router.callback_query(F.data == "ph")
async def selfie_hint_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.selfie_hint(), kb.answer_kb(cfg))


async def send_faq(bot: Bot, cfg: Config, repo: Repo, uid: int, fid: str) -> None:
    markup = kb.address_kb(cfg) if fid == "address" else kb.answer_kb(cfg)
    await ops.send(bot, repo, uid, texts.faq_answer(cfg, fid), markup)


@router.callback_query(F.data.startswith("f:"))
async def faq_item(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    if c.data[2:] in cfg.faq_items:
        await send_faq(bot, cfg, repo, c.from_user.id, c.data[2:])


# --- подбор ресниц ---
async def send_recommendation(bot: Bot, cfg: Config, repo: Repo, uid: int, eye: str, result: str,
                              source: str) -> engine.Recommendation | None:
    r = engine.recommend(cfg, eye, result)
    if r is None:
        return None
    repo.save_pick(uid, source, r)
    await ops.send(bot, repo, uid, texts.recommendation(cfg, r), kb.recommendation_kb(cfg, eye))
    return r


async def ask_eye(bot: Bot, cfg: Config, repo: Repo, uid: int, head: str | None = None) -> None:
    if head:
        await ops.send(bot, repo, uid, head)
    await ops.send(bot, repo, uid, texts.eye_q(), kb.eye_kb(cfg))


@router.callback_query(F.data.regexp(r"^[ls](:|$)"))
async def lash_quiz(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    """l -> форма глаз; l:<eye> -> результат; l:<eye>:<result> -> рекомендация. s:... - то же после селфи."""
    await c.answer()
    prefix, *parts = c.data.split(":")
    uid = c.from_user.id
    if len(parts) == 2 and await send_recommendation(bot, cfg, repo, uid, parts[0], parts[1],
                                                     "selfie" if prefix == "s" else "quiz"):
        return
    if len(parts) == 1 and cfg.option("eye_shapes", parts[0]):
        await ops.send(bot, repo, uid, texts.result_q(cfg, parts[0], False), kb.result_kb(cfg, parts[0]))
        return
    await ask_eye(bot, cfg, repo, uid)


async def photo_bytes(bot: Bot, file_id: str) -> bytes:
    """Селфи скачивается в память и живёт только до ответа Claude: на диск и в БД не пишется."""
    buf = io.BytesIO()
    await bot.download(file_id, destination=buf)
    return buf.getvalue()


@router.message(F.photo)
async def on_selfie(m: Message, bot: Bot, cfg: Config, repo: Repo, ai_client=None):
    _seen(repo, m.from_user)
    uid = m.from_user.id
    repo.log(uid, "client", "[селфи]" + (f" {m.caption}" if m.caption else ""))  # само фото не храним
    res = None
    if ai_client is not None:
        image = await photo_bytes(bot, m.photo[-1].file_id)
        res = await vision.analyze_selfie(cfg, image, ai_client)
        del image
    if res is None:  # нет ключа или ошибка API -> анкета
        await ask_eye(bot, cfg, repo, uid, texts.no_ai_fallback())
        return
    if not res.ok:
        await ask_eye(bot, cfg, repo, uid, texts.unsure())
        return
    await ops.send(bot, repo, uid, texts.result_q(cfg, res.eye_shape, True), kb.result_kb(cfg, res.eye_shape, "s"))


# --- брови ---
@router.callback_query(F.data.regexp(r"^b(:|$)"))
async def brows(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    b = engine.brow(cfg, c.data[2:]) if c.data.startswith("b:") else None
    if b is None:
        await ops.send(bot, repo, c.from_user.id, texts.brows_q(), kb.brows_kb(cfg))
    else:
        await ops.send(bot, repo, c.from_user.id, texts.brow_answer(b), kb.answer_kb(cfg, master=True))


# --- вопрос мастеру ---
@router.callback_query(F.data == "ho")
async def ask_master(c: CallbackQuery, bot: Bot, repo: Repo, state: FSMContext):
    await c.answer()
    await state.set_state(Client.ask_master)
    await ops.send(bot, repo, c.from_user.id, "Напишите вопрос одним сообщением - передам мастеру.")


@router.callback_query(F.data == "hq")
async def handoff_last(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    last = next((t for r, t in reversed(repo.history(c.from_user.id, 20)) if r == "client" and not t.startswith("/")),
                "(вопрос в истории диалога)")
    await ops.handoff(bot, cfg, repo, c.from_user, last)


@router.message(StateFilter(Client.ask_master), F.text)
async def ask_master_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await ops.handoff(bot, cfg, repo, m.from_user, m.text)


# --- свободный текст ---
async def respond(bot: Bot, cfg: Config, repo: Repo, user, text: str) -> engine.Result:
    res = engine.analyze(cfg, text)
    uid = user.id
    if res.kind == "handoff":
        await ops.handoff(bot, cfg, repo, user, text)
    elif res.kind == "pick":
        await ops.send(bot, repo, uid, texts.selfie_hint(), kb.pick_kb(cfg))
    elif res.kind == "brows":
        await ops.send(bot, repo, uid, texts.brows_q(), kb.brows_kb(cfg))
    elif res.kind == "price":
        await ops.send(bot, repo, uid, texts.price_list(cfg), kb.answer_kb(cfg))
    elif res.kind == "greeting":
        await _menu(bot, cfg, repo, uid, first=True)
    elif res.kind == "answer":
        if res.faq == ["address"]:
            await send_faq(bot, cfg, repo, uid, "address")
        else:
            await ops.send(bot, repo, uid, texts.answer(cfg, res), kb.answer_kb(cfg, master=True))
    else:
        await ops.send(bot, repo, uid, texts.unknown(), kb.unknown_kb(cfg))
    return res


@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await respond(bot, cfg, repo, m.from_user, m.text)
