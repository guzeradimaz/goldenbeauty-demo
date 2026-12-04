"""public/shared/engine.js (эмуляторы и квиз на сайте) подбирает и разбирает вопросы так же, как бот."""
import json
import shutil
import subprocess

import pytest

from goldenbeauty_bot import engine

from .conftest import BOT

ENGINE = BOT.parent / "public" / "shared" / "engine.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node не установлен")

QUESTIONS = ["Какой эффект мне подойдёт?", "Где вы находитесь?", "как добраться", "через сколько коррекция",
             "сколько стоит ламинирование бровей", "сколько стоит наращивание", "прайс", "позовите мастера",
             "Добрый день", "абырвалг", "телефон", "есть окошко на субботу?", "ул. Скрипникова", "делаете маникюр?",
             "покраснел глаз после наращивания", "привет, хочу брови"]


def node(expr: str):
    js = (f"const E=require({json.dumps(str(ENGINE))});"
          f"const D={{config:require({json.dumps(str(BOT / 'config.json'))}),faq:require({json.dumps(str(BOT / 'faq.json'))})}};"
          f"console.log(JSON.stringify({expr}))")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def test_analyze_matches(cfg):
    js = node(f"{json.dumps(QUESTIONS, ensure_ascii=False)}.map(q=>E.analyze(D,q))")
    assert js == [engine.analyze(cfg, q).as_dict() for q in QUESTIONS]


def test_recommend_matches_for_all_combinations(cfg):
    L = cfg.lashes
    combos = [[s["id"], r["id"]] for s in L["eye_shapes"] for r in L["results"]] + [["triangle", "natural"], ["almond", "x"]]
    js = node(f"{json.dumps(combos)}.map(([s,r])=>E.recommend(D,s,r))")
    py = [(lambda x: x.as_dict() if x else None)(engine.recommend(cfg, s, r)) for s, r in combos]
    assert js == py


def test_brows_match(cfg):
    ids = [b["id"] for b in cfg.raw["brows"]] + ["nope"]
    assert node(f"{json.dumps(ids)}.map(i=>E.brow(D,i))") == [engine.brow(cfg, i) for i in ids]
