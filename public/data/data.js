/* Сгенерировано из bot/config.json и bot/faq.json: python -m goldenbeauty_bot.sync_public. Не править руками. */
window.GOLDEN = {
 "config": {
  "_note": "Все цены, длительности, эффекты и интервалы - ПРИМЕРНЫЕ (демо). Реальный прайс салона сюда. После правки: python -m goldenbeauty_bot.sync_public",
  "timezone": "Europe/Minsk",
  "business": {
   "name": "Golden Beauty",
   "niche": "Салон красоты: брови, ресницы, ногти",
   "address": "Минск, ул. Скрипникова 21",
   "phone": "+375 33 619-14-95",
   "phone_tel": "+375336191495",
   "messengers": "WhatsApp / Viber",
   "whatsapp": "https://wa.me/375336191495",
   "viber": "viber://chat?number=%2B375336191495",
   "instagram": "golden.beauty.minsk",
   "instagram_url": "https://www.instagram.com/golden.beauty.minsk/",
   "maps": {
    "yandex": "https://yandex.by/maps/?text=Golden%20Beauty%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA%20%D0%A1%D0%BA%D1%80%D0%B8%D0%BF%D0%BD%D0%B8%D0%BA%D0%BE%D0%B2%D0%B0%2021"
   },
   "rating": "69 отзывов на Яндекс.Картах"
  },
  "booking": {
   "url": "https://dikidi.net/973482",
   "name": "DIKIDI"
  },
  "price_note": "Цены примерные (демо). Точную стоимость назовёт мастер.",
  "lashes": {
   "confidence_min": 0.6,
   "eye_shapes": [
    {
     "id": "almond",
     "name": "Миндалевидные",
     "hint": "уголки на одной линии"
    },
    {
     "id": "round",
     "name": "Круглые",
     "hint": "глаз почти круглый"
    },
    {
     "id": "droopy",
     "name": "Опущенные уголки",
     "hint": "внешний уголок ниже"
    },
    {
     "id": "hooded",
     "name": "Нависшее веко",
     "hint": "веко прячет складку"
    },
    {
     "id": "close",
     "name": "Близко посаженные",
     "hint": "между глаз меньше глаза"
    },
    {
     "id": "wide",
     "name": "Широко посаженные",
     "hint": "между глаз больше глаза"
    }
   ],
   "results": [
    {
     "id": "natural",
     "name": "Естественно",
     "volume": "classic"
    },
    {
     "id": "noticeable",
     "name": "Заметно",
     "volume": "2d"
    },
    {
     "id": "bright",
     "name": "Ярко",
     "volume": "3d"
    }
   ],
   "volumes": [
    {
     "id": "classic",
     "name": "Классика",
     "price": 55,
     "minutes": 105
    },
    {
     "id": "2d",
     "name": "2D",
     "price": 65,
     "minutes": 120
    },
    {
     "id": "3d",
     "name": "3D",
     "price": 75,
     "minutes": 150
    },
    {
     "id": "hollywood",
     "name": "Голливуд 4-6D",
     "price": 90,
     "minutes": 165
    }
   ],
   "effects": [
    {
     "id": "natural",
     "name": "Натуральный",
     "about": "как свои, только гуще",
     "extra": 0,
     "minutes": 0,
     "profile": [
      6,
      7,
      8,
      9,
      9,
      10,
      10
     ]
    },
    {
     "id": "fox",
     "name": "Лисий",
     "about": "вытягивает взгляд к вискам",
     "extra": 0,
     "minutes": 0,
     "profile": [
      6,
      7,
      8,
      9,
      10,
      11,
      12
     ]
    },
    {
     "id": "doll",
     "name": "Кукольный",
     "about": "открывает и «распахивает» взгляд",
     "extra": 0,
     "minutes": 0,
     "profile": [
      8,
      9,
      11,
      12,
      11,
      9,
      8
     ]
    },
    {
     "id": "squirrel",
     "name": "Беличий",
     "about": "акцент ближе к внешнему краю",
     "extra": 0,
     "minutes": 0,
     "profile": [
      6,
      7,
      8,
      9,
      11,
      12,
      9
     ]
    },
    {
     "id": "kim",
     "name": "Ким (лучики)",
     "about": "длинные лучи на ровной базе",
     "extra": 5,
     "minutes": 15,
     "profile": [
      7,
      10,
      7,
      11,
      8,
      12,
      9
     ]
    },
    {
     "id": "wet",
     "name": "Мокрый",
     "about": "слипшиеся лучики, эффект туши",
     "extra": 5,
     "minutes": 15,
     "profile": [
      7,
      9,
      7,
      10,
      8,
      11,
      8
     ]
    }
   ],
   "match": {
    "almond": {
     "natural": [
      "natural",
      "squirrel"
     ],
     "noticeable": [
      "fox",
      "squirrel"
     ],
     "bright": [
      "kim",
      "wet"
     ]
    },
    "round": {
     "natural": [
      "squirrel",
      "natural"
     ],
     "noticeable": [
      "fox",
      "squirrel"
     ],
     "bright": [
      "fox",
      "kim"
     ]
    },
    "droopy": {
     "natural": [
      "natural",
      "doll"
     ],
     "noticeable": [
      "doll",
      "squirrel"
     ],
     "bright": [
      "doll",
      "kim"
     ]
    },
    "hooded": {
     "natural": [
      "doll",
      "natural"
     ],
     "noticeable": [
      "doll",
      "squirrel"
     ],
     "bright": [
      "kim",
      "doll"
     ]
    },
    "close": {
     "natural": [
      "squirrel",
      "natural"
     ],
     "noticeable": [
      "fox",
      "squirrel"
     ],
     "bright": [
      "fox",
      "kim"
     ]
    },
    "wide": {
     "natural": [
      "natural",
      "doll"
     ],
     "noticeable": [
      "doll",
      "natural"
     ],
     "bright": [
      "doll",
      "wet"
     ]
    }
   }
  },
  "brows": [
   {
    "id": "correction",
    "name": "Коррекция формы",
    "about": "воск или пинцет",
    "price": 20,
    "minutes": 30
   },
   {
    "id": "tint",
    "name": "Окрашивание + коррекция",
    "about": "краска или хна",
    "price": 35,
    "minutes": 45
   },
   {
    "id": "lamination",
    "name": "Ламинирование + окрашивание + коррекция",
    "about": "волоски уложены на 4-6 недель",
    "price": 60,
    "minutes": 75
   }
  ],
  "categories": [
   {
    "id": "lashes",
    "name": "Ресницы"
   },
   {
    "id": "brows",
    "name": "Брови"
   },
   {
    "id": "nails",
    "name": "Ногти"
   }
  ],
  "services": [
   {
    "id": "lash_classic",
    "category": "lashes",
    "name": "Наращивание, классика",
    "price": 55,
    "minutes": 105
   },
   {
    "id": "lash_2d",
    "category": "lashes",
    "name": "Наращивание 2D",
    "price": 65,
    "minutes": 120
   },
   {
    "id": "lash_3d",
    "category": "lashes",
    "name": "Наращивание 3D",
    "price": 75,
    "minutes": 150
   },
   {
    "id": "lash_hollywood",
    "category": "lashes",
    "name": "Голливуд 4-6D",
    "price": 90,
    "minutes": 165
   },
   {
    "id": "lash_corr",
    "category": "lashes",
    "name": "Коррекция ресниц (до 3 недель)",
    "price": 45,
    "minutes": 90
   },
   {
    "id": "lash_remove",
    "category": "lashes",
    "name": "Снятие",
    "price": 10,
    "minutes": 20
   },
   {
    "id": "lash_lami",
    "category": "lashes",
    "name": "Ламинирование ресниц",
    "price": 50,
    "minutes": 60
   },
   {
    "id": "brow_corr",
    "category": "brows",
    "name": "Коррекция формы",
    "price": 20,
    "minutes": 30
   },
   {
    "id": "brow_tint",
    "category": "brows",
    "name": "Окрашивание + коррекция",
    "price": 35,
    "minutes": 45
   },
   {
    "id": "brow_lami",
    "category": "brows",
    "name": "Ламинирование + окрашивание + коррекция",
    "price": 60,
    "minutes": 75
   },
   {
    "id": "nails_clean",
    "category": "nails",
    "name": "Маникюр без покрытия",
    "price": 25,
    "minutes": 45
   },
   {
    "id": "nails_gel",
    "category": "nails",
    "name": "Маникюр + гель-лак",
    "price": 45,
    "minutes": 90
   },
   {
    "id": "nails_ext",
    "category": "nails",
    "name": "Наращивание ногтей",
    "price": 80,
    "minutes": 150
   },
   {
    "id": "pedi_gel",
    "category": "nails",
    "name": "Педикюр + гель-лак",
    "price": 55,
    "minutes": 90
   }
  ],
  "masters": [
   {
    "id": "m1",
    "name": "Мастер 1"
   },
   {
    "id": "m2",
    "name": "Мастер 2"
   },
   {
    "id": "m3",
    "name": "Мастер 3"
   }
  ],
  "visits": [
   {
    "id": "lash",
    "name": "Наращивание ресниц",
    "remind_days": 21,
    "overdue_days": 14,
    "overdue_text": "Записать вас на снятие или новую процедуру?"
   },
   {
    "id": "brows",
    "name": "Брови: коррекция / окрашивание",
    "remind_days": 28,
    "overdue_days": 14,
    "overdue_text": "Записать вас на новую коррекцию бровей?"
   },
   {
    "id": "brow_lami",
    "name": "Ламинирование бровей",
    "remind_days": 42,
    "overdue_days": 14,
    "overdue_text": "Записать вас на новое ламинирование?"
   },
   {
    "id": "nails",
    "name": "Маникюр с покрытием",
    "remind_days": 21,
    "overdue_days": 14,
    "overdue_text": "Записать вас на снятие или новый маникюр?"
   }
  ],
  "handoff": {
   "history_messages": 8,
   "human_keys": [
    "мастер",
    "администратор",
    "человек",
    "живой",
    "позвать",
    "жалоб",
    "переделать",
    "аллерг",
    "больно",
    "воспал",
    "слезит",
    "покраснел",
    "отпал"
   ]
  },
  "ai": {
   "model": "claude-sonnet-5",
   "max_tokens": 300
  }
 },
 "faq": {
  "_note": "Ответы бота на частые вопросы. Тексты - демо, уточнить у салона.",
  "pick_keys": [
   "эффект",
   "подойдет",
   "подойдут",
   "подобрать",
   "подбор",
   "какой объем",
   "какие ресниц",
   "что выбрать",
   "не знаю что",
   "посоветуй",
   "селфи"
  ],
  "brow_keys": [
   "бров",
   "ламинир"
  ],
  "price_keys": [
   "сколько стоит",
   "сколько будет",
   "цена",
   "цены",
   "стоимост",
   "прайс",
   "почем"
  ],
  "greeting_keys": [
   " привет",
   " здравств",
   " добрый",
   " доброе",
   " hello",
   " hi "
  ],
  "items": [
   {
    "id": "address",
    "title": "📍 Адрес",
    "keys": [
     "адрес",
     "где вы",
     "где наход",
     "куда идти",
     "как добрат",
     "как пройти",
     "как доехать",
     "скрипников"
    ],
    "answer": "Минск, ул. Скрипникова 21. Маршрут - по кнопке Яндекс.Карт ниже."
   },
   {
    "id": "correction",
    "title": "⏳ Когда коррекция",
    "keys": [
     "коррекц",
     "держат",
     "держит",
     "носить",
     "носятся",
     "сколько ход",
     "отрастают",
     "через сколько"
    ],
    "answer": "Ресницы - коррекция через 3 недели, брови - через 4. Бот сам напомнит, когда пора."
   },
   {
    "id": "booking",
    "title": "🗓 Как записаться",
    "keys": [
     "запис",
     "окно",
     "окошк",
     "свободн",
     "время",
     "когда можно"
    ],
    "answer": "Свободное время видно в онлайн-записи DIKIDI - выберите мастера и время."
   },
   {
    "id": "nails",
    "title": "💅 Ногти",
    "keys": [
     "ногт",
     "маникюр",
     "педикюр",
     "гель-лак",
     "гель лак"
    ],
    "answer": "Маникюр и педикюр тоже делаем - цены в прайсе, запись в DIKIDI."
   },
   {
    "id": "contacts",
    "title": "📞 Связаться",
    "keys": [
     "телефон",
     "номер",
     "позвонить",
     "вайбер",
     "viber",
     "whatsapp",
     "ватсап",
     "инстаграм",
     "instagram"
    ],
    "answer": "+375 33 619-14-95 - WhatsApp, Viber. Instagram: @golden.beauty.minsk"
   }
  ]
 }
};
