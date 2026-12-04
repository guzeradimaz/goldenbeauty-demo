/* Brand data for the Direct emulator (insta/index.html) and the bot emulator. Prices, effects and intervals come
   from ../data/data.js (generated from bot/config.json), so the emulators pick exactly like the Telegram bot.
   Sample photos are stock images from Wikimedia Commons (see img/CREDITS.txt), not the salon's clients or works.
   In the real bot the eye shape comes from Claude vision; here it is preset per sample. */
window.BRAND = {
  name: 'Golden Beauty',
  handle: 'golden.beauty.minsk',
  initials: 'GB',
  category: 'Салон красоты · брови, ресницы, ногти',
  rating: '69 отзывов на Яндекс.Картах',
  address: 'Минск, ул. Скрипникова 21',
  phoneTel: '+375336191495',
  links: { back: '../', site: '../site/', bot: '../bot/', quiz: '../site/#pick' },
  demo: {
    start: '21:14',
    client: { name: 'Клиентка (демо)', handle: 'client.demo', initials: 'К' }
  },
  samples: [
    { id: 'selfie', img: '../img/selfie.jpg', label: 'Селфи анфас', ask: 'Вот селфи', eye_shape: 'almond', confidence: 0.84 },
    { id: 'side', img: '../img/lash-makeup.jpg', label: 'Фото сбоку', ask: 'А так видно?', eye_shape: 'almond', confidence: 0.35 }
  ],
  quick: ['Какой эффект мне подойдёт?', 'Сколько стоит ламинирование бровей?', 'Где вы находитесь?'],
  replies: ['Да, можно! Линзы снимаем на время процедуры. Записать вас?', 'Пришлите, пожалуйста, фото ваших ресниц сейчас - подскажу точнее.'],
  stats: { answered: 11, handed: 1 }
};
