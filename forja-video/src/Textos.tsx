import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import type { Edicao, Texto } from './tipos';
import { freia, macio, passa, prende } from './Video';

const contorno = (px: number, cor = '#1d0f08') => ({ WebkitTextStroke: `${px}px ${cor}`, paintOrder: 'stroke fill' as const });

const Um: React.FC<{ x: Texto }> = ({ x }) => {
  const { fps, width } = useVideoConfig();
  const t = useCurrentFrame() / fps, sai = prende((x.dura - t) / .16), tam = x.tamanho ?? 120;
  const lugar: React.CSSProperties = { position: 'absolute', left: `${(x.x ?? .5) * 100}%`, top: `${(x.y ?? .8) * 100}%`, whiteSpace: 'nowrap', fontFamily: 'fv-titulo', fontSize: tam, lineHeight: 1 };
  const grosso = { WebkitTextStroke: `${tam * .022}px` };
  if (x.estilo === 'titulo') return (
    <div style={{ ...lugar, transform: `translate(-50%,-50%) rotate(${x.giro ?? 0}deg)`, opacity: sai, display: 'flex', gap: tam * .28 }}>
      {x.texto.split(' ').map((p, i) => { const k = prende((t - i * .07) / .26); return <span key={i} style={{ display: 'inline-block', position: 'relative', color: x.cor ?? '#ffe3a6', ...contorno(tam * .2), transform: `translateY(${(1 - passa(k)) * tam * .9}px) scale(${.6 + .4 * passa(k)})`, opacity: prende(k * 3), textShadow: `0 ${tam * .09}px 0 #1d0f08` }}>{p}<span style={{ position: 'absolute', inset: 0, ...contorno(tam * .035, x.cor ?? '#ffe3a6'), textShadow: 'none' }}>{p}</span></span>; })}
    </div>);
  if (x.estilo === 'carimbo') { const k = freia(t / .16); return (
    <div style={{ ...lugar, transform: `translate(-50%,-50%) rotate(${x.giro ?? -8}deg) scale(${1 + (1 - k) * 2.4})`, opacity: Math.min(prende(t / .05), sai), color: x.cor ?? '#ff4a30', border: `${tam * .09}px solid ${x.cor ?? '#ff4a30'}`, borderRadius: tam * .16, padding: `${tam * .2}px ${tam * .4}px ${tam * .12}px`, WebkitTextStroke: `${tam * .025}px`, background: 'rgba(20,6,4,.72)', boxShadow: '0 18px 50px rgba(0,0,0,.5)' }}>{x.texto}</div>); }
  if (x.estilo === 'etiqueta') { const k = passa(t / .3); return (
    <div style={{ ...lugar, ...grosso, transform: `translate(${(1 - k) * -120 - 50}%,-50%) rotate(${x.giro ?? 0}deg)`, opacity: sai, color: x.cor ?? '#2a1408', background: x.fundo ?? '#ffcf5a', padding: `${tam * .22}px ${tam * .5}px ${tam * .12}px`, boxShadow: `${tam * .08}px ${tam * .08}px 0 rgba(20,8,4,.85)` }}>{x.texto}</div>); }
  if (x.estilo === 'rolando') { const bloco = `${x.texto}   ·   `, n = Math.ceil(width * 2.6 / (bloco.length * tam * .5)) + 2, k = freia(t / .22) * sai; return (
    <div style={{ position: 'absolute', left: '-10%', width: '120%', top: `${(x.y ?? .9) * 100}%`, transform: `translateY(-50%) rotate(${x.giro ?? -2}deg) scaleY(${k})`, background: x.fundo ?? '#ffcf5a', color: x.cor ?? '#2a1408', fontFamily: 'fv-titulo', fontSize: tam, lineHeight: 1, padding: `${tam * .24}px 0 ${tam * .12}px`, ...grosso, whiteSpace: 'pre', overflow: 'hidden', boxShadow: '0 10px 30px rgba(0,0,0,.45)' }}>
      <div style={{ transform: `translateX(${(-t * (x.velocidade ?? 420)).toFixed(1)}px)`, width: 'max-content' }}>{bloco.repeat(n)}</div></div>); }
  if (x.estilo === 'convite') { const k = passa(t / .35), pulso = 1 + .025 * Math.sin(t * 7); return (
    <div style={{ ...lugar, ...grosso, transform: `translate(-50%,-50%) scale(${k * pulso})`, opacity: sai, color: x.cor ?? '#fff', background: x.fundo ?? 'linear-gradient(#d8482a,#9c2414)', border: `${tam * .06}px solid #ffcf5a`, borderRadius: tam * .22, padding: `${tam * .3}px ${tam * .6}px ${tam * .18}px`, boxShadow: '0 16px 50px rgba(0,0,0,.6)' }}>{x.texto}</div>); }
  return <div style={{ ...lugar, fontFamily: 'fv-legenda', transform: 'translate(-50%,-50%)', color: x.cor ?? 'rgba(255,255,255,.72)', opacity: Math.min(macio(t / .4), sai) }}>{x.texto}</div>;
};

export const Textos: React.FC<{ ed: Edicao }> = ({ ed }) => <AbsoluteFill>{ed.textos.map((x, i) => <Sequence key={i} from={Math.round(x.t * ed.fps)} durationInFrames={Math.round(x.dura * ed.fps)} layout="none"><Um x={x} /></Sequence>)}</AbsoluteFill>;
