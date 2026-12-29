import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import type { Edicao } from './tipos';
import { passa, prende } from './Video';

/** Legenda palavra por palavra: cada uma salta quando é dita e a da vez fica na cor de quem fala. */
export const Legendas: React.FC<{ ed: Edicao }> = ({ ed }) => {
  const t = useCurrentFrame() / ed.fps, l = ed.legendas.find((x) => t >= x.de && t < x.ate);
  if (!l) return null;
  const tam = l.sussurro ? 46 : 62;
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: ed.altura * (.065 + (l.sobe ?? 0)) }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${tam * .28}px`, maxWidth: '78%', fontFamily: 'fv-legenda', fontWeight: 700, fontSize: tam, lineHeight: 1.22, fontStyle: l.sussurro ? 'italic' : 'normal', opacity: prende((l.ate - t) / .12) }}>
        {l.palavras.map((p, i) => {
          const k = prende((t - p.de + .03) / .14), agora = t >= p.de - .03 && t < p.ate + .06;
          return <span key={i} style={{ display: 'inline-block', opacity: k > 0 ? 1 : 0, transform: `translateY(${(1 - passa(k)) * 22}px) scale(${.7 + .3 * passa(k)})`, color: agora ? l.cor : '#fffaf0', WebkitTextStroke: `${tam * .17}px #140a06`, paintOrder: 'stroke fill', textShadow: '0 5px 0 #140a06' }}>{p.texto}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};
