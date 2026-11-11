// The desktop controls over the 3D view: play, speed, a time slider, and the button that enters
// mixed reality where the browser supports it. Keys: space plays and pauses, the arrow keys step,
// 1–4 pick a speed.
import { SPEEDS, type Timeline } from '../lesson/timeline';

export class Overlay {
  private readonly play = document.querySelector<HTMLButtonElement>('#play')!;
  private readonly scrub = document.querySelector<HTMLInputElement>('#scrub')!;
  private readonly clock = document.querySelector<HTMLOutputElement>('#clock')!;
  private readonly speeds: HTMLButtonElement[] = [];
  private dragging = false;
  private shown = '';

  constructor(private readonly timeline: Timeline, title: string, subtitle: string) {
    document.querySelector('#lesson-title')!.textContent = title;
    document.querySelector('#lesson-subtitle')!.textContent = subtitle;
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

  /** Links to every lesson in lessons/index.json, written by `npm run lessons`; none when there is only one. */
  async listLessons(current: string): Promise<void> {
    const nav = document.querySelector<HTMLElement>('#lessons')!;
    const response = await fetch('lessons/index.json').catch(() => undefined);
    if (!response?.ok) return;
    const lessons: { id: string; title: string }[] = await response.json();
    if (lessons.length < 2) return;
    for (const { id, title } of lessons) {
      const link = document.createElement('a');
      link.href = `?lesson=${encodeURIComponent(id)}`;
      link.textContent = title.split(':')[0]; // "E2: (S)-2-bromobutane + ethoxide" -> "E2"
      link.title = title;
      if (id === current) link.setAttribute('aria-current', 'page');
      nav.append(link);
    }
    nav.hidden = false;
  }

  offerXR(enter: () => void): void {
    const button = document.querySelector<HTMLButtonElement>('#enter-xr')!;
    button.hidden = false;
    button.addEventListener('click', enter);
    document.querySelector('#xr-note')!.textContent = '';
  }

  update(): void {
    const { timeline } = this;
    if (!this.dragging) this.scrub.value = String(Math.round((timeline.time / timeline.duration) * 1000));
    const state = `${timeline.playing}/${timeline.speed}/${timeline.time.toFixed(2)}`;
    if (state === this.shown) return;
    this.shown = state;
    this.play.textContent = timeline.playing ? 'Pause' : 'Play';
    this.clock.value = `${timeline.time.toFixed(2)} s`;
    this.speeds.forEach((button, k) => button.classList.toggle('active', SPEEDS[k] === timeline.speed));
  }

  private key(event: KeyboardEvent): void {
    const { timeline } = this;
    if (event.code === 'Space') {
      timeline.playing = !timeline.playing;
      event.preventDefault();
    } else if (event.code === 'ArrowRight' || event.code === 'ArrowLeft') {
      timeline.playing = false;
      const frame = Math.round(timeline.frameAt(timeline.time)) + (event.code === 'ArrowRight' ? 1 : -1);
      timeline.seek(timeline.timeOf(Math.min(Math.max(frame, 0), timeline.step.frames - 1)));
    } else if (/^Digit[1-4]$/.test(event.code)) {
      timeline.speed = SPEEDS[Number(event.code.slice(-1)) - 1];
    }
  }
}
