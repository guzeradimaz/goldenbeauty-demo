"""Сценарии через dispatcher с фейковой сессией: ни одного запроса в Telegram и Claude."""
import datetime as dt

from goldenbeauty_bot import scheduler
from goldenbeauty_bot.keyboards import BOOK

from .conftest import ADMIN, CLIENT, DIKIDI, NOW, OTHER, build_env, cb, msg, photo_msg
from .fakes import ALMOND, fake


def has_book(s, uid):
    return any(b.text == BOOK and b.url == DIKIDI for b in s.buttons(uid, last_only=True))


async def test_start_menu(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    assert "Golden Beauty" in s.last(CLIENT).text and "селфи" in s.last(CLIENT).text
    assert has_book(s, CLIENT)


async def test_selfie_with_ai_then_result_gives_fox_2d(cfg, repo):
    c = fake(text=ALMOND)
    dp, bot, s = build_env(cfg, repo, c)
    await dp.feed_update(bot, photo_msg(CLIENT, "какой эффект мне подойдёт?"))
    assert "Вижу на фото: миндалевидные глаза" in s.last(CLIENT).text
    assert [b.callback_data for b in s.buttons(CLIENT, last_only=True)][:3] == ["s:almond:natural", "s:almond:noticeable", "s:almond:bright"]
    await dp.feed_update(bot, cb(CLIENT, "s:almond:noticeable"))
    t = s.last(CLIENT).text
    assert "лисий эффект 2D" in t and "≈ 65 BYN, ~2 ч" in t
    assert has_book(s, CLIENT)
    assert len(c.messages.calls) == 1
    assert repo.stats_today()["selfie"] == 1
    assert s.photos(ADMIN) == []  # селфи никому не пересылаем


async def test_selfie_never_stored(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text=ALMOND))
    await dp.feed_update(bot, photo_msg(CLIENT))
    dump = "\n".join(repo.db.iterdump())
    assert "big-photo" not in dump and "fake-jpeg" not in dump
    assert ("client", "[селфи]") in repo.history(CLIENT, 10)


async def test_selfie_without_key_falls_back_to_questionnaire(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, photo_msg(CLIENT))
    assert "2 вещи" in s.texts(CLIENT)[-2] and "1/2" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "l:hooded"))
    assert "2/2" in s.last(CLIENT).text and "нависшее веко" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "l:hooded:natural"))
    t = s.last(CLIENT).text
    assert "кукольный эффект Классика" in t and "≈ 55 BYN" in t
    assert has_book(s, CLIENT)
    assert repo.stats_today()["quiz"] == 1


async def test_low_confidence_asks_eye_shape(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text=ALMOND.replace("0.84", "0.3")))
    await dp.feed_update(bot, photo_msg(CLIENT))
    assert "Не получилось разглядеть" in s.texts(CLIENT)[-2] and "1/2" in s.last(CLIENT).text


async def test_quiz_garbage_restarts(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "l:triangle:natural"))
    assert "1/2" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "l"))
    assert "1/2" in s.last(CLIENT).text


async def test_brows(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "b"))
    assert [b.callback_data for b in s.buttons(CLIENT, last_only=True)][:3] == ["b:correction", "b:tint", "b:lamination"]
    await dp.feed_update(bot, cb(CLIENT, "b:lamination"))
    assert "≈ 60 BYN, ~1 ч 15 мин" in s.last(CLIENT).text and has_book(s, CLIENT)


async def test_auto_answers_have_dikidi(env):
    dp, bot, s = env
    for u, needle in [(msg(CLIENT, "где вы находитесь?"), "Скрипникова 21"), (msg(CLIENT, "через сколько коррекция"), "3 недели"),
                      (msg(CLIENT, "сколько стоит наращивание"), "Прайс"), (msg(CLIENT, "какой эффект мне подойдет?"), "селфи"),
                      (msg(CLIENT, "хочу ламинирование бровей"), "Брови"),
                      (cb(CLIENT, "pr"), "примерно"), (cb(CLIENT, "f:correction"), "напомнит"), (cb(CLIENT, "ph"), "селфи")]:
        await dp.feed_update(bot, u)
        assert needle in s.last(CLIENT).text, u
        if needle != "Брови":
            assert has_book(s, CLIENT), u


async def test_unknown_and_handoff_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "абырвалг"))
    assert "Не поняла" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "hq"))
    assert "абырвалг" in s.last(ADMIN).text


