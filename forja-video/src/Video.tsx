import React, { useEffect, useState } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender, Img, OffthreadVideo, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { noise2D } from '@remotion/noise';
import type { Edicao, Efeito, Imagem, Plano } from './tipos';
import { Textos } from './Textos';
import { Legendas } from './Legendas';

export const prende = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const macio = (k: number) => { const x = prende(k); return x * x * x * (x * (x * 6 - 15) + 10); };
export const freia = (k: number) => 1 - (1 - prende(k)) ** 4;
export const passa = (k: number) => { const x = prende(k) - 1; return 1 + 2.7 * x ** 3 + 1.7 * x ** 2; };
const url = (s: string, p: string) => `${s}/${encodeURIComponent(p)}`;

/** Escala e foco da câmera de mesa no instante t do plano. */
const camera = (p: Plano, t: number): [number, number, number] => {
  const c = p.camera;
  if (!c?.length) return [1, .5, .5];
  if (t <= c[0][0]) return [c[0][1], c[0][2], c[0][3]];
  for (let i = 1; i < c.length; i++) if (t < c[i][0]) {
    const a = c[i - 1], b = c[i], k = macio((t - a[0]) / (b[0] - a[0]));
    return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k];
  }
  const u = c[c.length - 1]; return [u[1], u[2], u[3]];
};

type Movimento = { x: number; escala: number; giro: number; borraX: number; borra: number; some: number };
const parado: Movimento = { x: 0, escala: 1, giro: 0, borraX: 0, borra: 0, some: 0 };

/** Metade da transição: k vai de 0 (no corte) a 1 (já parado). saindo: o plano que vai embora faz o caminho inverso. */
const transicao = (tipo: string, k: number, saindo: boolean, lado: number): Movimento => {
  const f = 1 - freia(k), s = saindo ? -1 : 1;
  if (tipo === 'chicote') return { ...parado, x: s * lado * f * .55, borraX: f * 90, escala: 1 + f * .06 };
  if (tipo === 'zoom') return { ...parado, escala: saindo ? 1 + f * .9 : 1 - f * .28 + (f > 0 ? f * .3 : 0), borra: f * 16 };
  if (tipo === 'giro') return { ...parado, giro: s * lado * f * 24, escala: 1 + f * .7, borra: f * 14 };
  if (tipo === 'fade') return { ...parado, some: 1 - macio(k) };
  return parado;
};

