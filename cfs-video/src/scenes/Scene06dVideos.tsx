// 6d. « Face cam ou *faceless* » — deux téléphones : vidéo face caméra / vidéo sans montrer son visage.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {KineticText} from '../components/KineticText';
import {BigPhone, Sfx} from '../components/Objects';
import {C, FONT_SANS, FONT_SERIF} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const FACELESS_SUB = 'Faceless = *sans montrer son visage*';
const PW = 270, PH = 540, PY = 820;
const LEFT = {x: 130, at: 4}, RIGHT = {x: 590, at: 36};

const Rec: React.FC<{f: number}> = ({f}) => (
  <g transform={`translate(${PW - 62} 74)`}>
    <circle r={8} fill={C.yellow} opacity={Math.floor(f / 8) % 2 ? 1 : 0.25} />
    <text x={14} y={7} fontFamily={FONT_SANS} fontWeight={900} fontSize={18} fill="#E6E6E6">REC</text>
  </g>
);

const Label: React.FC<{x: number; text: string}> = ({x, text}) => (
  <text x={x + PW / 2} y={PY + PH + 62} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={34} fill="#FFFFFF" letterSpacing={2}>{text}</text>
);

export const Scene06dVideos: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const l = pop(f, LEFT.at, 12, 1.8);
  const r = pop(f, RIGHT.at, 12, 1.8);
  const ou = pop(f, 26, 10, 2);
  const talk = Math.abs(Math.sin(f * 0.6)) * 8;
  const hand = Math.sin(f * 0.25) * 10;
  return (
    <SceneLayout text={text}>
      <Stage>
        {l > 0 && (
          <g transform={`translate(${LEFT.x + PW / 2} ${PY + PH / 2}) scale(${l}) translate(${-LEFT.x - PW / 2} ${-PY - PH / 2})`}>
            <BigPhone x={LEFT.x} y={PY} w={PW} h={PH}>
              <Rec f={f} />
              {/* le bonhomme face caméra, qui parle */}
              <g filter="url(#glowYellow)">
                <circle cx={PW / 2} cy={250} r={62} fill={C.yellow} />
                <path d={`M${PW / 2 - 105},${PH - 30} Q${PW / 2 - 100},${340} ${PW / 2},${335} Q${PW / 2 + 100},${340} ${PW / 2 + 105},${PH - 30}`} fill="none" stroke={C.yellow} strokeWidth={16} strokeLinecap="round" />
              </g>
              <ellipse cx={PW / 2} cy={272} rx={16} ry={4 + talk} fill="#0A0A0A" />
              <circle cx={PW / 2 - 22} cy={238} r={6} fill="#0A0A0A" />
              <circle cx={PW / 2 + 22} cy={238} r={6} fill="#0A0A0A" />
            </BigPhone>
            <Label x={LEFT.x} text="FACE CAM" />
          </g>
        )}
        {ou > 0 && (
          <text x={(LEFT.x + PW + RIGHT.x) / 2} y={PY + PH / 2 + 30} textAnchor="middle" fontFamily={FONT_SERIF} fontStyle="italic" fontWeight={700} fontSize={84 * ou} fill={C.yellow} filter="url(#glowSoft)">ou</text>
        )}
        {r > 0 && (
          <g transform={`translate(${RIGHT.x + PW / 2} ${PY + PH / 2}) scale(${r}) translate(${-RIGHT.x - PW / 2} ${-PY - PH / 2})`}>
            <BigPhone x={RIGHT.x} y={PY} w={PW} h={PH}>
              <Rec f={f} />
              {/* vue « faceless » : un ordi filmé de dessus + des mains, pas de visage */}
              <rect x={45} y={170} width={PW - 90} height={130} rx={10} fill="#232323" stroke="#E6E6E6" strokeWidth={3} />
              {[0, 1, 2].map((i) => <rect key={i} x={65} y={192 + i * 30} width={[120, 90, 140][i]} height={12} rx={6} fill={i === 0 ? C.yellow : '#7A7A7A'} />)}
              <rect x={30} y={300} width={PW - 60} height={22} rx={6} fill="#2E2E2E" stroke="#BDBDBD" strokeWidth={2} />
              <g stroke={C.yellow} strokeWidth={16} strokeLinecap="round" filter="url(#glowYellow)">
                <line x1={20} y1={PH - 40} x2={90 + hand} y2={330} />
                <line x1={PW - 20} y1={PH - 40} x2={PW - 90 - hand} y2={330} />
              </g>
              {/* icône visage barré */}
              <g transform={`translate(${PW / 2} 110)`}>
                <circle r={20} fill="none" stroke="#BDBDBD" strokeWidth={4} />
                <line x1={-26} y1={-26} x2={26} y2={26} stroke="#BDBDBD" strokeWidth={4} strokeLinecap="round" />
              </g>
            </BigPhone>
            <Label x={RIGHT.x} text="FACELESS" />
          </g>
        )}
      </Stage>
      <KineticText text={FACELESS_SUB} top={510} fontSize={44} delay={40} color="#BDBDBD" />
      <Sfx at={LEFT.at} name="whoosh" volume={0.5} />
      <Sfx at={RIGHT.at} name="whoosh" volume={0.5} />
    </SceneLayout>
  );
};
