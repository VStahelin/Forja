import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import type { Edicao } from './tipos';

const vazia: Edicao = { largura: 1920, altura: 1080, fps: 60, dura: 1, servidor: '', fontes: { titulo: '', legenda: '' }, planos: [], efeitos: [], textos: [], imagens: [], legendas: [] };

export const Raiz: React.FC = () => (
  <Composition id="edicao" component={Video} defaultProps={vazia} width={1920} height={1080} fps={60} durationInFrames={60}
    calculateMetadata={({ props }) => ({ width: props.largura, height: props.altura, fps: props.fps, durationInFrames: Math.round(props.dura * props.fps) })} />
);
