from goldenbeauty_bot import engine, texts


def test_almond_noticeable_is_fox_2d(cfg):
    r = engine.recommend(cfg, "almond", "noticeable")
    assert [e["id"] for e in r.effects] == ["fox", "squirrel"] and r.volume == "2d"
    assert (r.price, r.minutes) == (65, 120)
    t = texts.recommendation(cfg, r)
    assert "лисий эффект 2D" in t and "≈ 65 BYN, ~2 ч" in t and "беличий" in t


def test_every_shape_and_result_gives_two_known_effects(cfg):
    L = cfg.lashes
    for s in L["eye_shapes"]:
        for res in L["results"]:
            r = engine.recommend(cfg, s["id"], res["id"])
            assert len(r.effects) == 2 and len({e["id"] for e in r.effects}) == 2
            assert all(cfg.option("effects", e["id"]) for e in r.effects)
            assert r.volume == res["volume"]


def test_droopy_never_gets_fox(cfg):
    # лисий эффект тянет внешний уголок вниз - опущенным уголкам его не предлагаем
    for res in ("natural", "noticeable", "bright"):
        assert "fox" not in [e["id"] for e in engine.recommend(cfg, "droopy", res).effects]


def test_extra_price_and_time_for_kim(cfg):
    r = engine.recommend(cfg, "almond", "bright")
    assert r.effects[0]["id"] == "kim" and (r.price, r.minutes) == (80, 165)


def test_unknown_ids_rejected(cfg):
    assert engine.recommend(cfg, "triangle", "natural") is None
    assert engine.recommend(cfg, "almond", "extreme") is None
    assert engine.brow(cfg, "tattoo") is None
    assert engine.brow(cfg, "lamination")["price"] == 60


def test_analyze(cfg):
    a = lambda t: engine.analyze(cfg, t)
    assert a("Какой эффект мне подойдёт?").kind == "pick"
    assert a("Где вы находитесь?").faq == ["address"]
    assert a("через сколько коррекция").faq == ["correction"]
    assert a("сколько стоит ламинирование бровей").kind == "brows"
    assert a("сколько стоит наращивание").kind == "price"
    assert a("делаете маникюр?").faq == ["nails"]
    assert a("позовите мастера").kind == "handoff"
    assert a("Добрый день").kind == "greeting"
    assert a("абырвалг").kind == "unknown"


def test_every_price_marked_approximate(cfg):
    assert "примерн" in texts.price_list(cfg).lower()
    assert "примерн" in cfg.raw["_note"].lower()
    assert "примерн" in texts.recommendation(cfg, engine.recommend(cfg, "round", "bright")).lower()
