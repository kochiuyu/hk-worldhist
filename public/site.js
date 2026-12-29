(function () {
  const STORAGE_KEY = 'hk-worldhist-locale';

  const toggle = document.querySelector('.menu-toggle');
  if (toggle) {
    const header = toggle.closest('.masthead');
    toggle.hidden = false;
    function setMenu(open) {
      header.classList.toggle('menu-open', open);
      toggle.setAttribute('aria-expanded', String(open));
    }
    header.classList.add('has-toggle');
    toggle.addEventListener('click', function () {
      const opening = !header.classList.contains('menu-open');
      setMenu(opening);
      if (opening) header.querySelector('.nav-inner a').focus({ preventScroll: true });
    });
    const menus = [...header.querySelectorAll('details')];
    function closeOthers(except) {
      menus.forEach(menu => { if (menu !== except) menu.open = false; });
    }
    menus.forEach(menu => menu.addEventListener('toggle', () => {
      if (menu.open) closeOthers(menu);
    }));
    function dismiss(event) {
      if (!header.contains(event.target)) {
        closeOthers();
        setMenu(false);
      } else closeOthers(event.target.closest('details'));
    }
    document.addEventListener('click', dismiss);
    document.addEventListener('focusin', dismiss);
    header.addEventListener('keydown', function (event) {
      if (event.key !== 'Escape') return;
      const open = menus.find(menu => menu.open);
      if (open) {
        open.open = false;
        open.querySelector('summary').focus();
      } else if (header.classList.contains('menu-open')) {
        setMenu(false);
        toggle.focus();
      }
    });
  }

  function saveLocale(locale) {
    try { localStorage.setItem(STORAGE_KEY, locale); } catch (e) {}
  }

  document.querySelectorAll('.lang-switch a[data-locale]').forEach(function (link) {
    link.addEventListener('click', function () {
      link.hash = location.hash;
      if (document.querySelector('[data-filter-root], #library-filter')) link.search = location.search;
      saveLocale(link.getAttribute('data-locale') || 'en');
    });
  });

  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    const path = location.pathname.replace(/\/+$/, '') || '/';
    const base = new URL('.', document.currentScript.src).pathname.replace(/\/$/, '');
    if (stored && path === base) {
      if (stored === 'zh-HK') location.replace(base + '/zh-hk/' + location.hash);
      if (stored === 'zh-CN') location.replace(base + '/zh-cn/' + location.hash);
    }
  } catch (e) {}

  const LESSON_KEY = 'hk-worldhist-last-lesson';
  const lesson = document.querySelector('[data-lesson]');
  if (lesson) {
    function rememberLesson() {
      const hash = location.hash.slice(1);
      const target = hash && document.getElementById(hash);
      const section = target && lesson.contains(target) ? '#' + hash : '';
      try { localStorage.setItem(LESSON_KEY, lesson.dataset.lesson + section); } catch {}
    }
    rememberLesson();
    window.addEventListener('hashchange', rememberLesson);
    window.addEventListener('pageshow', (event) => { if (event.persisted) rememberLesson(); });
  }
  const resume = document.querySelector('[data-resume]');
  if (resume) {
    function updateResume() {
      let saved;
      try { saved = localStorage.getItem(LESSON_KEY); } catch {}
      const [topic, section] = (saved || '').split('#');
      resume.hidden = true;
      resume.querySelectorAll('a').forEach((link) => {
        link.hidden = link.dataset.topic !== topic;
        if (link.hidden) return;
        link.hash = section || '';
        resume.hidden = false;
      });
    }
    updateResume();
    window.addEventListener('pageshow', updateResume);
    window.addEventListener('storage', updateResume);
    resume.querySelector('button').addEventListener('click', () => {
      try { localStorage.removeItem(LESSON_KEY); } catch {}
      resume.hidden = true;
      document.querySelector('h1')?.focus({ preventScroll: true });
    });
  }

  let collapsed = [];
  window.addEventListener('beforeprint', () => {
    collapsed = Array.from(document.querySelectorAll('details[data-print-expand]:not([open])'));
    collapsed.forEach((details) => { details.open = true; });
  });
  window.addEventListener('afterprint', () => {
    collapsed.forEach((details) => { details.open = false; });
  });

  document.querySelectorAll('[data-print]').forEach(function (btn) {
    btn.addEventListener('click', function () { window.print(); });
  });

  function normalizeSearch(text) {
    return text.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f’'‘]/g, '').replace(/[-–—]/g, ' ');
  }

  document.querySelectorAll('[data-filter-root]').forEach((root) => {
    const form = root.querySelector('.filters');
    const fields = Array.from(form.querySelectorAll('[data-filter]'));
    const clear = form.querySelector('[data-clear-filters]');
    const toggle = form.querySelector('[data-recall]');
    const hideLabel = toggle?.textContent;
    const grade = form.querySelector('[data-filter="grade"]');
    const topic = form.querySelector('[data-filter="topic"]');
    const level = form.querySelector('#timeline-level');
    const entries = Array.from(root.querySelectorAll('[data-item]'), (item) => {
      const answer = item.querySelector('[data-memory]');
      const search = normalizeSearch(item.dataset.search || '');
      if (!answer) return { item, search };
      const reveal = document.createElement('button');
      reveal.type = 'button';
      reveal.className = 'secondary no-print';
      reveal.setAttribute('data-reveal-memory', '');
      reveal.setAttribute('aria-controls', answer.id);
      reveal.textContent = toggle.dataset.reveal;
      reveal.hidden = true;
      answer.before(reveal);
      reveal.addEventListener('click', () => {
        answer.hidden = false;
        reveal.hidden = true;
        answer.tabIndex = -1;
        answer.focus({ preventScroll: true });
      });
      return { item, answer, reveal, search };
    });
    const expand = form.querySelector('[data-expand-timeline]');
    if (expand) {
      const label = expand.textContent;
      const panels = root.querySelectorAll('.timeline details');
      let open = false;
      expand.addEventListener('click', () => {
        open = !open;
        panels.forEach((panel) => { panel.open = open; });
        expand.textContent = open ? expand.dataset.compact : label;
      });
    }

    let practice = false;
    toggle?.addEventListener('click', () => {
      practice = !practice;
      toggle.textContent = practice ? toggle.dataset.show : hideLabel;
      entries.forEach(({ answer, reveal }) => {
        answer.hidden = practice;
        reveal.hidden = !practice;
      });
    });

    function apply(updateUrl) {
      for (const option of topic?.options ?? []) {
        option.hidden = grade && grade.value !== 'all' && option.dataset.grade && option.dataset.grade !== grade.value;
        if (option.hidden && option.selected) topic.value = 'all';
      }
      if (level) {
        const available = new Set();
        for (const {item} of entries) {
          if ((grade.value === 'all' || grade.value === item.dataset.grade) &&
              (topic.value === 'all' || topic.value === item.dataset.topic)) {
            available.add(item.dataset.level);
          }
        }
        for (const option of level.options) {
          option.disabled = option.value !== 'all' && !available.has(option.value);
          if (option.disabled && option.selected) level.value = 'all';
        }
      }
      const values = Object.fromEntries(fields.map((field) => [field.dataset.filter, field.value]));
      const terms = normalizeSearch(values.query || '').trim().split(/\s+/);
      let shown = 0;
      entries.forEach(({ item, search }) => {
        const match = (!values.grade || values.grade === 'all' || item.dataset.grade === values.grade)
          && (!values.topic || values.topic === 'all' || item.dataset.topic === values.topic)
          && (!values.level || values.level === 'all' || item.dataset.level === values.level)
          && terms.every((term) => search.includes(term));
        item.hidden = !match;
        if (match) shown++;
      });
      form.querySelector('[data-count]').textContent = String(shown);
      root.querySelector('[data-empty]').hidden = shown > 0;
      const filters = Object.entries(values).filter(([key, value]) => key === 'query' ? value.trim() : value !== 'all');
      clear.disabled = !filters.length;
      if (toggle) toggle.disabled = !shown;
      if (expand) expand.disabled = !shown;
      root.querySelectorAll('[data-set-group]').forEach((group) => {
        group.hidden = !group.querySelector('[data-item]:not([hidden])');
      });
      if (updateUrl) {
        const url = new URL(location.href);
        url.search = new URLSearchParams(filters).toString();
        url.hash = expand && !topic ? 'timeline' : '';
        history.replaceState(history.state, '', url);
      }
    }
    function restore() {
      const params = new URLSearchParams(location.search);
      fields.forEach((field) => {
        const value = params.get(field.dataset.filter) || '';
        if (field.type === 'search') field.value = value;
        else field.value = Array.from(field.options).some((option) => option.value === value) ? value : 'all';
      });
      apply(false);
    }

    form.addEventListener('submit', (event) => event.preventDefault());
    form.addEventListener('input', () => apply(true));
    clear.addEventListener('click', () => {
      form.reset();
      apply(true);
      fields[0].focus();
    });
    restore();
    form.hidden = false;
    window.addEventListener('popstate', restore);
  });
})();
