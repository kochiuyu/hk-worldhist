// Keep the captions, credits and lesson links in one place in the static HTML.
export function setupPhotos(root: HTMLElement) {
  const dialog = root.querySelector<HTMLDialogElement>('dialog')!;
  if (!dialog.showModal) return;
  const gallery = root.classList.contains('gallery');
  const prints = Array.from(root.querySelectorAll<HTMLElement>('.print'));
  const display = dialog.querySelector<HTMLElement>('.display')!;
  const back = dialog.querySelector<HTMLButtonElement>('[data-back]')!;
  const forward = dialog.querySelector<HTMLButtonElement>('[data-forward]')!;
  const position = dialog.querySelector<HTMLElement>('[data-position]')!;
  const prompt = dialog.querySelector<HTMLElement>('[data-prompt]')!;
  const examples = Array.from(root.querySelectorAll<HTMLAnchorElement>('[data-pair]'));
  const response = dialog.querySelector<HTMLDetailsElement>('.pair-answer');
  let sequence: HTMLElement[] = [];
  let current = 0;

  // A shared gallery URL can open the same photograph or pair in any language.
  function save(view: HTMLElement[]) {
    if (!gallery) return;
    const url = new URL(location.href);
    if (view.length) url.searchParams.set('view',view.map(p => p.dataset.id).join(','));
    else url.searchParams.delete('view');
    history.replaceState(history.state, '', url);
  }

  function render(view: HTMLElement[]) {
    const comparing = view.length === 2;
    back.hidden = forward.hidden = position.hidden = comparing || sequence.length < 2;
    position.textContent = (current + 1) + ' / ' + sequence.length;
    prompt.hidden = !comparing;
    const example = comparing && examples.find(a => view.every(item =>
      a.dataset.pair!.split(',').includes(item.dataset.id!)));
    prompt.textContent = example ? example.dataset.question! : prompt.dataset.default!;
    if (response) {
      response.hidden = !example;
      response.open = false;
      response.querySelector('div')!.textContent = example ? example.dataset.answer! : '';
    }
    display.replaceChildren(...view.map(item => {
      const copy = item.querySelector('.frame')!.cloneNode(true) as HTMLElement;
      const link = copy.querySelector('a')!;
      link.target = '_blank';
      link.rel = 'noopener';
      link.querySelector('span')!.textContent = display.dataset.open + ' ↗';
      const image = copy.querySelector('img')!;
      link.setAttribute('aria-label',display.dataset.open + ' · ' + image.alt);
      image.src = link.href;
      image.loading = 'eager';
      return copy;
    }));
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
    save(view);
  }
  dialog.addEventListener('close', () => {
    display.replaceChildren();
    save([]);
  });

  function show(print: HTMLElement) {
    sequence = prints.filter(item => !item.hidden);
    if (print.hidden) sequence = [print];
    current = sequence.indexOf(print);
    render([print]);
  }
  function move(step: number) {
    if (back.hidden) return;
    current = (current + step + sequence.length) % sequence.length;
    render([sequence[current]]);
  }
  prints.forEach(print => {
    print.querySelector<HTMLAnchorElement>('.inspect')!.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      show(print);
    });
  });
  back.onclick = () => move(-1);
  forward.onclick = () => move(1);
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') move(-1);
    if (event.key === 'ArrowRight') move(1);
  });
  if (!gallery) return;

  const tray = root.querySelector<HTMLElement>('.tray')!;
  const compare = tray.querySelector<HTMLButtonElement>('[data-compare]')!;
  const reset = tray.querySelector<HTMLButtonElement>('[data-reset]')!;
  const choices = prints.map(p => p.querySelector('input')!);
  function selected() {
    return prints.filter((_, i) => choices[i].checked);
  }
  function update() {
    const pair = selected();
    tray.hidden = !pair.length;
    compare.hidden = pair.length < 2;
    tray.querySelector('span')!.hidden = !compare.hidden;
    choices.forEach(box => box.disabled = !box.checked && pair.length === 2);
    tray.querySelector('.selected')!.replaceChildren(...pair.map(print => {
      const thumb = print.querySelector('img')!.cloneNode() as HTMLImageElement;
      thumb.title = thumb.alt;
      return thumb;
    }));
  }
  choices.forEach(box => {
    box.parentElement!.hidden = false;
    box.addEventListener('change',update);
  });
  compare.onclick = () => render(selected());
  reset.onclick = () => {
    const previous = selected().find(p => !p.hidden);
    choices.forEach(box => box.checked = false);
    update();
    previous?.querySelector('input')?.focus({ preventScroll:true });
  };
  const photosById = new Map(prints.map(print => [print.dataset.id, print]));
  function lookup(ids: string) {
    const requested = [...new Set(ids.split(','))];
    if (requested.length > 2) return [];
    return requested.map(id => photosById.get(id)).filter((p): p is HTMLElement => !!p);
  }

  root.querySelector<HTMLElement>('.examples')!.hidden = false;
  examples.forEach(a => a.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const view = lookup(a.dataset.pair!);
    if (view.length === 2) render(view);
  }));

  function restore() {
    const view = lookup(new URLSearchParams(location.search).get('view') ?? '');
    if (view.length === 1) show(view[0]);
    if (view.length === 2) render(view);
    update();
  }
  restore();
  window.addEventListener('pageshow',update);
}
