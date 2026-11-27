/* ==========================================================================
   Advanced Algorithmic Patterns — Interactive Monograph Script
   1. Theme-aware Light/Dark SVG figure and chapter-plate switching.
   2. Material Design multi-language tabbed code cards (Kotlin, Java, C++,
      Python, Rust (Idiomatic), Rust (LeetCode), All) with language memory.
   3. Domain-accurate Material Design SVG icons on chapter h2 headings.
   4. MathJax re-typeset guard.
   ========================================================================== */
(function () {
  'use strict';

  var DARK_THEMES = ['coal', 'navy', 'ayu'];
  var STORAGE_KEY = 'aap_preferred_lang';

  function isDark() {
    var classes = document.documentElement.classList;
    return DARK_THEMES.some(function (name) { return classes.contains(name); });
  }

  function isPrintPage() {
    return /print\.html$/i.test(window.location.pathname) ||
      (window.matchMedia && window.matchMedia('print').matches);
  }

  function swapAssetVariant(img, folder, forceDark) {
    var current = img.getAttribute('src');
    if (!current || current.indexOf(folder + '/') === -1) return;
    var light = current.replace(folder + '/dark/', folder + '/');
    var wanted = forceDark ? light.replace(folder + '/', folder + '/dark/') : light;
    if (wanted !== current) img.setAttribute('src', wanted);
  }

  function applyFigures(forceLight) {
    var dark = !forceLight && !isPrintPage() && isDark();
    document.querySelectorAll('img[src*="figures/"]').forEach(function (img) {
      swapAssetVariant(img, 'figures', dark);
    });
    document.querySelectorAll('img[src*="art/"]').forEach(function (img) {
      var src = img.getAttribute('src') || '';
      if (src.indexOf('plate') === -1 && src.indexOf('cover.svg') === -1) return;
      swapAssetVariant(img, 'art', dark);
    });
  }

  /* ---- Language Tab Classification ---- */
  function classifyPre(pre) {
    var code = pre.querySelector('code');
    if (!code) return { key: 'text', label: 'Text', chip: 'all' };
    var cls = code.className || '';
    var m = cls.match(/language-([\w+-]+)/);
    var raw = m ? m[1].toLowerCase() : 'text';
    var firstLine = (code.textContent || '').trim().split('\n')[0] || '';

    if (raw === 'kotlin' || raw === 'kt') return { key: 'kotlin', label: 'Kotlin', chip: 'kotlin' };
    if (raw === 'java') return { key: 'java', label: 'Java', chip: 'java' };
    if (raw === 'cpp' || raw === 'c++' || raw === 'cc') return { key: 'cpp', label: 'C++', chip: 'cpp' };
    if (raw === 'python' || raw === 'py') return { key: 'python', label: 'Python', chip: 'python' };
    if (raw === 'rust' || raw === 'rs') {
      if (/idiomatic|arena|simplified/i.test(firstLine)) {
        return { key: 'rust-idiomatic', label: 'Rust (Idiomatic)', chip: 'rust-id' };
      }
      if (/leetcode|rc<refcell|box<listnode/i.test(firstLine)) {
        return { key: 'rust-leetcode', label: 'Rust (LeetCode)', chip: 'rust' };
      }
      return { key: 'rust', label: 'Rust', chip: 'rust-id' };
    }
    return { key: raw, label: raw.toUpperCase(), chip: 'all' };
  }

  function isCodePre(el) {
    return el && el.tagName === 'PRE' && el.querySelector('code');
  }

  function copyText(text, btn) {
    if (!navigator.clipboard) return;
    navigator.clipboard.writeText(text).then(function () {
      var prev = btn.textContent;
      btn.textContent = 'Copied';
      setTimeout(function () { btn.textContent = prev; }, 1200);
    });
  }

  function buildMaterialTabs(run) {
    var parent = run[0].parentNode;
    var items = run.map(function (pre) {
      return { pre: pre, meta: classifyPre(pre) };
    });

    // If two plain rust blocks appear without explicit tags, label first Idiomatic and second LeetCode
    var rustItems = items.filter(function (it) { return it.meta.key === 'rust'; });
    if (rustItems.length === 2) {
      rustItems[0].meta = { key: 'rust-idiomatic', label: 'Rust (Idiomatic)', chip: 'rust-id' };
      rustItems[1].meta = { key: 'rust-leetcode', label: 'Rust (LeetCode)', chip: 'rust' };
    }

    var card = document.createElement('div');
    card.className = 'md-code-tabs';

    var bar = document.createElement('div');
    bar.className = 'md-code-tabs-bar';
    bar.setAttribute('role', 'tablist');

    var panels = [];
    var buttons = [];

    function activate(targetKey, savePref) {
      buttons.forEach(function (b) {
        var active = b.getAttribute('data-lang') === targetKey;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', active ? 'true' : 'false');
      });
      panels.forEach(function (p) {
        var show = targetKey === 'all' || p.getAttribute('data-lang') === targetKey;
        p.classList.toggle('active', show);
      });
      if (savePref && targetKey !== 'all') {
        try { localStorage.setItem(STORAGE_KEY, targetKey); } catch (_) {}
      }
    }

    items.forEach(function (it, idx) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'md-code-tab';
      btn.setAttribute('role', 'tab');
      btn.setAttribute('data-lang', it.meta.key);
      btn.innerHTML = '<span class="md-lang-chip ' + it.meta.chip + '">' + it.meta.label + '</span>';
      btn.addEventListener('click', function () { activate(it.meta.key, true); });
      buttons.push(btn);
      bar.appendChild(btn);

      var panel = document.createElement('div');
      panel.className = 'md-code-panel';
      panel.setAttribute('data-lang', it.meta.key);
      panels.push(panel);
    });

    var allBtn = document.createElement('button');
    allBtn.type = 'button';
    allBtn.className = 'md-code-tab';
    allBtn.setAttribute('role', 'tab');
    allBtn.setAttribute('data-lang', 'all');
    allBtn.innerHTML = '<span class="md-lang-chip all">All</span>';
    allBtn.addEventListener('click', function () { activate('all', false); });
    buttons.push(allBtn);
    bar.appendChild(allBtn);

    var spacer = document.createElement('span');
    spacer.className = 'md-code-tabs-spacer';
    bar.appendChild(spacer);

    var copyBtn = document.createElement('button');
    copyBtn.type = 'button';
    copyBtn.className = 'md-copy-btn';
    copyBtn.textContent = 'Copy';
    copyBtn.addEventListener('click', function () {
      var activePanels = panels.filter(function (p) { return p.classList.contains('active'); });
      var text = activePanels.map(function (p) { return p.innerText; }).join('\n\n');
      copyText(text, copyBtn);
    });
    bar.appendChild(copyBtn);

    card.appendChild(bar);
    parent.replaceChild(card, run[0]);

    items.forEach(function (it, idx) {
      panels[idx].appendChild(it.pre);
      card.appendChild(panels[idx]);
    });

    // Pick initial tab from saved preference or first tab
    var pref = null;
    try { pref = localStorage.getItem(STORAGE_KEY); } catch (_) {}
    var keys = items.map(function (it) { return it.meta.key; });
    var initial = keys[0];
    if (pref && keys.indexOf(pref) !== -1) {
      initial = pref;
    } else if (pref === 'rust-idiomatic' && keys.indexOf('rust') !== -1) {
      initial = 'rust';
    }
    activate(initial, false);
  }

  function initMaterialCodeTabs() {
    var main = document.querySelector('.content main');
    if (!main) return;
    var pres = Array.prototype.slice.call(main.querySelectorAll('pre'));
    var i = 0;
    while (i < pres.length) {
      if (!isCodePre(pres[i])) { i++; continue; }
      var run = [pres[i]];
      var next = pres[i].nextElementSibling;
      while (isCodePre(next)) {
        run.push(next);
        next = next.nextElementSibling;
      }
      var hasNamedLang = run.some(function (p) { return classifyPre(p).key !== 'text'; });
      if (run.length >= 2 && hasNamedLang) {
        buildMaterialTabs(run);
      }
      i += run.length;
    }
  }

  /* ---- Material Design Section Icons ---- */
  var ALGO_ICONS = {
    problem: '<path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/>',
    intuition: '<path d="M9 21c0 .55.45 1 1 1h4c.55 0 1-.45 1-1v-1H9v1zm3-19C8.14 2 5 5.14 5 9c0 2.38 1.19 4.47 3 5.74V17c0 .55.45 1 1 1h6c.55 0 1-.45 1-1v-2.26c1.81-1.27 3-3.36 3-5.74 0-3.86-3.14-7-7-7z"/>',
    code: '<path d="M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"/>',
    trace: '<path d="M3 13h2v-2H3v2zm0 4h2v-2H3v2zm0-8h2V7H3v2zm4 4h14v-2H7v2zm0 4h14v-2H7v2zM7 7v2h14V7H7z"/>',
    complexity: '<path d="M20.38 8.57l-1.23 1.85a8 8 0 0 1-.22 7.58H5.07A8 8 0 0 1 15.58 6.85l1.85-1.23A10 10 0 0 0 3.35 19a2 2 0 0 0 1.72 1h13.85a2 2 0 0 0 1.74-1 10 10 0 0 0-.27-10.44zm-9.79 6.84a2 2 0 0 0 2.83 0l5.66-8.49-8.49 5.66a2 2 0 0 0 0 2.83z"/>',
    variants: '<path d="M14 4l2.29 2.29-2.88 2.88 1.42 1.42 2.88-2.88L20 10V4h-6zm-4 0H4v6l2.29-2.29 4.71 4.7V20h2v-8.41l-5.29-5.3L10 4z"/>',
    layers: '<path d="M11.99 18.54l-7.37-5.73L3 14.07l9 7 9-7-1.63-1.27-7.38 5.74zM12 16l7.36-5.73L21 9l-9-7-9 7 1.63 1.27L12 16z"/>'
  };

  function pickAlgoIcon(text) {
    var t = (text || '').toLowerCase();
    if (/problem|specification|example|constraint/.test(t)) return ALGO_ICONS.problem;
    if (/intuition|invariant|theorem|proof|pattern|formulation/.test(t)) return ALGO_ICONS.intuition;
    if (/approach|implementation|algorithm|solution|code/.test(t)) return ALGO_ICONS.code;
    if (/dry run|trace|execution|walkthrough/.test(t)) return ALGO_ICONS.trace;
    if (/complex|bound|analysis|asymptotic/.test(t)) return ALGO_ICONS.complexity;
    if (/variant|follow|extension|related/.test(t)) return ALGO_ICONS.variants;
    return ALGO_ICONS.layers;
  }

  function initMaterialSectionIcons() {
    var path = window.location.pathname || '';
    if (/\/(toc|cover)\.html$/.test(path)) return;
    var main = document.querySelector('.content main');
    if (!main) return;
    main.querySelectorAll('h2').forEach(function (h) {
      if (h.querySelector('.md-sec-icon')) return;
      var span = document.createElement('span');
      span.className = 'md-sec-icon';
      span.setAttribute('aria-hidden', 'true');
      span.innerHTML = '<svg viewBox="0 0 24 24">' + pickAlgoIcon(h.textContent) + '</svg>';
      h.insertBefore(span, h.firstChild);
    });
  }

  function normalizeSmartQuotesInMath(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false);
    var node;
    while ((node = walker.nextNode())) {
      if (!node.nodeValue || node.nodeValue.indexOf('$') === -1) continue;
      if (node.parentElement && node.parentElement.closest('pre, code, script, style')) continue;
      var fixed = node.nodeValue.replace(/\$([^$]+)\$/g, function (m) {
        return m.replace(/\u2019/g, "'").replace(/\u2018/g, "'").replace(/\u2212/g, "-");
      });
      if (fixed !== node.nodeValue) node.nodeValue = fixed;
    }
  }

  function repairMarkdownMath(root) {
    // 1. Repair Markdown <em>...</em> caused by underscores or asterisks inside $...$ / $$...$$
    // 2. Repair Markdown eating \\ inside \begin{cases}, \begin{aligned}, \substack
    root.querySelectorAll('p, li, td, th, blockquote, .callout').forEach(function (el) {
      if (el.closest('pre, code')) return;
      var html = el.innerHTML;
      if (html.indexOf('$') === -1) return;
      // Fix cross-math <em> caused by two $x^*$ on the same line: $b^<em>$ ... $b^</em>$
      var updated = html
        .replace(/\^<em>/g, '^{\\star}')
        .replace(/\^<\/em>/g, '^{\\star}')
        .replace(/(\$\$[\s\S]*?\$\$|\$[^$\n]+?\$)/g, function (seg) {
          return seg
            .replace(/<em>([\s\S]*?)<\/em>/g, '_$1_')
            .replace(/\\\[(\d+(?:mm|pt|em|px))\]/g, '\\\\[$1]')
            .replace(/\\begin\{(cases|aligned|pmatrix|bmatrix|array|matrix)\}([\s\S]*?)\\end\{\1\}/g, function (env) {
              return env.replace(/(^|[^\\])\\\s*\n/g, '$1\\\\\n');
            });
        });
      if (updated !== html) el.innerHTML = updated;
    });
  }

  function renderMath(attemptsLeft) {
    var main = document.querySelector('.content main');
    if (!main) return;
    repairMarkdownMath(main);
    normalizeSmartQuotesInMath(main);
    if (typeof window.renderMathInElement === 'function') {
      window.renderMathInElement(main, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false },
          { left: '\\[', right: '\\]', display: true },
          { left: '\\(', right: '\\)', display: false }
        ],
        throwOnError: false,
        ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
      });
      return;
    }
    if (attemptsLeft > 0) {
      setTimeout(function () { renderMath(attemptsLeft - 1); }, 150);
    }
  }

  function initAll() {
    initMaterialSectionIcons();
    initMaterialCodeTabs();
    applyFigures(false);
    renderMath(30);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }
  window.addEventListener('load', function () { renderMath(20); });

  new MutationObserver(function () { applyFigures(false); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  window.addEventListener('beforeprint', function () { applyFigures(true); });
  window.addEventListener('afterprint', function () { applyFigures(false); });
})();
