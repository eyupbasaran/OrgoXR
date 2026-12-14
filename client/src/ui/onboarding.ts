// First-run hints on the desktop (FR-I08; docs/build/05-interaction-and-ui.md §6): a small card lists what can be
// done here, and each hint is ticked off and goes once the student has done it, remembered in the browser, so it does
// not come back. When all are done the card goes for good. The headset's ghost hands are not built.
const KEY = 'orgoxr-hints-done';

export type Hint = 'orbit' | 'zoom' | 'scrub' | 'view' | 'exercise';
const TEXT: Record<Hint, string> = {
  orbit: 'Drag to look around the molecule',
  zoom: 'Scroll to come closer',
  scrub: 'Press the energy profile to move along the reaction',
  view: 'View, on the panel, shows hydrogens, labels, charges and more',
  exercise: 'Exercise, on the panel, to try it yourself',
};

export class Onboarding {
  private readonly done: Set<Hint>;
  private readonly card: HTMLElement | null = null;
  private readonly items = new Map<Hint, HTMLElement>();

  constructor(hints: Hint[]) {
    this.done = new Set(JSON.parse(localStorage.getItem(KEY) ?? '[]') as Hint[]);
    const left = hints.filter((hint) => !this.done.has(hint));
    if (!left.length) return;
    this.card = document.createElement('aside');
    this.card.className = 'hints';
    this.card.setAttribute('aria-label', 'Getting started');
    const list = document.createElement('ul');
    for (const hint of left) {
      const item = document.createElement('li');
      item.textContent = TEXT[hint];
      list.append(item);
      this.items.set(hint, item);
    }
    const close = document.createElement('button');
    close.textContent = 'Got it';
    close.addEventListener('click', () => left.forEach((hint) => this.mark(hint)));
    this.card.append(list, close);
    document.body.append(this.card);
  }

  /** The student has done `hint`'s action: tick it off, and drop the card once every hint is. */
  mark(hint: Hint): void {
    if (this.done.has(hint) && !this.items.has(hint)) return;
    this.done.add(hint);
    localStorage.setItem(KEY, JSON.stringify([...this.done]));
    const item = this.items.get(hint);
    if (item) {
      item.classList.add('done');
      this.items.delete(hint);
      window.setTimeout(() => item.remove(), 900);
    }
    if (this.card && !this.items.size) {
      this.card.classList.add('gone');
      window.setTimeout(() => this.card?.remove(), 900);
    }
  }
}
