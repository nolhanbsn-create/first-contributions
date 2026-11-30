import React from 'react';
import {C} from '../theme';

/**
 * Bonhomme bâton jaune (cinématique directe).
 * Convention des angles (degrés) : 0 = membre vers le bas, +90 = vers la droite de l'écran,
 * ±180 = vers le haut. Coudes / genoux = angle RELATIF au segment parent.
 */
export type Pose = {
  lean: number; // inclinaison du buste (+ = vers la droite)
  head: number; // inclinaison de la tête par rapport au buste
  lSh: number; lEl: number; rSh: number; rEl: number;
  lHip: number; lKn: number; rHip: number; rKn: number;
};

export const STAND: Pose = {lean: 0, head: 0, lSh: -14, lEl: 6, rSh: 14, rEl: -6, lHip: -9, lKn: 0, rHip: 9, rKn: 0};
export const JOY: Pose = {lean: 0, head: 0, lSh: -152, lEl: 14, rSh: 152, rEl: -14, lHip: -14, lKn: 0, rHip: 14, rKn: 0};
export const POCKETS: Pose = {lean: 0, head: 6, lSh: -38, lEl: -50, rSh: 38, rEl: 50, lHip: -10, lKn: 0, rHip: 10, rKn: 0};
export const POINT_UP: Pose = {lean: -4, head: -14, lSh: -20, lEl: 10, rSh: 168, rEl: 4, lHip: -10, lKn: 0, rHip: 10, rKn: 0};

export const SCRATCH: Pose = {lean: -4, head: 8, lSh: -16, lEl: 8, rSh: 140, rEl: 52, lHip: -9, lKn: 0, rHip: 9, rKn: 0};
export const DESPAIR: Pose = {lean: 0, head: 0, lSh: -140, lEl: -52, rSh: 140, rEl: 52, lHip: -12, lKn: 0, rHip: 12, rKn: 0};
export const FIST: Pose = {lean: 4, head: -10, lSh: -18, lEl: 10, rSh: 160, rEl: -32, lHip: -12, lKn: 0, rHip: 12, rKn: 0};
export const POINT_VIEWER: Pose = {lean: 0, head: 0, lSh: -16, lEl: 8, rSh: 72, rEl: -18, lHip: -10, lKn: 0, rHip: 10, rKn: 0};

export const mixPose = (a: Pose, b: Pose, t: number): Pose => {
  const o = {} as Pose;
  (Object.keys(a) as (keyof Pose)[]).forEach((k) => (o[k] = a[k] + (b[k] - a[k]) * t));
  return o;
};

/** Cycle de marche. facing = 1 (vers la droite) ou -1 (vers la gauche). */
export const walkPose = (phase: number, facing: 1 | -1, amp = 1, headDown = 0): Pose => {
  const s = Math.sin(phase);
  const bendL = 8 + 32 * Math.max(0, Math.cos(phase));
  const bendR = 8 + 32 * Math.max(0, -Math.cos(phase));
  return {
    lean: facing * (3 + headDown * 8),
    head: facing * headDown * 38,
    lHip: facing * 24 * s * amp, lKn: -facing * bendL * amp,
    rHip: -facing * 24 * s * amp, rKn: -facing * bendR * amp,
    lSh: -facing * 22 * s * amp - 4, lEl: facing * 18,
    rSh: facing * 22 * s * amp + 4, rEl: facing * 18,
  };
};

const L = {torso: 120, upper: 62, fore: 58, thigh: 76, shin: 72, head: 34, neck: 12};
const rad = (d: number) => (d * Math.PI) / 180;
const down = (a: number, len: number) => ({x: Math.sin(rad(a)) * len, y: Math.cos(rad(a)) * len});
const add = (p: {x: number; y: number}, q: {x: number; y: number}) => ({x: p.x + q.x, y: p.y + q.y});

export type StickProps = {
  x: number; // centre (hanche) en x
  ground: number; // y du sol
  scale?: number;
  pose: Pose;
  lift?: number; // saut (px, vers le haut)
  opacity?: number;
  pockets?: number; // 0..1 poches retournées
  watch?: number; // 0..1 montre dorée au poignet gauche
  phone?: number; // 0..1 téléphone dans la main droite
  recBlink?: boolean;
  nod?: number; // 0..1 tête baissée (vue de face)
};

export const StickFigure: React.FC<StickProps> = ({
  x, ground, scale = 1.25, pose, lift = 0, opacity = 1, pockets = 0, watch = 0, phone = 0, recBlink = false, nod = 0,
}) => {
  const hip = {x: 0, y: 0};
  const neck = {x: Math.sin(rad(pose.lean)) * L.torso, y: -Math.cos(rad(pose.lean)) * L.torso};
  const shoulder = {x: neck.x * 0.86, y: neck.y * 0.86};
  const ha = pose.lean + pose.head;
  const head = add(neck, {x: Math.sin(rad(ha)) * (L.neck + L.head), y: -Math.cos(rad(ha)) * (L.neck + L.head)});
  head.y += nod * 24;
  const lElb = add(shoulder, down(pose.lSh, L.upper));
  const lHand = add(lElb, down(pose.lSh + pose.lEl, L.fore));
  const rElb = add(shoulder, down(pose.rSh, L.upper));
  const rHand = add(rElb, down(pose.rSh + pose.rEl, L.fore));
  const lKnee = add(hip, down(pose.lHip, L.thigh));
  const lFoot = add(lKnee, down(pose.lHip + pose.lKn, L.shin));
  const rKnee = add(hip, down(pose.rHip, L.thigh));
  const rFoot = add(rKnee, down(pose.rHip + pose.rKn, L.shin));
  const lowest = Math.max(lFoot.y, rFoot.y);
  const ty = ground - (lowest + 7) * scale - lift;

  const line = (pts: {x: number; y: number}[]) => pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const wristL = {x: lElb.x + (lHand.x - lElb.x) * 0.78, y: lElb.y + (lHand.y - lElb.y) * 0.78};

  return (
    <g transform={`translate(${x} ${ty}) scale(${scale})`} opacity={opacity}>
      <g filter="url(#glowYellow)" stroke={C.yellow} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" fill="none">
        <polyline points={line([lFoot, lKnee, hip, rKnee, rFoot])} />
        <line x1={hip.x} y1={hip.y} x2={neck.x} y2={neck.y} />
        <polyline points={line([lHand, lElb, shoulder, rElb, rHand])} />
        <circle cx={head.x} cy={head.y} r={L.head} fill={C.yellow} stroke="none" />
      </g>
      {pockets > 0 &&
        [-1, 1].map((s) => (
          <g key={s} transform={`translate(${s * 16} 6) scale(${s * pockets} ${pockets})`} filter="url(#glowSoft)">
            <path d="M0,-10 L30,-12 C38,4 34,22 20,26 C10,24 4,14 0,4 Z" fill="#F2F2F2" stroke="#FFFFFF" strokeWidth={2} />
            <path d="M8,-6 L26,-7" stroke="#BDBDBD" strokeWidth={2} />
          </g>
        ))}
      {watch > 0 && (
        <g transform={`translate(${wristL.x} ${wristL.y}) scale(${watch})`}>
          <circle r={34} fill="url(#goldHalo)" />
          <circle r={13} fill="url(#goldGrad)" stroke="#FFF3B0" strokeWidth={2} />
          <circle r={7} fill="#111" />
          <line x1={0} y1={0} x2={0} y2={-5} stroke={C.yellow} strokeWidth={1.5} />
        </g>
      )}
      {phone > 0 && (
        <g transform={`translate(${rHand.x} ${rHand.y}) scale(${phone})`}>
          <rect x={-22} y={-62} width={44} height={76} rx={8} fill="#262626" stroke="#E6E6E6" strokeWidth={3} filter="url(#glowSoft)" />
          <circle cx={0} cy={-24} r={9} fill="none" stroke="#E6E6E6" strokeWidth={2} />
          <circle cx={12} cy={-50} r={4} fill={C.yellow} opacity={recBlink ? 1 : 0.25} />
        </g>
      )}
    </g>
  );
};
