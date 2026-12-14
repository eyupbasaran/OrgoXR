// The desktop controls over the 3D view: play, speed, a time slider over the whole lesson, and the
// button that enters mixed reality where the browser supports it. Keys: space plays and pauses, the
// arrow keys step a frame (across steps), 1–4 pick a speed. A stereochemistry lesson does not play, so
// it has no controls. The lesson menu lists every lesson, grouped by module.
import { SPEEDS, type LessonTimeline } from '../lesson/timeline';

/** The menu's groups, in the order the course takes them, by the lesson's module (C1, S, R7a). */
const GROUPS: [string, (module: string) => boolean][] = [
  ['Conformations', (module) => module.startsWith('C')],
  ['Stereochemistry', (module) => module.startsWith('S')],
  ['Reactions', (module) => module.startsWith('R')],
  ['Practice (generated)', (module) => module === 'P'],
];

export class Overlay {
  private readonly play = document.querySelector<HTMLButtonElement>('#play')!;
  private readonly scrub = document.querySelector<HTMLInputElement>('#scrub')!;
  private readonly clock = document.querySelector<HTMLOutputElement>('#clock')!;
  private readonly speeds: HTMLButtonElement[] = [];
  private dragging = false;
  private steps: HTMLSelectElement | null = null; // the step menu, on a lesson of several steps
  private shown: [boolean, number, number] | null = null; // play state, speed and clock in hundredths, as last shown
  private scrubbed = -1;
  private stepShown = -1;

  constructor(private readonly timeline: LessonTimeline | null, title: string, subtitle: string) {
    document.querySelector('#lesson-title')!.textContent = title;
    document.querySelector('#lesson-subtitle')!.textContent = subtitle;
    if (!timeline) {
      document.querySelector<HTMLElement>('.controls')!.hidden = true;
      return;
    }
    this.play.addEventListener('click', () => (timeline.playing = !timeline.playing));
    const group = document.querySelector('#speeds')!;
    for (const speed of SPEEDS) {
      const button = document.createElement('button');
      button.textContent = `${speed}×`;
      button.addEventListener('click', () => (timeline.speed = speed));
      group.append(button);
      this.speeds.push(button);
    }
    this.scrub.addEventListener('input', () => {
      this.dragging = true;
      timeline.playing = false;
      timeline.seek((Number(this.scrub.value) / 1000) * timeline.duration);
    });
    this.scrub.addEventListener('change', () => (this.dragging = false));
    window.addEventListener('keydown', (event) => this.key(event));
  }

  /** A menu of every lesson in lessons/index.json, written by `npm run lessons`, grouped by module;
   * none when there is only one. Choosing one opens it. */
  async listLessons(current: string): Promise<void> {
    const nav = document.querySelector<HTMLElement>('#lessons')!;
    const response = await fetch('lessons/index.json').catch(() => undefined);
    if (!response?.ok) return;
    const lessons: { id: string; title: string; module?: string }[] = await response.json();
    if (lessons.length < 2) return;
    const menu = document.createElement('select');
    menu.setAttribute('aria-label', 'Lesson');
    for (const [name, test] of GROUPS) {
      const group = document.createElement('optgroup');
      group.label = name;
      for (const { id, title } of lessons.filter((lesson) => test(lesson.module ?? lesson.id.toUpperCase()))) {
        const option = new Option(title, id, false, id === current);
        group.append(option);
      }
      if (group.children.length) menu.append(group);
    }
    menu.addEventListener('change', () => (window.location.hash = menu.value)); // main reloads on the new hash
    nav.append(menu);
    nav.hidden = false;
  }

  /** A menu of the lesson's steps in the playback bar, when it has more than one (FR-U03): choosing one plays from its
   * start, and the menu follows playback. */
  listSteps(names: string[]): void {
    const { timeline } = this;
    if (!timeline || names.length < 2) return;
    const menu = document.createElement('select');
    menu.setAttribute('aria-label', 'Step');
    menu.className = 'steps';
    names.forEach((name, k) => {
      const option = new Option(`Step ${k + 1}/${names.length}`, String(k));
      option.title = name;
      menu.append(option);
    });
    menu.addEventListener('change', () => {
      timeline.seek(timeline.starts[Number(menu.value)]);
      timeline.playing = true;
      menu.blur(); // the keys go back to playback
    });
    menu.title = 'Play from a step';
    // previous and next step (FR-L08), beside the menu; [ and ] do the same
    const go = (by: number) => {
      const now = timeline.place(timeline.time).index;
      const next = Math.min(Math.max(now + by, 0), names.length - 1);
      timeline.seek(timeline.starts[next]);
      timeline.playing = true;
    };
    const button = (text: string, label: string, by: number) => {
      const item = document.createElement('button');
      item.textContent = text;
      item.className = 'step-nav';
      item.setAttribute('aria-label', label);
      item.title = label;
      item.addEventListener('click', () => go(by));
      return item;
    };
    this.scrub.before(button('‹', 'Previous step', -1), menu, button('›', 'Next step', 1));
    window.addEventListener('keydown', (event) => {
      if (event.code === 'BracketLeft') go(-1);
      else if (event.code === 'BracketRight') go(1);
    });
    this.steps = menu;
  }

  offerXR(enter: () => void): void {
    const button = document.querySelector<HTMLButtonElement>('#enter-xr')!;
    button.hidden = false;
    button.addEventListener('click', enter);
    document.querySelector('#xr-note')!.textContent = '';
  }

  update(): void {
    const { timeline } = this;
    if (!timeline) return;
    // the page is touched only when something it shows has changed
    const scrubbed = Math.round((timeline.time / timeline.duration) * 1000);
    if (!this.dragging && scrubbed !== this.scrubbed) {
      this.scrub.value = String(scrubbed);
      this.scrubbed = scrubbed;
    }
    if (this.steps && document.activeElement !== this.steps) {
      const index = timeline.place(timeline.time).index;
      if (index !== this.stepShown) {
        this.steps.value = String(index);
        this.stepShown = index;
      }
    }
    const clock = Math.round(timeline.time * 100);
    const shown = this.shown;
    if (shown && shown[0] === timeline.playing && shown[1] === timeline.speed && shown[2] === clock) return;
    this.shown = [timeline.playing, timeline.speed, clock];
    this.play.textContent = timeline.playing ? 'Pause' : 'Play';
    this.clock.value = `${timeline.time.toFixed(2)} s`;
    this.speeds.forEach((button, k) => button.classList.toggle('active', SPEEDS[k] === timeline.speed));
  }

  private key(event: KeyboardEvent): void {
    const { timeline } = this;
    if (!timeline) return;
    if (event.code === 'Space') {
      timeline.playing = !timeline.playing;
      event.preventDefault();
    } else if (event.code === 'ArrowRight' || event.code === 'ArrowLeft') {
      timeline.playing = false;
      timeline.nudge(event.code === 'ArrowRight' ? 1 : -1);
    } else if (/^Digit[1-4]$/.test(event.code)) {
      timeline.speed = SPEEDS[Number(event.code.slice(-1)) - 1];
    }
  }
}
