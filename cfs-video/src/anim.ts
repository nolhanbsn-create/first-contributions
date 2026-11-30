import {Easing, interpolate} from 'remotion';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** 0 → 1 linéaire entre start et start+dur (en frames). */
export const progress = (f: number, start: number, dur: number) =>
  interpolate(f, [start, start + dur], [0, 1], clamp);

/** 0 → 1 avec easeOutBack (petit dépassement « pop »). */
export const pop = (f: number, start: number, dur = 12, overshoot = 1.8) =>
  interpolate(f, [start, start + dur], [0, 1], {...clamp, easing: Easing.out(Easing.back(overshoot))});

export const easeOut = (f: number, start: number, dur: number) =>
  interpolate(f, [start, start + dur], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});

export const easeInOut = (f: number, start: number, dur: number) =>
  interpolate(f, [start, start + dur], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Tremblement de caméra amorti à partir de `start`. */
export const shake = (f: number, start: number, dur = 10, amp = 18) => {
  if (f < start || f > start + dur) return {x: 0, y: 0};
  const k = 1 - (f - start) / dur;
  return {x: Math.sin((f - start) * 2.7) * amp * k, y: Math.cos((f - start) * 3.3) * amp * 0.8 * k};
};

/** Format monétaire français : 10 017,66 € */
export const euros = (v: number) => {
  const [int, dec] = v.toFixed(2).split('.');
  return `${int.replace(/\B(?=(\d{3})+(?!\d))/g, ' ')},${dec} €`;
};