async def test_master_replies_from_bot(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "ho"))
    await dp.feed_update(bot, msg(CLIENT, "Можно нарастить, если линзы ношу?"))
    assert "линзы" in s.last(ADMIN).text
    await dp.feed_update(bot, cb(ADMIN, f"ar:{CLIENT}"))
    await dp.feed_update(bot, msg(ADMIN, "Да, можно, линзы снимаем на время процедуры."))
    assert "Мастер" in s.last(CLIENT).text and has_book(s, CLIENT)
    assert repo.handoff(1)["status"] == "answered"


async def test_non_admin_cannot_mark_visit(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OTHER, f"dm:{CLIENT}:lash:m1"))
    assert repo.open_visits(CLIENT) == []


async def test_visit_reminder_after_3_weeks_then_overdue_after_5(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    await dp.feed_update(bot, cb(ADMIN, f"ad:{CLIENT}"))
    assert any(b.callback_data == f"dv:{CLIENT}:lash" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"dv:{CLIENT}:lash"))
    assert any(b.callback_data == f"dm:{CLIENT}:lash:m2" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"dm:{CLIENT}:lash:m2"))
    t = s.last(ADMIN).text
    assert "Мастер 2" in t and "26.12" in t and "3 нед" in t and "09.01" in t
    n = len(s.sent(CLIENT))
    cfg.now = lambda: NOW + dt.timedelta(days=20)
    assert await scheduler.tick(bot, cfg, repo) == 0
    cfg.now = lambda: NOW + dt.timedelta(weeks=3)
    assert await scheduler.tick(bot, cfg, repo) == 1
    t = s.last(CLIENT).text
    assert "Пора на коррекцию к вашему мастеру" in t and "Мастер 2" in t and has_book(s, CLIENT)
    assert await scheduler.tick(bot, cfg, repo) == 0  # повторно не шлём
    cfg.now = lambda: NOW + dt.timedelta(weeks=5)
    assert await scheduler.tick(bot, cfg, repo) == 1
    assert "Записать вас на снятие или новую процедуру?" in s.last(CLIENT).text and has_book(s, CLIENT)
    assert len(s.sent(CLIENT)) == n + 2
    cfg.now = lambda: NOW + dt.timedelta(weeks=10)
    assert await scheduler.tick(bot, cfg, repo) == 0


async def test_new_visit_cancels_overdue_nudge(cfg, repo, env):
    dp, bot, s = env
    repo.mark_visit(CLIENT, "lash", "m1")
    cfg.now = lambda: NOW + dt.timedelta(weeks=3)
    assert await scheduler.tick(bot, cfg, repo) == 1
    repo.mark_visit(CLIENT, "lash", "m1")  # пришла на коррекцию
    cfg.now = lambda: NOW + dt.timedelta(weeks=5)
    assert await scheduler.tick(bot, cfg, repo) == 0
    assert not any("снятие" in t for t in s.texts(CLIENT))


async def test_bot_was_down_sends_only_overdue(cfg, repo, env):
    dp, bot, s = env
    repo.mark_visit(CLIENT, "lash", "m1")
    cfg.now = lambda: NOW + dt.timedelta(weeks=6)
    assert await scheduler.tick(bot, cfg, repo) == 1
    assert "снятие" in s.last(CLIENT).text


async def test_admin_home_and_clients(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "l:round:bright"))
    await dp.feed_update(bot, msg(CLIENT, "где вы"))
    await dp.feed_update(bot, msg(ADMIN, "/admin"))
    assert "по анкете <b>1</b>" in s.last(ADMIN).text
    await dp.feed_update(bot, msg(ADMIN, "/clients"))
    assert any(b.callback_data == f"cl:{CLIENT}" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"cl:{CLIENT}"))
    assert "где вы" in s.last(ADMIN).text


async def test_demo_commands(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.admin_ids
    repo.touch_user(CLIENT, "U", "u")
    repo.mark_visit(CLIENT, "lash", "m1")
    await dp.feed_update(bot, msg(CLIENT, "/demo_remind"))
    assert "Пора на коррекцию" in s.last(CLIENT).text
    await dp.feed_update(bot, msg(CLIENT, "/demo_overdue"))
    assert "снятие" in s.last(CLIENT).text
    await dp.feed_update(bot, msg(CLIENT, "/demo_reset"))
    assert repo.user(CLIENT) is None and repo.history(CLIENT, 10) == []
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids


async def test_demo_commands_off_without_demo_mode(env, cfg):
    dp, bot, s = env
    cfg.demo_mode = False
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids
