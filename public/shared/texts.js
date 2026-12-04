/* Golden Beauty: message texts for the web emulators and the site quiz, same wording as bot/goldenbeauty_bot/texts.py.
   Needs data/data.js + engine.js. Also draws the effect scheme (placeholder until real works from Instagram). */
(function (root) {
  'use strict';
  const D = root.GOLDEN, C = D.config, E = root.GoldenEngine;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const dur = m => { const h = Math.floor(m / 60), r = m % 60; return h && r ? h + ' ч ' + r + ' мин' : h ? h + ' ч' : r + ' мин'; };
  const faqItem = id => D.faq.items.find(f => f.id === id);
  const shapeName = id => E.opt(C, 'eye_shapes', id).name;
  const volName = id => E.opt(C, 'volumes', id).name;

  /* lash-length scheme of an effect: 7 lashes along the upper lid, lengths from config "profile" */
  function effectSvg(id, cls){
    const e = E.opt(C, 'effects', id), p = e.profile;
    const q = t => { const x = (1-t)*(1-t)*8 + 2*(1-t)*t*60 + t*t*112, y = (1-t)*(1-t)*44 + 2*(1-t)*t*6 + t*t*40;
      const dx = 2*(1-t)*(60-8) + 2*t*(112-60), dy = 2*(1-t)*(6-44) + 2*t*(40-6), l = Math.hypot(dx, dy); return [x, y, dy / l, -dx / l]; };
    let lashes = '';
    p.forEach((len, i) => {
      const t = 0.12 + i * (0.76 / (p.length - 1)), [x, y, nx, ny] = q(t), L = len * 2.1;
      const tilt = (t - 0.5) * 0.9, ex = x + (nx + tilt) * L, ey = y + ny * L;
      lashes += '<path d="M' + x.toFixed(1) + ' ' + y.toFixed(1) + ' Q' + ((x + ex) / 2 + tilt * 6).toFixed(1) + ' ' + ((y + ey) / 2 - 2).toFixed(1) + ' ' + ex.toFixed(1) + ' ' + ey.toFixed(1) + '"/>';
    });
    return '<svg class="' + (cls || 'fx') + '" viewBox="-6 -22 132 84" aria-label="Схема эффекта ' + esc(e.name) + '">' +
      '<path d="M8 44 Q60 6 112 40 Q60 70 8 44Z" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1.6"/>' +
      '<circle cx="60" cy="40" r="11" fill="currentColor" fill-opacity=".18"/>' +
      '<g fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round">' + lashes + '</g></svg>';
  }

  const T = {
    esc, dur, faqItem, shapeName, volName, effectSvg,
    greeting: () => 'Здравствуйте! Это бот салона <b>' + esc(C.business.name) + '</b> ✨<br>Пришлите селфи - подскажу эффект ресниц, цену и время.<br>Или выберите кнопку ниже.',
    menu: () => 'Пришлите селфи или выберите кнопку 👇',
    selfieHint: () => 'Пришлите селфи анфас при дневном свете 📸<br>Смотрю только форму глаз, фото не сохраняю.',
    noAi: () => 'Селфи получила 👍 Уточню 2 вещи кнопками:',
    unsure: () => 'Не получилось разглядеть глаза 🙈 Выберите форму сами:',
    eyeQ: () => '<b>Подбор ресниц</b> · 1/2<br>Какая у вас форма глаз?',
    resultQ: (shape, fromSelfie) => (fromSelfie ? 'Вижу на фото: ' : 'Форма глаз: ') + esc(shapeName(shape).toLowerCase()) + (fromSelfie ? ' глаза.' : '.') +
      '<br><b>Подбор ресниц</b> · 2/2<br>Какой результат хотите?',
    recommendation(r){
      const m = r.effects[0], a = r.effects[1];
      return 'Вам подойдёт: <b>' + esc(m.name.toLowerCase()) + ' эффект ' + esc(volName(r.volume)) + '</b> - ' + esc(m.about) +
        '<br><b>≈ ' + m.price + ' BYN, ~' + dur(m.minutes) + '</b>' +
        '<br>Ещё вариант: ' + esc(a.name.toLowerCase()) + ', ≈ ' + a.price + ' BYN' +
        '<br><i class="muted">Цена примерная, точно скажет мастер.</i>';
    },
    browsQ: () => '<b>Брови</b><br>Что хотите сделать?',
    browAnswer: b => '<b>' + esc(b.name) + '</b> - ' + esc(b.about) + '<br><b>≈ ' + b.price + ' BYN, ~' + dur(b.minutes) + '</b><br><i class="muted">Цена примерная, точно скажет мастер.</i>',
    handoffClient: () => 'Передаю мастеру - ответ придёт сюда.',
    priceList(){
      let h = '<b>Прайс</b> <span class="muted">(примерно, демо)</span>';
      C.categories.forEach(c => {
        h += '<br><br><b>' + esc(c.name) + '</b>';
        C.services.filter(s => s.category === c.id).forEach(s => { h += '<br>• ' + esc(s.name) + ' - ' + s.price + ' BYN, ~' + dur(s.minutes); });
      });
      return h + '<br><br><i class="muted">' + esc(C.price_note) + '</i>';
    },
    faq: id => esc(faqItem(id).answer),
    answer: r => r.faq.map(id => esc(faqItem(id).answer)).join('<br>'),
    unknown: () => 'Не поняла вопрос 🙈 Пришлите селфи или выберите кнопку.',
    masterName: id => (C.masters.find(m => m.id === id) || {name: id}).name,
    reminder: (v, master) => 'Пора на коррекцию к вашему мастеру ✨<br>' + esc(v.name) + ' - прошло ' + Math.floor(v.remind_days / 7) + ' нед., ' + esc(T.masterName(master)) + ' ждёт вас.<br>Выберите время:',
    overdue: v => 'Коррекция уже прошла 🙂 Ничего страшного.<br>' + esc(v.overdue_text),
    adminReply: t => '💬 <b>Мастер:</b><br>' + esc(t)
  };
  root.GoldenTexts = T;
})(window);
