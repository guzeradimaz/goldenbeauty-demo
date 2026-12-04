# Golden Beauty: proposal, demos and the "Find my look" bot

A commercial proposal with live demos, made for Golden Beauty, a brow, lash and nail salon in Minsk (21 Skripnikova St). New clients ask in chat "which lash effect suits me, which volume?", which turns into long consultations; lash and brow corrections are due every 3-4 weeks and clients forget; there is no website to send people to from search. The salon already takes online bookings in DIKIDI, so the bot never books by itself: every answer carries a "Записаться" button to their DIKIDI page. The demos are concepts made without the business's involvement.

Live: https://guzerchuk.site/demo/goldenbeauty/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): pains, offer, embedded demos, price, plan |
| `public/bot/` | Web emulator of the Telegram bot (client and master views): selfie -> eye shape -> "естественно / заметно / ярко" -> 2 effects, volume, price and time; questionnaire without a photo; brows; "visit done" (service + master) -> correction reminder; "+3 недели" / "+5 недель" time machine and a "Сценарий" autoplay. Works without a token |
| `public/insta/` | "How it looks in Instagram Direct": "какой эффект мне подойдёт?" -> link to the quiz or the selfie flow. Data in `insta/brand.js` |
| `public/site/` | One-page site: directions (lashes / brows / nails), "Подобрать образ" quiz (same rules as the bot, with an example selfie preset), price list, works placeholders ("из Instagram"), address, DIKIDI and WhatsApp buttons, "Демо-версия" badge |
| `public/shared/` | `engine.js` (the bot's recommendation rules ported to JS) and `texts.js` (same wording + the effect scheme drawing), used by the emulators and the site |
| `public/data/data.js` | Generated from `bot/config.json` and `bot/faq.json` |
| `public/tokens.css` | Shared design tokens (champagne paper + espresso ink, antique-gold accent, Forum + Commissioner) |
| `public/img/` | Stock photos from Wikimedia Commons, see `img/CREDITS.txt`. Not the salon's work or clients |
| `bot/` | The real Telegram bot: Python 3.11+, aiogram 3, SQLite, Claude vision (optional), HTTP API on port 8832, pytest suite, Docker |
| `DEMO_SCRIPT.md` | 2-minute phone demo script and questions for the owner (Russian) |

## Where to change prices, effects and intervals

Everything is in **`bot/config.json`** (all values are placeholders, marked "примерно"):

* `lashes.eye_shapes`, `lashes.results` - the two quiz questions; each result maps to a volume;
* `lashes.volumes` - price (BYN) and minutes per volume (classic, 2D, 3D, Hollywood);
* `lashes.effects` - effect names, one-line descriptions, surcharge (`extra`, `minutes`) and `profile` (lash lengths used to draw the effect scheme until real photos are added);
* `lashes.match[eye_shape][result]` - the two recommended effects, best first. This table is the whole "lash maker logic": edit it with the salon's masters;
* `lashes.confidence_min` - below this Claude confidence the bot asks the eye shape with buttons;
* `brows` - brow options with price and time;
* `services` + `categories` - the price list shown in the bot and on the site;
* `masters` - master names for "visit done" (placeholders "Мастер 1..3");
* `visits[].remind_days` / `overdue_days` / `overdue_text` - "Пора на коррекцию" after N days, then a soft "Записать вас на снятие или новую процедуру?" if no new visit was marked within `overdue_days`;
* `booking.url` - the DIKIDI link behind every "Записаться" button.

FAQ answers (address, corrections, nails, contacts) are in `bot/faq.json`. After editing either file run

```bash
cd bot && python -m goldenbeauty_bot.sync_public   # rewrites public/data/data.js and the price block in public/site/index.html
```

## Run the bot

```bash
cd bot
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # BOT_TOKEN from @BotFather, ADMIN_IDS, optional ANTHROPIC_API_KEY
.venv/bin/python -m goldenbeauty_bot.main --check   # dry run without a token
.venv/bin/python -m goldenbeauty_bot.main
.venv/bin/python -m pytest -q                # 34 tests, Telegram and Claude are faked, JS engine checked against Python
```

* Client sends a selfie -> the bot asks Claude (`claude-sonnet-5`, official `anthropic` SDK) for the **eye shape only** (an id from `config.json`) and a confidence. The effect, volume, price and time are always computed by `engine.recommend` from the config, so the model cannot pick an effect or quote a price.
* No `ANTHROPIC_API_KEY`, an API error, no face or low confidence -> the bot asks the eye shape with buttons.
* **Selfies are not stored.** The photo is downloaded into memory, sent to Claude and dropped right after the answer: it is never written to disk or SQLite (the history only says "[селфи]") and is never forwarded to masters. Anthropic's API does not train on API inputs by default; mention the photo processing in the salon's privacy notice.
* Admin presses "Визит проведён" -> picks the service and the master -> the reminder goes out after `remind_days`; if no new visit is marked by `remind_days + overdue_days`, the soft "removal or new procedure?" message is sent (checked every minute). Marking a new visit closes the old one.
* Demo commands (`DEMO_MODE=1`): `/demo_admin` (become a master), `/demo_remind` (reminder now), `/demo_overdue` ("missed correction" now), `/demo_reset`.

HTTP API (`127.0.0.1:8832`): `GET /api/health`, `POST /api/recommend` (`{"eye_shape", "result"}`), `POST /api/brows` (`{"option"}`), `POST /api/selfie` (raw image body -> eye shape), `POST /api/answer` (`{"text": ...}`).

## Docker and deploy

```bash
cd bot
cp .env.example .env && nano .env
docker compose up -d --build     # SQLite in the goldenbeauty-state volume, port 8832 bound to localhost only
docker compose logs -f
```

The image runs `--check` at build time. Updating prices: edit `config.json`, `docker compose restart` (the file is mounted read-only). Without Docker use a systemd unit running `.venv/bin/python -m goldenbeauty_bot.main` from `bot/`.

The static pages deploy with `cd .. && ./deploy.sh goldenbeauty`. For a real launch copy `public/site/` with `tokens.css`, `img/`, `data/` and `shared/`, set `BOOKING_URL`, `WA_URL` and `BOT_URL` at the top of `site/index.html`, replace the stock photos with the salon's works, remove the "Демо-версия" badge, the demo bar and the `noindex` meta.

## Connecting Instagram Direct (Instagram Messaging API)

The demo only simulates Direct (`public/insta/`). To answer real Direct messages:

1. **Account.** Switch @golden.beauty.minsk to an Instagram **Business** (or Creator) account linked to a Facebook Page owned by the salon. Enable *Settings -> Messages -> Allow access to messages*.
2. **Meta app.** At developers.facebook.com create an app (type Business), add the **Instagram** product and the salon's account as a tester while in development.
3. **Permissions.** `instagram_business_basic` and `instagram_business_manage_messages` (Instagram Login), or `instagram_basic`, `instagram_manage_messages`, `pages_manage_metadata`, `pages_messaging` (Facebook Login). Submit them for **App Review** and complete Business Verification.
4. **Webhook.** HTTPS endpoint, e.g. `https://<domain>/ig/webhook`: answer the `GET` verification, check `X-Hub-Signature-256` on every `POST`, subscribe to `messages`.
5. **Handler.** Text -> `POST http://127.0.0.1:8832/api/answer`; for `kind: "pick"` reply with the quiz link (`/site/#pick`) and ask for a selfie. Image attachment -> download, `POST` to `/api/selfie`, then offer the three results as quick replies and call `/api/recommend`. Send replies with `POST /{ig-user-id}/messages` plus a link to DIKIDI. `kind: "handoff"` -> leave the thread for a master.
6. **Rules.** Replies are allowed within 24 hours after the client's last message, so the 3-week correction reminder stays in Telegram.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