const PlanoNaTela: React.FC<{ p: Plano; proximo?: Plano; ed: Edicao; i: number }> = ({ p, proximo, ed, i }) => {
  const { fps, width, height } = useVideoConfig();
  const q = useCurrentFrame(), t = q / fps;
  const e = p.entrada, s = proximo?.entrada;
  let m = parado;
  const meiaE = (e?.dura ?? .4) * (e?.tipo === 'fade' ? 1 : .6), meiaS = (s?.dura ?? .4) * .4;
  if (e && t < meiaE) m = transicao(e.tipo, t / meiaE, false, e.lado ?? 1);
  if (s && s.tipo !== 'fade' && p.dura - t < meiaS) m = transicao(s.tipo, (p.dura - t) / meiaS, true, s.lado ?? 1);
  let [z, fx, fy] = camera(p, t);
  let dx = 0, dy = 0, dr = 0, sep = 0;
  for (const f of ed.efeitos) {
    const d = (Math.round(p.t * fps) + q - Math.round(f.t * fps)) / fps, dura = f.dura ?? .5;
    if (d < 0 || d > dura) continue;
    const queda = (1 - d / dura) ** 2 * (f.forca ?? 1);
    if (f.tipo === 'tremor') { dx += noise2D('x', d * 22, i) * 34 * queda; dy += noise2D('y', d * 22, i) * 26 * queda; dr += noise2D('r', d * 18, i) * 1.4 * queda; z += .075 * queda; }
    if (f.tipo === 'soco') z += .14 * queda;
    if (f.tipo === 'cores') sep = 14 * queda;
  }
  z *= m.escala;
  const id = `borra${i}`;
  const filtros = [m.borraX > .5 && `url(#${id})`, sep > .4 && `url(#${id}c)`, (m.borra > .3 || p.desfoque) && `blur(${(m.borra + (p.desfoque ?? 0)).toFixed(2)}px)`].filter(Boolean).join(' ');
  const mover = `translate(${(m.x * width + dx).toFixed(2)}px, ${dy.toFixed(2)}px) rotate(${(m.giro + dr).toFixed(3)}deg) scale(${z.toFixed(5)})`;
  return (
    <AbsoluteFill style={{ backgroundColor: p.cor ?? 'black', overflow: 'hidden' }}>
      {m.borraX > .5 && <svg width="0" height="0" style={{ position: 'absolute' }}><filter id={id} x="-20%" width="140%"><feGaussianBlur stdDeviation={`${m.borraX.toFixed(1)} 0`} edgeMode="duplicate" /></filter></svg>}
      {/* Separação de cores: o vermelho vai para um lado e o azul para o outro. */}
      {sep > .4 && <svg width="0" height="0" style={{ position: 'absolute' }}><filter id={`${id}c`} colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" /><feOffset in="r" dx={sep} result="r2" />
        <feColorMatrix in="SourceGraphic" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
        <feColorMatrix in="SourceGraphic" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" /><feOffset in="b" dx={-sep} result="b2" />
        <feBlend in="r2" in2="g" mode="screen" result="rg" /><feBlend in="rg" in2="b2" mode="screen" /></filter></svg>}
      {p.arquivo && <AbsoluteFill style={{ transform: mover, transformOrigin: `${fx * 100}% ${fy * 100}%`, filter: filtros || undefined, opacity: 1 - m.some }}>
        {/* O reflexo cobre o vão que o chicote abriria de um lado da tela. */}
        <div style={{ width, height, WebkitBoxReflect: m.x ? (m.x > 0 ? 'left' : 'right') : undefined } as React.CSSProperties}>
          <OffthreadVideo src={url(ed.servidor, p.arquivo)} muted style={{ width, height, objectFit: 'cover' }} />
        </div>
      </AbsoluteFill>}
      {p.vinheta ? <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 48%, rgba(0,0,0,${p.vinheta}) 115%)` }} /> : null}
    </AbsoluteFill>
  );
};

const Clarao: React.FC<{ ed: Edicao }> = ({ ed }) => {
  const q = useCurrentFrame(); // conta em quadros: em segundos, o clarão podia começar um quadro depois do corte
  let o = 0, cor = '#fff';
  const ver = (em: number, dura: number, forca: number, c?: string) => { const d = (q - Math.round(em * ed.fps)) / ed.fps; if (d >= 0 && d < dura) { const v = (1 - d / dura) ** 2 * forca; if (v > o) { o = v; cor = c ?? '#fff6e0'; } } };
  for (const f of ed.efeitos as Efeito[]) if (f.tipo === 'flash') ver(f.t, f.dura ?? .25, f.forca ?? .8, f.cor);
  for (const p of ed.planos) if (p.entrada?.tipo === 'flash') ver(p.t, p.entrada.dura ?? .3, .6, p.entrada.cor);
  return o > .01 ? <AbsoluteFill style={{ backgroundColor: cor, opacity: o }} /> : null;
};

const Figura: React.FC<{ im: Imagem; ed: Edicao }> = ({ im, ed }) => {
  const t = useCurrentFrame() / ed.fps, k = prende(t / .32), sai = prende((im.dura - t) / .25);
  const escala = im.entrada === 'pancada' ? 1 + (1 - freia(k)) * 1.6 + t * .006 : 1;
  return <Img src={url(ed.servidor, im.arquivo)} style={{ position: 'absolute', left: `${(im.x ?? .5) * 100}%`, top: `${(im.y ?? .5) * 100}%`, width: im.largura, transform: `translate(-50%,-50%) scale(${escala})`, opacity: Math.min(im.entrada === 'pancada' ? prende(t / .08) : macio(t / .5), sai), filter: 'drop-shadow(0 10px 26px rgba(0,0,0,.65))' }} />;
};

const useFontes = (ed: Edicao) => {
  const [trava] = useState(() => delayRender('fontes'));
  useEffect(() => {
    Promise.all(Object.entries(ed.fontes).filter(([, a]) => a).map(async ([nome, arq]) => { const f = new FontFace(`fv-${nome}`, `url(${url(ed.servidor, arq)})`); await f.load(); document.fonts.add(f); }))
      .then(() => continueRender(trava)).catch(cancelRender);
  }, []);
};

export const Video: React.FC<Edicao> = (ed) => {
  useFontes(ed);
  const q = (s: number) => Math.round(s * ed.fps);
  return (
    <AbsoluteFill style={{ backgroundColor: 'black' }}>
      {ed.planos.map((p, i) => <Sequence key={i} from={q(p.t)} durationInFrames={Math.max(1, q(p.t + p.dura) - q(p.t))} premountFor={0}><PlanoNaTela p={p} proximo={ed.planos[i + 1]} ed={ed} i={i} /></Sequence>)}
      {ed.imagens.map((im, i) => <Sequence key={i} from={q(im.t)} durationInFrames={q(im.dura)}><Figura im={im} ed={ed} /></Sequence>)}
      <Textos ed={ed} />
      <Clarao ed={ed} />
      <Legendas ed={ed} />
    </AbsoluteFill>
  );
};
