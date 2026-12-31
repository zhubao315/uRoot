/* uRoot Research Library — browser-local search over static JSON indexes (1.0).
 * No backend, no server API key, no network beyond fetching static JSON files.
 * Prompt 11: supports ?q= deep links (SearchAction) and real-index discovery suggestions.
 */
(function () {
  'use strict';

  var CATEGORY_LABELS = {
    source: '来源登记',
    dataset: '数据集',
    topic: '专题索引',
    literature: '种子文献',
    literature_topic: '文献主题',
    literature_collection: '专题集合',
    archive_guide: '档案指南',
    reference: '参考文档',
    hint_table: '检索提示表',
    surname: '姓氏百科',
    clan: '宗族与支派',
    jiapu: '家谱目录',
    ytree: 'Y-DNA 树',
    migration_event: '迁徙脉络',
    historical_place: '历史地名',
    service_offering: '祖源服务',
    consultation_stage: '咨询流程',
    synthetic_fixture: '虚构结构样本'
  };
  var STAT_LABELS = [
    ['sources', '登记来源'],
    ['datasets', '数据集清单'],
    ['topics', '专题索引'],
    ['archive_guides', '档案指南'],
    ['seed_literature_records', '种子书目'],
    ['real_external_dataset_records', '已接入外部记录']
  ];

  var state = { index: null, stats: null, category: 'all', query: '' };
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function makeNormalizer(zhMap) {
    return function (text) {
      var out = '';
      var s = String(text == null ? '' : text);
      for (var i = 0; i < s.length; i++) {
        var ch = s.charAt(i);
        out += zhMap[ch] || ch;
      }
      return out.toLowerCase().replace(/\s+/g, '');
    };
  }

  function renderStats(stats) {
    var c = stats.counts || {};
    var html = STAT_LABELS.map(function (pair) {
      var val = c[pair[0]];
      var zero = val === 0;
      return '<div class="lib-stat' + (zero ? ' is-zero' : '') + '"><b>' + esc(val) + '</b><span>' + esc(pair[1]) + '</span></div>';
    }).join('');
    $('lib-stats').innerHTML = html;
    $('lib-stat-note').textContent = '统计口径：' + (stats.honesty_notes && stats.honesty_notes[0] || '由真实文件复算');
    $('lib-count-sources').textContent = '来源 ' + c.sources + ' · 专题 ' + c.topics + ' · 档案指南 ' + c.archive_guides + ' · 已接入外部真实记录 ' + c.real_external_dataset_records;
    $('lib-vocab-rom').textContent = c.romanization_groups + ' 组常见姓氏方言罗马字提示';
    $('lib-vocab-place').textContent = c.historical_place_entries + ' 条历史地名别名（均须人工核验）';
    $('lib-vocab-zh').textContent = '基于内置简繁常见字映射，透明标注命中依据';
  }

  function renderChips() {
    var counts = {};
    state.index.items.forEach(function (it) { counts[it.category] = (counts[it.category] || 0) + 1; });
    var cats = ['all'].concat(state.index.categories);
    $('lib-chips').innerHTML = cats.map(function (cat) {
      var label = cat === 'all' ? '全部资料' : (CATEGORY_LABELS[cat] || cat);
      var n = cat === 'all' ? state.index.items.length : (counts[cat] || 0);
      return '<button type="button" class="lib-chip' + (state.category === cat ? ' is-active' : '') + '" data-cat="' + esc(cat) + '">' + esc(label) + ' · ' + n + '</button>';
    }).join('');
    Array.prototype.forEach.call($('lib-chips').querySelectorAll('.lib-chip'), function (btn) {
      btn.addEventListener('click', function () {
        state.category = btn.getAttribute('data-cat');
        renderChips();
        renderResults();
      });
    });
  }

  function populateSelect(id, values, allLabel) {
    var el = $(id);
    var current = el.value;
    el.innerHTML = '<option value="">' + esc(allLabel) + '</option>' + values.map(function (v) {
      return '<option value="' + esc(v) + '">' + esc(v) + '</option>';
    }).join('');
    if (values.indexOf(current) !== -1) el.value = current;
  }

  function populateFilters() {
    var auth = [], ver = [], src = [];
    state.index.items.forEach(function (it) {
      if (it.authorization_status) auth.push(it.authorization_status);
      if (it.verification_status) ver.push(it.verification_status);
      if (it.source_id) it.source_id.split(',').forEach(function (s) { if (s) src.push(s); });
    });
    populateSelect('lib-filter-auth', Array.from(new Set(auth)).sort(), '全部授权状态');
    populateSelect('lib-filter-ver', Array.from(new Set(ver)).sort(), '全部核验状态');
    populateSelect('lib-filter-src', Array.from(new Set(src)).sort(), '全部来源 ID');
  }

  // Each query token yields a set of OR-alternatives (exact + romanization/place cues);
  // different query tokens are AND-ed. Multi-surname romanizations (e.g. Chan -> 陈/曾)
  // are OR alternatives, never AND-ed together, and are flagged as search-only cues.
  function expandQuery(raw, norm, vocab) {
    var terms = raw.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var options = [];
    var basis = {};
    terms.forEach(function (t) {
      var nt = norm(t);
      var opts = [nt];
      if (nt && nt !== t.toLowerCase().replace(/\s+/g, '')) basis['chinese_zh_hans_hant'] = true;
      var surnameHits = 0;
      (vocab.romanization_groups || []).forEach(function (g) {
        var hit = nt === norm(g.pinyin) || (g.hints || []).some(function (h) { return nt === norm(h.text); });
        if (hit) {
          basis['pinyin_candidate'] = true;
          surnameHits += 1;
          if (g.han) opts.push(norm(g.han));
          if (g.traditional) opts.push(norm(g.traditional));
        }
      });
      if (surnameHits > 1) basis['pinyin_ambiguous_surnames'] = true;
      (vocab.historical_place_aliases || []).forEach(function (p) {
        var names = [p.historical_name].concat(p.aliases || [], p.modern_mapping || []).filter(Boolean);
        if (names.some(function (n) { return norm(n).indexOf(nt) !== -1 || nt.indexOf(norm(n)) !== -1; })) {
          basis['historical_place_alias'] = true;
          names.forEach(function (n) { opts.push(norm(n)); });
        }
      });
      options.push(Array.from(new Set(opts.filter(Boolean))));
    });
    return { options: options, basis: basis };
  }

  function basisLabel(key) {
    return {
      chinese_zh_hans_hant: '简繁匹配',
      pinyin_candidate: '拼音候选',
      pinyin_ambiguous_surnames: '同拼写多姓（须复核）',
      historical_place_alias: '历史地名别名'
    }[key] || key;
  }

  function badgeFor(it) {
    if (it.synthetic) return '<span class="lib-badge is-synthetic">虚构结构样本</span>';
    var a = it.authorization_status || '';
    if (/public_allowed/.test(a)) return '<span class="lib-badge is-open">可公开</span>';
    if (/planned_index_only/.test(a)) return '<span class="lib-badge is-plan">仅规划索引</span>';
    if (/search_hint_only/.test(a)) return '<span class="lib-badge is-plan">检索提示</span>';
    return '<span class="lib-badge">' + esc(CATEGORY_LABELS[it.category] || it.category) + '</span>';
  }

  function renderResults() {
    var norm = makeNormalizer(state.index.match_vocab.zh_trad_to_simple || {});
    var q = state.query.trim();
    var ex = q ? expandQuery(q, norm, state.index.match_vocab) : { options: [], basis: {} };
    var cat = state.category;
    var auth = $('lib-filter-auth').value;
    var ver = $('lib-filter-ver').value;
    var src = $('lib-filter-src').value;
    var hideSynthetic = !$('lib-show-synthetic').checked && cat !== 'synthetic_fixture';

    var matched = state.index.items.filter(function (it) {
      if (cat !== 'all' && it.category !== cat) return false;
      if (hideSynthetic && it.synthetic) return false;
      if (auth && it.authorization_status !== auth) return false;
      if (ver && it.verification_status !== ver) return false;
      if (src && it.source_id.split(',').indexOf(src) === -1 && it.source_id !== src) return false;
      if (!ex.options.length) return true;
      var hay = norm([it.title, it.subtitle, it.summary, it.id, it.source_id, it.dataset_id,
        it.authorization_status, it.reuse_class].concat(it.search_terms || []).join(' '));
      return ex.options.every(function (opts) {
        return opts.some(function (t) { return hay.indexOf(t) !== -1; });
      });
    });

    $('lib-result-count').textContent = matched.length + ' / ' + state.index.items.length + ' 条';
    var notes = Object.keys(ex.basis).map(basisLabel);
    $('lib-match-note').innerHTML = '<b>匹配依据</b>：' +
      (notes.length ? esc(notes.join(' · ')) : '标题 / 摘要 / 来源 ID 本地精确包含') +
      '；拼音候选与历史地名别名仅作检索线索，不作为身份认定或亲属关系证据。' +
      (hideSynthetic ? ' 默认隐藏虚构结构样本，可在左侧勾选显示。' : '');

    if (!matched.length) {
      $('lib-results').innerHTML = '<div class="lib-empty"><h4>没有匹配的公开资料</h4><p>可放宽筛选条件；若某类数据尚未接入，页面统计会如实显示 0，不提供虚构记录。</p></div>';
      return;
    }
    $('lib-results').innerHTML = matched.slice(0, 120).map(function (it) {
      var basis = Object.keys(ex.basis).map(basisLabel);
      return '<button type="button" class="lib-item" data-id="' + esc(it.category + ':' + it.id) + '">' +
        '<div class="lib-item-top">' + badgeFor(it) +
        '<span class="lib-badge">' + esc(CATEGORY_LABELS[it.category] || it.category) + '</span>' +
        (it.candidate_identity ? '<span class="lib-badge is-plan">候选身份</span>' : '') +
        (basis.length ? '<span class="lib-badge">' + esc(basis.join(' / ')) + '</span>' : '') +
        '</div><h4>' + esc(it.title) + '</h4>' +
        (it.subtitle ? '<p class="lib-sub">' + esc(it.subtitle) + '</p>' : '') +
        (it.summary ? '<p class="lib-summary">' + esc(it.summary) + '</p>' : '') +
        '<div class="lib-meta">' + esc([it.source_id, it.dataset_id, it.authorization_status, it.verification_status].filter(Boolean).join(' · ')) + '</div>' +
        '</button>';
    }).join('') + (matched.length > 120 ? '<div class="lib-match-note">仅显示前 120 条，请继续输入关键词或筛选收窄范围。</div>' : '');

    Array.prototype.forEach.call($('lib-results').querySelectorAll('.lib-item'), function (btn) {
      btn.addEventListener('click', function () {
        var key = btn.getAttribute('data-id');
        var item = state.index.items.find(function (x) { return (x.category + ':' + x.id) === key; });
        if (item) openDetail(item);
      });
    });
  }

  function kv(label, value) {
    return '<dt>' + esc(label) + '</dt><dd>' + esc(value || '—') + '</dd>';
  }

  function openDetail(it) {
    $('lib-detail-id').textContent = CATEGORY_LABELS[it.category] || it.category;
    $('lib-detail-title').textContent = it.title;
    $('lib-detail-body').innerHTML =
      '<p class="lib-summary-full">' + esc(it.summary || '') + '</p>' +
      '<dl class="lib-kv">' +
      kv('条目 ID', it.id) +
      kv('分类', CATEGORY_LABELS[it.category] || it.category) +
      kv('副标题', it.subtitle) +
      kv('来源 ID', it.source_id) +
      kv('数据集 ID', it.dataset_id) +
      kv('复用级别', it.reuse_class) +
      kv('授权状态', it.authorization_status) +
      kv('核验状态', it.verification_status) +
      kv('匹配依据', (it.match_basis || []).join(' · ')) +
      kv('候选身份', it.candidate_identity ? '是（外部历史人物，须人工复核）' : '否') +
      '</dl>' +
      (it.synthetic ? '<div class="lib-warn">虚构结构样本：synthetic / fictional，仅用于字段与流程测试，绝不代表真实人物、家谱、迁徙或 DNA 记录。</div>' : '') +
      (it.candidate_identity ? '<div class="lib-warn">候选身份：外部来源记录须经人工复核，不能据此认定身份或亲属关系。</div>' : '') +
      '<div class="lib-detail-actions"><a class="btn btn-primary btn-sm" href="' + esc(it.url) + '" target="_blank" rel="noopener noreferrer">查看原始页面 / 条目 ↗</a>' +
      '<button type="button" class="btn btn-ghost btn-sm" id="lib-detail-close-btn">关闭</button></div>';
    $('lib-detail-backdrop').classList.add('is-open');
    $('lib-detail-close-btn').addEventListener('click', closeDetail);
  }

  function closeDetail() { $('lib-detail-backdrop').classList.remove('is-open'); }

  // Prompt 11: real-index-derived discovery entry points and ?q= deep link support.
  function renderDiscovery(d) {
    if (!d || !$('lib-discovery')) return;
    $('lib-domain-links').innerHTML = (d.content_domains || []).map(function (dom) {
      return '<a class="lib-discovery-link" href="' + esc(dom.url) + '">' +
        esc(dom.label) + ' <b>' + esc(dom.count) + '</b></a>';
    }).join('');
    $('lib-suggested-queries').innerHTML = (d.suggested_queries || []).map(function (s) {
      return '<button type="button" class="lib-suggest" data-q="' + esc(s.query) + '">' +
        esc(s.query) + '</button>';
    }).join('');
    Array.prototype.forEach.call($('lib-suggested-queries').querySelectorAll('.lib-suggest'), function (btn) {
      btn.addEventListener('click', function () {
        state.query = btn.getAttribute('data-q');
        $('lib-search').value = state.query;
        renderResults();
      });
    });
  }

  // Prompt 10: source operations & ingestion readiness panel (data-driven, honest 0).
  var rcState = { gate: '', priority: '' };
  var RC_STAT_LABELS = [
    ['sources', '登记来源'],
    ['datasets', '数据集清单'],
    ['keyless_open_candidates', '无密钥开放候选'],
    ['rights_verified_sources', '许可核实来源'],
    ['ingested_sources', '已接入来源'],
    ['real_external_dataset_records', '已接入外部记录']
  ];

  function renderReadiness(rep) {
    if (!rep || !$('rc-stats')) return;
    var c = rep.counts || {};
    $('rc-stats').innerHTML = RC_STAT_LABELS.map(function (pair) {
      var val = c[pair[0]];
      var zero = val === 0;
      return '<div class="lib-stat' + (zero ? ' is-zero' : '') + '"><b>' + esc(val) + '</b><span>' + esc(pair[1]) + '</span></div>';
    }).join('');
    $('rc-honesty').textContent = '统计口径：' + ((rep.honesty_notes && rep.honesty_notes[0]) || '由 registry 真实字段复算');
    $('rc-steps').innerHTML = (rep.compliance_steps || []).map(function (s) {
      return '<li>' + esc(s) + '</li>';
    }).join('');
    populateSelect('rc-filter-gate', rep.readiness_gates || [], '全部接入门禁');
    populateSelect('rc-filter-priority', rep.ingestion_priorities || [], '全部优先级');
    rcRenderSources(rep);
    ['rc-filter-gate', 'rc-filter-priority'].forEach(function (id) {
      $(id).addEventListener('change', function () {
        rcState.gate = $('rc-filter-gate').value;
        rcState.priority = $('rc-filter-priority').value;
        rcRenderSources(rep);
      });
    });
    $('rc-reset').addEventListener('click', function () {
      rcState.gate = ''; rcState.priority = '';
      $('rc-filter-gate').value = ''; $('rc-filter-priority').value = '';
      rcRenderSources(rep);
    });
  }

  function rcRenderSources(rep) {
    var rows = (rep.sources || []).filter(function (s) {
      if (rcState.gate && s.readiness_gate !== rcState.gate) return false;
      if (rcState.priority && s.ingestion_priority !== rcState.priority) return false;
      return true;
    });
    var byGate = rep.counts && rep.counts.by_readiness_gate || {};
    $('rc-summary').innerHTML = '<b>门禁分布</b>：' +
      (rep.readiness_gates || []).map(function (g) {
        return esc(rep.readiness_gate_labels[g] || g) + ' ' + (byGate[g] || 0);
      }).join(' · ') + '；当前筛选 ' + rows.length + ' / ' + (rep.sources || []).length + ' 个来源，全部 real_records_ingested=0。';
    $('rc-sources').innerHTML = rows.map(function (s) {
      return '<div class="lib-item">' +
        '<div class="lib-item-top">' +
        '<span class="lib-badge is-plan">' + esc(s.ingestion_priority) + '</span>' +
        '<span class="lib-badge">' + esc(s.operational_status) + '</span>' +
        '<span class="lib-badge">' + esc(s.readiness_gate) + '</span>' +
        '</div><h4>' + esc(s.source_id) + ' · ' + esc(s.source_name) + '</h4>' +
        '<p class="lib-sub">' + esc(s.reuse_class) + ' · ' + esc(s.license) + ' · ' + esc(s.authentication) + '</p>' +
        '<p class="lib-summary">' + esc(s.gate_reason) + ' ' + esc(s.ingestion_prerequisites || '') + '</p>' +
        '<div class="lib-meta">' + esc(s.readiness_gate_label) + ' · 可离线接入：否 · 已接入真实记录：0</div>' +
        '</div>';
    }).join('') || '<div class="lib-empty"><h4>没有匹配的来源</h4><p>可放宽门禁或优先级筛选。</p></div>';
  }

  function init() {
    Promise.all([
      fetch('data/research-index.json').then(function (r) { if (!r.ok) throw new Error('index'); return r.json(); }),
      fetch('data/research-stats.json').then(function (r) { if (!r.ok) throw new Error('stats'); return r.json(); }),
      fetch('data/data-center-readiness.json').then(function (r) { if (!r.ok) throw new Error('readiness'); return r.json(); }),
      fetch('data/search-discovery.json').then(function (r) { if (!r.ok) throw new Error('discovery'); return r.json(); })
    ]).then(function (res) {
      state.index = res[0];
      state.stats = res[1];
      renderStats(state.stats);
      renderChips();
      populateFilters();
      // ?q= deep link from schema.org SearchAction (Prompt 11)
      var q = new URLSearchParams(window.location.search).get('q');
      if (q) { state.query = q; $('lib-search').value = q; }
      renderResults();
      renderReadiness(res[2]);
      renderDiscovery(res[3]);
      $('lib-search').addEventListener('input', function (e) { state.query = e.target.value; renderResults(); });
      ['lib-filter-auth', 'lib-filter-ver', 'lib-filter-src', 'lib-show-synthetic'].forEach(function (id) {
        $(id).addEventListener('change', renderResults);
      });
      $('lib-reset').addEventListener('click', function () {
        state.query = ''; state.category = 'all';
        $('lib-search').value = '';
        $('lib-filter-auth').value = ''; $('lib-filter-ver').value = ''; $('lib-filter-src').value = '';
        $('lib-show-synthetic').checked = false;
        renderChips(); renderResults();
      });
      $('lib-detail-close').addEventListener('click', closeDetail);
      $('lib-detail-backdrop').addEventListener('click', function (e) {
        if (e.target === $('lib-detail-backdrop')) closeDetail();
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDetail(); });
    }).catch(function () {
      $('lib-results').innerHTML = '<div class="lib-empty"><h4>静态索引暂未载入</h4><p>请通过 GitHub Pages 或本地静态服务器访问本页（file:// 直接打开可能限制 fetch）。</p></div>';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
