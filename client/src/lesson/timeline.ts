// Playback: one step's frames in time (`Timeline`), a whole lesson of steps with holds between them
// (`LessonTimeline`), and sampling between frames. Positions use uniform Catmull–Rom between stored
// frames, everything else is linear (docs/build/04-animation.md §2, "Client interpolation").
import type { Step } from './package';

export const SPEEDS = [0.25, 0.5, 1, 2];
const START_HOLD = 0.6; // s at 1×, on the reactant
const END_HOLD = 1.4; // s at 1×, on the product, before the loop starts again
export const INTERMEDIATE_HOLD = 1.5; // s at 1×, on each intermediate between two steps, its name shown (04-animation §3)

/** Where a lesson is at a moment: the step, the fractional frame within it, and whether playback holds on
 * the intermediate after that step (then the frame is the step's last). */
export interface Place {
  index: number;
  frame: number;
  hold: boolean;
}

/** Playback of a whole lesson: the reactant hold, each step in turn with a hold on every intermediate
 * between them, the product hold, then the loop. The steps share their coordinates: each starts on the
 * last frame of the one before. */
export class LessonTimeline {
  playing = true;
  speed = 0.5;
  /** Seconds into the loop at 1×: the start hold, the steps and their holds, then the end hold. */
  clock = 0;
  readonly steps: Timeline[];
  readonly starts: number[]; // path time where each step starts
  readonly duration: number; // the steps and the holds between them, s at 1×

  constructor(steps: Step[]) {
    this.steps = steps.map((step) => new Timeline(step));
    let time = 0;
    this.starts = this.steps.map((timeline, k) => {
      const start = time;
      time += timeline.duration + (k < steps.length - 1 ? INTERMEDIATE_HOLD : 0);
      return start;
    });
    this.duration = time;
  }

  get loop(): number {
    return START_HOLD + this.duration + END_HOLD;
  }

  /** Time along the lesson, 0..duration. */
  get time(): number {
    return Math.min(Math.max(this.clock - START_HOLD, 0), this.duration);
  }

  advance(seconds: number): void {
    if (this.playing) this.clock = (this.clock + seconds * this.speed) % this.loop;
  }

  seek(time: number): void {
    this.clock = START_HOLD + Math.min(Math.max(time, 0), this.duration);
  }

  /** The step, frame and hold shown at lesson time `time`. */
  place(time: number): Place {
    let index = this.starts.length - 1;
    while (index > 0 && time < this.starts[index]) index--;
    const timeline = this.steps[index];
    const local = time - this.starts[index];
    if (local > timeline.duration) return { index, frame: timeline.step.frames - 1, hold: true };
    return { index, frame: timeline.frameAt(local), hold: false };
  }

  /** The lesson time at which frame `frame` of step `index` is shown. */
  timeAt(index: number, frame: number): number {
    return this.starts[index] + this.steps[index].timeOf(frame);
  }

  /** One frame forwards or backwards, across the steps: a step's last frame is the next one's first. */
  nudge(direction: 1 | -1): void {
    const here = this.place(this.time);
    let index = here.index;
    let frame = Math.round(here.frame) + direction;
    const last = (k: number) => this.steps[k].step.frames - 1;
    if (here.hold && direction > 0) {
      index += 1;
      frame = 1;
    } else if (frame > last(index)) {
      if (index < this.steps.length - 1) {
        index += 1;
        frame = 1;
      } else frame = last(index);
    } else if (frame < 0) {
      if (index > 0) {
        index -= 1;
        frame = last(index) - 1;
      } else frame = 0;
    }
    this.seek(this.timeAt(index, Math.min(Math.max(frame, 0), last(index))));
  }
}

/** Playback of one step on its own, and the map between its time and its frames. */
export class Timeline {
  playing = true;
  speed = 0.5;
  /** Seconds into the loop at 1×: the start hold, then the path, then the end hold. */
  clock = 0;
  readonly duration: number; // the path, s at 1×

  constructor(readonly step: Step) {
    this.duration = step.t[step.frames - 1];
  }

  get loop(): number {
    return START_HOLD + this.duration + END_HOLD;
  }

  /** Time along the path, 0..duration. */
  get time(): number {
    return Math.min(Math.max(this.clock - START_HOLD, 0), this.duration);
  }

  advance(seconds: number): void {
    if (this.playing) this.clock = (this.clock + seconds * this.speed) % this.loop;
  }

  seek(time: number): void {
    this.clock = START_HOLD + Math.min(Math.max(time, 0), this.duration);
  }

  /** The fractional frame shown at path time `time`. */
  frameAt(time: number): number {
    const t = this.step.t;
    if (time <= t[0]) return 0;
    if (time >= t[t.length - 1]) return t.length - 1;
    let low = 0;
    let high = t.length - 1;
    while (high - low > 1) {
      const middle = (low + high) >> 1;
      if (t[middle] <= time) low = middle;
      else high = middle;
    }
    return low + (time - t[low]) / (t[high] - t[low]);
  }

  /** The path time at which frame `frame` is shown. */
  timeOf(frame: number): number {
    const t = this.step.t;
    const k = Math.min(Math.max(Math.floor(frame), 0), t.length - 2);
    return t[k] + (frame - k) * (t[k + 1] - t[k]);
  }
}

/** Positions at a fractional frame, Catmull–Rom through the stored frames, written into `out`. */
export function samplePositions(step: Step, frame: number, out: Float32Array): Float32Array {
  const last = step.frames - 1;
  const k = Math.min(Math.floor(frame), last);
  const u = frame - k;
  const size = step.atoms * 3;
  const p = step.positions;
  const at = (index: number) => Math.min(Math.max(index, 0), last) * size;
  const [a, b, c, d] = [at(k - 1), at(k), at(k + 1), at(k + 2)];
  const u2 = u * u;
  const u3 = u2 * u;
  for (let i = 0; i < size; i++) {
    const p0 = p[a + i];
    const p1 = p[b + i];
    const p2 = p[c + i];
    const p3 = p[d + i];
    out[i] = 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (3 * p1 - p0 - 3 * p2 + p3) * u3);
  }
  return out;
}

/** One column of a [frames, columns] series at a fractional frame, linearly. */
export function sampleSeries(series: Float32Array, columns: number, column: number, frame: number): number {
  const frames = series.length / columns;
  const k = Math.min(Math.floor(frame), frames - 1);
  const u = frame - k;
  const next = Math.min(k + 1, frames - 1);
  return series[k * columns + column] * (1 - u) + series[next * columns + column] * u;
}
