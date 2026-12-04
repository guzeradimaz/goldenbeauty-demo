/* Golden Beauty: the same rules as bot/goldenbeauty_bot/engine.py (lash effect pick, brow price, question matching).
   Used by the bot and Direct emulators and the site quiz; bot/tests/test_js_engine.py checks both give equal results.
   Works in the browser (window.GoldenEngine) and in node (module.exports). Data: {config, faq} from data/data.js. */
(function (root) {
  'use strict';
  const MAX_FAQ = 2;

  function norm(text) {
    let t = String(text || '').toLowerCase().replace(/ё/g, 'е');
    t = t.replace(/[^\p{L}\p{N}_\s]/gu, ' ');
    return ' ' + t.replace(/\s+/g, ' ').trim() + ' ';
  }
  const has = (t, keys) => keys.some(k => t.includes(k));
  const result = (kind, o) => Object.assign({kind, faq: [], reason: ''}, o || {});
  const opt = (cfg, group, id) => cfg.lashes[group].find(o => o.id === id) || null;

  function analyze(data, text) {
    const cfg = data.config, f = data.faq, t = norm(text);
    if (has(t, cfg.handoff.human_keys)) return result('handoff', {reason: 'human'});
    if (has(t, f.pick_keys)) return result('pick');
    const faq = f.items.filter(it => has(t, it.keys)).map(it => it.id).slice(0, MAX_FAQ);
    if (faq.length) return result('answer', {faq});
    if (has(t, f.brow_keys)) return result('brows');
    if (has(t, f.price_keys)) return result('price');
    if (has(t, f.greeting_keys)) return result('greeting');
    return result('unknown');
  }

  /* eye shape + wanted result -> 2 effects, volume, price and time; null for unknown ids */
  function recommend(data, eyeShape, res) {
    const cfg = data.config, r = opt(cfg, 'results', res);
    if (!opt(cfg, 'eye_shapes', eyeShape) || !r) return null;
    const vol = opt(cfg, 'volumes', r.volume);
    const effects = cfg.lashes.match[eyeShape][res].map(id => {
      const e = opt(cfg, 'effects', id);
      return {id: e.id, name: e.name, about: e.about, price: vol.price + e.extra, minutes: vol.minutes + e.minutes};
    });
    return {eye_shape: eyeShape, result: res, volume: vol.id, effects, price: effects[0].price, minutes: effects[0].minutes};
  }

  function brow(data, id) { return data.config.brows.find(b => b.id === id) || null; }

  const api = {norm, analyze, recommend, brow, opt};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.GoldenEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
