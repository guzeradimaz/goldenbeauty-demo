"""Точка входа: Telegram-бот (long polling) + HTTP API + напоминания о коррекции в одном процессе.

  python -m goldenbeauty_bot.main           # запуск
  python -m goldenbeauty_bot.main --check   # сухой прогон без токена: конфиг, FAQ, БД, диспетчер, API, демо-расчёт
"""
from __future__ import annotations

import asyncio
import logging
import sys
import tempfile

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from . import engine
from .api import create_app
from .config import Config, load_config
from .db import Repo
from .handlers import admin, client, demo
from .vision import make_client

log = logging.getLogger("goldenbeauty")



def build_dispatcher(cfg: Config, repo: Repo, ai_client=None) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp["cfg"] = cfg
    dp["repo"] = repo
    dp["ai_client"] = ai_client
    routers = (demo.router, admin.router, client.router)
    for r in routers:  # роутеры модульные: при повторной сборке (--check, тесты) отцепляем от прошлого диспетчера
        r._parent_router = None
    dp.include_routers(*routers)
    return dp


async def set_commands(bot: Bot, cfg: Config) -> None:
    cmds = [BotCommand(command="start", description="Главное меню"),
            BotCommand(command="price", description="Цены")]
    if cfg.demo_mode:
        cmds += [BotCommand(command="demo_admin", description="Демо: режим мастера"),
                 BotCommand(command="demo_remind", description="Демо: напоминание о коррекции сейчас"),
                 BotCommand(command="demo_overdue", description="Демо: «пропустили коррекцию» сейчас"),
                 BotCommand(command="demo_reset", description="Демо: сбросить мои данные")]
    await bot.set_my_commands(cmds)


def check() -> int:
    cfg = load_config()
    with tempfile.TemporaryDirectory() as tmp:
        repo = Repo(cfg, f"{tmp}/check.db")
        build_dispatcher(cfg, repo)
        create_app(cfg)
        L = cfg.lashes
        for shape in L["eye_shapes"]:  # каждая форма глаз x каждый результат даёт 2 эффекта из списка
            for res in L["results"]:
                rec = engine.recommend(cfg, shape["id"], res["id"])
                assert rec and len(rec.effects) == 2 and rec.price > 0, (shape, res)
        rec = engine.recommend(cfg, "almond", "noticeable")
        r = engine.analyze(cfg, "где вы находитесь")
        assert r.kind == "answer" and r.faq == ["address"], r
        assert {v["id"] for v in cfg.raw["visits"]} == set(cfg.visits) and cfg.masters
        print(f"OK: almond+noticeable={rec.effects[0]['id']} {rec.volume} {rec.price} BYN ~{rec.minutes} min "
              f"faq={len(cfg.faq['items'])} "
              f"booking={cfg.booking_url} demo_mode={cfg.demo_mode} admins={len(cfg.admin_ids)} "
              f"token={'set' if cfg.token else 'missing'} http={cfg.http_host}:{cfg.http_port} "
              f"ai={'claude:' + cfg.ai_model if cfg.anthropic_key else 'off (questionnaire)'}")
    return 0


async def run() -> None:
    from aiohttp import web

    from .scheduler import reminders_loop

    cfg = load_config()
    if not cfg.token:
        sys.exit("BOT_TOKEN не задан. Скопируйте .env.example в .env и вставьте токен от @BotFather.")
    repo = Repo(cfg)
    ai_client = make_client(cfg)
    bot = Bot(cfg.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher(cfg, repo, ai_client)
    await set_commands(bot, cfg)
    runner = web.AppRunner(create_app(cfg, ai_client))
    await runner.setup()
    await web.TCPSite(runner, cfg.http_host, cfg.http_port).start()
    loop = asyncio.create_task(reminders_loop(bot, cfg, repo))
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        loop.cancel()
        await runner.cleanup()
        await bot.session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if "--check" in sys.argv:
        sys.exit(check())
    asyncio.run(run())


if __name__ == "__main__":
    main()
