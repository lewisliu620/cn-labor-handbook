/* 离线站前端逻辑：搜索、分类筛选、条目渲染、模板复制、报销估算计算器 */
(function () {
  'use strict';

  const DATA = window.HANDBOOK_DATA;
  const sourceMap = {};
  DATA.sources.forEach(function (s) { sourceMap[s.id] = s; });

  let activeCategory = 'all';
  let keyword = '';

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function sourceLinks(entry) {
    return entry.sources.map(function (ref) {
      const src = sourceMap[ref.source];
      if (!src) return '';
      const label = src.title + ' · ' + ref.article;
      return '<div class="src-item">[' + escapeHtml(ref.source) + '] ' +
        escapeHtml(ref.article) + ' · <a href="' + escapeHtml(src.url) + '" target="_blank" rel="noopener noreferrer">' +
        escapeHtml(src.title) + '</a></div>';
    }).join('');
  }

  function renderCard(entry) {
    const regionBadge = entry.region_note ? '<span class="badge region">地方口径</span>' : '';
    const copyBtn = entry.category === 'template'
      ? '<button class="copy-btn" data-id="' + escapeHtml(entry.id) + '">复制模板文本</button>'
      : '';
    const bodyHtml = '<ul class="body-list">' + entry.body.map(function (line) {
      return '<li>' + escapeHtml(line) + '</li>';
    }).join('') + '</ul>';
    return '<article class="card" id="' + escapeHtml(entry.id) + '">' +
      '<h3>' + escapeHtml(entry.title) + '</h3>' +
      '<div class="meta">' +
        '<span class="badge">' + escapeHtml(entry.evidence) + '</span>' +
        '<span class="badge">' + escapeHtml(entry.category) + '</span>' +
        regionBadge +
      '</div>' +
      '<p class="summary">' + escapeHtml(entry.summary) + '</p>' +
      bodyHtml +
      '<div class="sources">' + sourceLinks(entry) + '</div>' +
      copyBtn +
    '</article>';
  }

  function matches(entry) {
    if (activeCategory !== 'all' && entry.category !== activeCategory) return false;
    if (!keyword) return true;
    const hay = [entry.title, entry.summary, entry.tags.join(' '), entry.body.join(' ')].join(' ');
    return hay.toLowerCase().indexOf(keyword.toLowerCase()) >= 0;
  }

  function render() {
    const list = DATA.entries.filter(matches);
    const container = document.getElementById('entries');
    if (list.length === 0) {
      container.innerHTML = '<div class="empty">没有匹配的条目，换个关键词试试。</div>';
      return;
    }
    container.innerHTML = list.map(renderCard).join('');
    document.querySelectorAll('.copy-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const entry = DATA.entries.find(function (e) { return e.id === btn.dataset.id; });
        if (!entry) return;
        const text = entry.body.join('\n');
        navigator.clipboard.writeText(text).then(function () {
          btn.textContent = '已复制 ✓';
          btn.classList.add('done');
          setTimeout(function () { btn.textContent = '复制模板文本'; btn.classList.remove('done'); }, 1600);
        }).catch(function () {
          const ta = document.createElement('textarea');
          ta.value = text; document.body.appendChild(ta); ta.select();
          document.execCommand('copy'); document.body.removeChild(ta);
          btn.textContent = '已复制 ✓';
        });
      });
    });
  }

  function initChips() {
    const chips = document.getElementById('chips');
    const all = [{ id: 'all', label: '全部' }].concat(DATA.categories);
    chips.innerHTML = all.map(function (c) {
      return '<button class="chip' + (c.id === 'all' ? ' active' : '') + '" data-id="' + c.id + '">' + escapeHtml(c.label) + '</button>';
    }).join('');
    chips.querySelectorAll('.chip').forEach(function (chip) {
      chip.addEventListener('click', function () {
        activeCategory = chip.dataset.id;
        chips.querySelectorAll('.chip').forEach(function (x) { x.classList.remove('active'); });
        chip.classList.add('active');
        render();
      });
    });
  }

  function bindPoolCalc() {
    const btn = document.getElementById('pool-calc');
    if (!btn) return;
    btn.addEventListener('click', function () {
      const r = Calc.estimatePool({
        totalFee: document.getElementById('pool-total').value,
        coveredFee: document.getElementById('pool-covered').value,
        deductible: document.getElementById('pool-deductible').value,
        rate: document.getElementById('pool-rate').value,
        cap: document.getElementById('pool-cap').value
      });
      const ratePct = (r.rate * 100).toFixed(1) + '%';
      document.getElementById('pool-result').innerHTML =
        '<div class="line">统筹基金支付：<strong>¥' + r.fundPay.toFixed(2) + '</strong></div>' +
        '<div class="line">个人负担：<strong>¥' + r.personalPay.toFixed(2) + '</strong></div>' +
        '<div class="formula">公式：（政策范围内费用 ¥' + r.coveredFee.toFixed(2) + ' − 起付线 ¥' + r.deductible.toFixed(2) +
        '）× 报销比例 ' + ratePct + (r.cap ? '，受封顶线 ¥' + r.cap.toFixed(2) + ' 约束' : '') + ' = 基金支付。</div>' +
        '<div class="notice">依据《社会保险法》第二十八条、第二十九条；起付线/比例/封顶线为参保地口径，请替换为当地实际数值。本结果为估算，不构成待遇承诺。</div>';
    });
  }

  function bindIllnessCalc() {
    const btn = document.getElementById('ill-calc');
    if (!btn) return;
    btn.addEventListener('click', function () {
      const r = Calc.estimateCriticalIllness({
        compliantOutOfPocket: document.getElementById('ill-out').value,
        ciDeductible: document.getElementById('ill-deductible').value,
        ciRate: document.getElementById('ill-rate').value,
        ciCap: document.getElementById('ill-cap').value
      });
      const ratePct = (r.ciRate * 100).toFixed(1) + '%';
      document.getElementById('ill-result').innerHTML =
        '<div class="line">大病保险支付：<strong>¥' + r.pay.toFixed(2) + '</strong></div>' +
        '<div class="formula">公式：（合规个人负担 ¥' + r.compliantOutOfPocket.toFixed(2) + ' − 大病起付线 ¥' + r.ciDeductible.toFixed(2) +
        '）× 大病报销比例 ' + ratePct + (r.ciCap ? '，受大病封顶线 ¥' + r.ciCap.toFixed(2) + ' 约束' : '') + '。</div>' +
        '<div class="notice">依据国办发〔2015〕57号；大病起付线、分段比例与封顶线以参保地方案为准。</div>';
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initChips();
    render();
    const search = document.getElementById('search');
    search.addEventListener('input', function () { keyword = search.value.trim(); render(); });
    bindPoolCalc();
    bindIllnessCalc();
  });
})();
