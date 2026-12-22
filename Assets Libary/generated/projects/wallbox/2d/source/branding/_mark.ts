/**
 * Marca do Wallbox: raio de recarga dentro de um arco de medidor (gauge).
 * O arco abre embaixo (270°) e vem ~72% "cheio", lembrando o consumo do mês.
 * Toda a geometria é paramétrica a partir do centro e do tamanho `s`.
 */
import { Path, Polygon, Shape, ShapeStyle, alpha } from '@core/brush';
import { GLOW, PALETTES, RAMPS, SHAPE_STYLES, STROKES } from '../_theme';

export type MarkMode = 'color' | 'mono';

const START = 135; // graus (0 = direita, 90 = baixo)
const SWEEP = 270;
const FILL = 0.72;

function arcBand(cx: number, cy: number, r: number, width: number, from: number, to: number): Shape {
  return Path.arc({ x: cx, y: cy }, r, from, to, { segments: 96 }).toShape({ width, cap: 'round' });
}

/** Raio (bolt) estilizado, inclinado, com cantos levemente arredondados. */
function bolt(cx: number, cy: number, s: number): Shape {
  const u = (s / 100) * 1.3; // unidade relativa ao tamanho da marca
  return Path.builder({ x: cx + 5 * u, y: cy - 27 * u })
    .lineTo(cx - 13 * u, cy + 4 * u)
    .lineTo(cx - 1 * u, cy + 4 * u)
    .lineTo(cx - 6 * u, cy + 27 * u)
    .lineTo(cx + 14 * u, cy - 6 * u)
    .lineTo(cx + 2 * u, cy - 6 * u)
    .close(1.6 * u);
}

/** Desenha a marca centrada em (cx, cy), ocupando um quadrado de lado `s`. */
export function drawMark(ctx: CanvasRenderingContext2D, cx: number, cy: number, s: number, mode: MarkMode = 'color') {
  const r = s * 0.4;
  const band = s * 0.1;
  const filledEnd = START + SWEEP * FILL;

  const track = arcBand(cx, cy, r, band, START, START + SWEEP);
  const active = arcBand(cx, cy, r, band, START, filledEnd);
  const knobAngle = (filledEnd * Math.PI) / 180;
  const knob = Polygon.circle(band * 0.85, { cx: cx + Math.cos(knobAngle) * r, cy: cy + Math.sin(knobAngle) * r, segments: 48 });
  const shape = bolt(cx, cy, s);

  if (mode === 'mono') {
    // monocromático (ícone temático do Android): só silhuetas brancas
    track.subtract(knob.clone().offset(band * 0.35)).draw(ctx, SHAPE_STYLES.monochrome.with({ fill: alpha(PALETTES.white, 0.45) }));
    active.draw(ctx, SHAPE_STYLES.monochrome);
    knob.draw(ctx, SHAPE_STYLES.monochrome);
    shape.draw(ctx, SHAPE_STYLES.monochrome);
    return;
  }

  track.draw(ctx, SHAPE_STYLES.track);
  active.draw(ctx, new ShapeStyle({
    fill: active.createGradient(ctx, { type: 'linear', direction: 'horizontal', stops: [[0, RAMPS.accent.dark], [1, RAMPS.accent.base]] }),
    shadow: GLOW.arc,
  }));
  knob.draw(ctx, new ShapeStyle({ fill: PALETTES.accentLit, shadow: GLOW.arc }));
  shape.draw(ctx, new ShapeStyle({
    fill: shape.createGradient(ctx, { type: 'linear', direction: 'vertical', stops: [[0, RAMPS.accent.lit], [0.55, RAMPS.accent.base], [1, RAMPS.accent.dark]] }),
    shadow: GLOW.bolt,
    stroke: STROKES.boltEdge,
    strokePosition: 'inside',
  }));
}

/** Fundo do ícone: quadrado escuro com gradiente vertical e um brilho radial atrás da marca. */
export function drawTile(ctx: CanvasRenderingContext2D, size: number) {
  const tile = Polygon.rect(size, size, { cx: size / 2, cy: size / 2 });
  tile.draw(ctx, new ShapeStyle({
    fill: tile.createGradient(ctx, { type: 'linear', direction: 'vertical', stops: [[0, RAMPS.tile.top], [1, RAMPS.tile.bottom]] }),
  }));
  const halo = Polygon.circle(size * 0.42, { cx: size / 2, cy: size / 2, segments: 96 });
  halo.draw(ctx, new ShapeStyle({
    fill: halo.createGradient(ctx, { type: 'radial', center: 'center', r1: 0, r2: size * 0.42, stops: [[0, alpha(PALETTES.accent, 0.16)], [1, alpha(PALETTES.accent, 0)]] }),
  }));
}
