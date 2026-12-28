// Ilustrações da demonstração offline.
const glyphs = {
  projects: 'M3 6h7l2 2h9v12H3z M3 6V4h7l2 2h7',
  library: 'M3 4h7v7H3z M14 4h7v7h-7z M3 15h7v6H3z M14 15h7v6h-7z',
  sprite: 'M4 4h16v16H4z M8 4v16m8-16v16M4 8h16M4 16h16',
  cube: 'M12 2 3 7v10l9 5 9-5V7z M3 7l9 5 9-5M12 12v10',
  music: 'M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4',
  image: 'M3 5h18v15H3z M3 17l6-6 5 5 3-3 4 4 M15 9h1v1h-1z',
  board: 'M3 4h18v16H3z M9 4v16m6-16v16 M5 8h2m4 0h2m4 0h2',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6',
  down: 'm6 9 6 6 6-6',
  next: 'm9 6 6 6-6 6',
  close: 'M6 6l12 12M6 18 18 6',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  list: 'M8 5h13M8 12h13M8 19h13M3 5h1M3 12h1M3 19h1',
  filter: 'M3 7h4m4 0h10M3 17h11m4 0h3M7 5h4v4H7zM14 15h4v4h-4z',
  play: 'M7 4v16l13-8z',
  pause: 'M8 5v14m8-14v14',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l4 2',
  gear: 'M4 4h16v16H4z M9 8l7 4-7 4z',
  check: 'm4 12 5 5L20 6',
  arrow: 'M4 12h16m-6-6 6 6-6 6',
  upload: 'M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5',
  star: 'm12 2 2.9 6.4 7.1.9-5.3 4.9 1.5 7-6.2-3.7-6.2 3.7 1.5-7L2 9.3l7.1-.9z',
  fx: 'M10 4q0 8 8 9-8 0-8 9 0-9-8-9 8-1 8-9M19 2v6m-3-3h6',
  spark: 'M10 4q0 8 8 9-8 0-8 9 0-9-8-9 8-1 8-9M19 2v6m-3-3h6',
  layers: 'M2 8l10-5 10 5-10 5z M2 12l10 5 10-5M2 16l10 5 10-5',
  info: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 11v6m0-10v.5',
  back: 'M20 12H4m6-6-6 6 6 6',
  reset: 'M4 10a8 8 0 1 1 1 7M4 4v6h6',
  expand: 'M4 10V4h6m4 0h6v6M4 14v6h6m4 0h6v-6',
  menu: 'M3 6h18M3 12h18M3 18h18',
  rotate: 'M4 12C-2 22 28 22 20 12m-3 5 4-4 1 6M9 12V5h6v7',
  inicio: 'M6 5v14M19 5v14L9 12z',
  olho: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  olhoFechado: 'M3 3l18 18M10 5.300c7-1 12 6.700 12 6.700l-3 3.700M6 7c-3 2-4 5-4 5s4 7 10 7c2 0 3.500-.500 5-1.300',
  osso: 'M7 7l10 10M8 5a2 2 0 1 0-3 3 2 2 0 1 0 3-3M19 16a2 2 0 1 0-3 3 2 2 0 1 0 3-3',
  alvo: 'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  camera: 'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  volume: 'M4 9v6h4l5 5V4L8 9zM17 8q4 4 0 8',
  file: 'M5 3h9l5 5v13H5zM14 3v6h5M9 13h6m-6 4h4',
};
function icon(k) {
  return `<svg aria-hidden="true" class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="${glyphs[k]}"/></svg>`;
}
function mark(n = 0) {
  return `<svg class="mark" aria-hidden="true" viewBox="0 0 48 48" fill="currentColor"><path d="${
    [
      'M25 1 28 10 37 13 28 16 25 25 22 16 13 13 22 10ZM2 18H17L22 28H28L33 18H46L41 26 32 30 31 35 39 40V44H9V40L17 35 16 30 8 26Z',
      'M4 41L19 6H27L12 41ZM25 20L30 9 45 41H35L32 34H20L23 27H29Z',
      'M4 15 24 4 44 15 24 26ZM4 21L21 30V44L4 34ZM27 30L44 21V34L27 44Z',
    ][n]
  }"/></svg>`;
}
const series = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
const jitter = (n) => Math.abs(Math.sin(n * 73.29) * 3948) % 1;
let serial = 0;
function art(k) {
  const id = 'ill' + ++serial,
    night = ['night', 'forest', 'tide', 'dawn'].includes(k);
  const palette = {
    night: ['#171839', '#635798', '#de91aa', '#533866', '#302148', '#141429'],
    forest: ['#0b3239', '#34797b', '#e8da96', '#346566', '#1f4546', '#0d222c'],
    tide: ['#122e4c', '#406e97', '#e89672', '#435878', '#24334e', '#101b32'],
    dawn: ['#612e48', '#c45348', '#ffc270', '#a54b41', '#562d3b', '#22192c'],
  }[k];
  const base =
    {
      blade: '#66553f',
      gem: '#235e65',
      bottle: '#674680',
      key: '#73533b',
      shield: '#45557b',
      orb: '#644336',
    }[k] || '#544970';
  const poly = (pts, c) => `<polygon points="${pts}" fill="${c}"/>`;
  let body = '';
  if (night) {
    const [a, b, c, d, e, f] = palette,
      x = k === 'dawn' ? 132 : 265;
    body = `<defs><linearGradient id="${id}s" x2="0" y2="1"><stop stop-color="${a}"/><stop offset=".55" stop-color="${b}"/><stop offset=".8" stop-color="${c}"/><stop offset="1" stop-color="${d}"/></linearGradient><radialGradient id="${id}g"><stop stop-color="${c}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient></defs>
 <path fill="url(#${id}s)" d="M0 0h400v260H0z"/>
 ${series(82, (i) => `<circle cx="${jitter(i) * 400}" cy="${jitter(i + 6) * 151}" r="${jitter(i + 15) * 1.15}" fill="#fff4d6" opacity=".8"/>`)}
 <circle cx="${x}" cy="94" r="105" fill="url(#${id}g)"/><circle cx="${x}" cy="94" r="37" fill="#ffedc8"/>
 ${series(14, (i) => `<path d="M${jitter(i) * 390} ${jitter(i + 5) * 120 + 38}l${40 + jitter(i + 3) * 135} -4 -32 -3z" opacity=".25" fill="${c}"/>`)}
 ${[d, e].map((col, j) => poly('0,260 ' + series(51, (i) => `${i * 8},${165 + j * 24 - Math.abs(Math.cos(i * 0.068)) * 54 - jitter(i + j * 33) * 24 + Math.sin(i * 0.47) * 17} `) + '400,260', col)).join('')}
 <path d="M0 189H400V260H0z" fill="${b}"/>
 ${series(40, (i) => `<path d="M${x - 50 + jitter(i) * 85} ${190 + i * 1.6}h${jitter(i + 1) * 50}" stroke="${c}" stroke-width="1.6" opacity=".75"/>`)}
 ${series(9, (i) => `<path d="M${90 + jitter(i) * 140} ${62 + jitter(i + 8) * 60}q4 0 6 3q2-5 7-5" stroke="${f}" fill="none" stroke-width="1.5"/>`)}`;
    if (k === 'night' || k === 'tide')
      body += `<g fill="${f}" transform="translate(${k === 'night' ? 20 : 55} 0)"><path d="M54 196 79 172 99 171 111 148 170 152 182 172 210 180 224 197Z"/>
 ${[0, 1, 2].map((i) => `<g transform="translate(${106 + i * 25} ${[102, 64, 118][i]})"><path d="M0 65V0L-4 -5 10 -33 24 -5 20 0V85H0Z"/><path d="M10 -33 24 -5H14Z" fill="${d}"/><path d="M10 -32v-14l17 4-16 4" stroke="${f}" stroke-width="2"/><path d="M6 4h4v9H6zm7 15h4v7h-4zm-6 18h3v6H6z" fill="#ffcd76"/></g>`).join('')}<path d="M115 165v-30l25-19 25 19v31Z"/><path fill="#ffbe69" d="M131 151v-12h5v12zm12 0v-12h5v12z"/></g>`;
    body +=
      `<path fill="${f}" d="M0 170 95 217 174 239 240 250 320 218 400 174V260H0Z"/>` +
      series(46, (i) => {
        const t = i < 23 ? i * 6 : 400 - (i - 23) * 6,
          h = (1 - Math.min(t, 400 - t) / 164) * (65 + jitter(i) * 137);
        return `<path fill="${f}" transform="translate(${t} ${203 + Math.min(t, 400 - t) * 0.35}) scale(${h / 100})" d="M-2 15V-5H-23L-9-33H-18L-7-55H-13L0-100 13-55H7L18-33H10L23-5H2V15Z"/>`;
      });
  } else {
    body = `<defs><radialGradient id="${id}"><stop stop-color="${base}"/><stop offset="1" stop-color="#181a23"/></radialGradient></defs><path fill="url(#${id})" d="M0 0h400v260H0Z"/>
<g fill="none" stroke="#ffedcc" opacity=".15"><circle cx="200" cy="130" r="92"/><circle cx="200" cy="130" r="88"/><path d="M200 20 310 130 200 240 90 130Z"/></g>
${series(34, (i) => `<path transform="translate(${jitter(i) * 380 + 10} ${jitter(i + 21) * 230 + 15}) scale(${jitter(i + 10)})" fill="#ffe2a2" d="M0 -5 1 -1 4 0 1 1 0 5 -1 1 -4 0 -1 -1Z"/>`)}
<g transform="translate(200 130)" stroke="#151322" stroke-width="4" stroke-linejoin="round">`;
    body +=
      {
        blade: `<g transform="rotate(39)"><path fill="#ad6942" d="M-8 40H8V99H-8z"/><path fill="#ffe398" d="M0 88 13 100 0 113-13 100Z"/><path fill="#e9fcfe" d="M-16 34V-63L0-116 16-63V34Z"/><path fill="#7da3bc" stroke="none" d="M0-108 14-62V34H0Z"/><path d="M0-80V20M-8 61l16-7m-16 18 16-7M-8 83l16-7" stroke="#3f3e54"/><path fill="#e1a44f" d="M-55 16-30 30H30L55 16 44 45 14 41 0 59-14 41-44 45Z"/><path fill="#ffe29f" stroke="none" d="M-50 22-30 32H30L50 22 39 34H-39Z"/><path fill="#65d9d1" d="M0 17 14 33 0 48-14 33Z"/></g>`,
        gem: `<path fill="#bbfff0" d="M0-101 54-40 42 49 0 101-52 40-55-32Z"/><g stroke="none">${poly('0,-96 24,-30 51,-40', '#4bc4cb') + poly('24,-30 51,-40 40,49 0,96', '#17788d') + poly('-52,-31 24,-30 0,96 -49,40', '#46dbc7') + poly('-52,-31 -25,-20 0,96 -49,40', '#239ca4') + poly('-25,-20 0,-93 24,-30', '#e7fff5') + poly('-25,-20 24,-30 0,96', '#7af3d4')}</g>`,
        bottle: `<path fill="#bd7b50" d="M-24-95H24L18-60H-18Z"/><path fill="#bfa7ea" d="M-22-63H22V-30Q105 21 42 82L0 91-42 82Q-105 21-22-30Z"/><path fill="#713da7" d="M-53 7Q-21-7 5 5T54 3Q79 83 0 83T-53 7Z"/><path stroke="#fa9fe0" stroke-width="7" d="M-50 9Q-21-7 5 5T52 4" fill="none"/><path d="M-30-64H30V-47H-30Z" fill="#ffcc77"/><path fill="white" d="M-40-1q-19 32 1 46" stroke="#fff5ff" stroke-width="8"/><path d="M0 10 6 31 22 36 6 41 0 62-6 41-22 36-6 31Z" fill="#ffe9c2" stroke="none"/>`,
        shield: `<path fill="#dda253" d="M0-90 75-57 65 33 0 100-65 33-75-57Z"/><path fill="#34486d" d="M0-75 60-48 52 27 0 81-52 27-60-48Z"/><path stroke="none" fill="#527399" d="M0-72V77L-50 26-57-46Z"/><path fill="#ffe4a6" d="M0-55 9-15 43-30 22 0 36 16 10 10 0 58-10 10-36 16-22 0-43-30-9-15Z"/>`,
        key: `<g transform="rotate(35)" fill="#ffcf75"><path d="M-9-35H9V54H37V71H22V84H38V96H-9Z"/><path fill-rule="evenodd" d="M0-106 48-58 0-10-48-58ZM0-80-22-58 0-36 22-58Z"/><path d="M-18-14H18V1H-18Z"/></g>`,
      }[k] || `<circle r="65" fill="#d97748"/><path fill="#ffd28a" d="M0-53 27 0 0 53-27 0Z"/>`;
    body += '</g>';
  }
  return `<svg class="art" viewBox="0 0 400 260" aria-hidden="true" preserveAspectRatio="xMidYMid slice">${body}</svg>`;
}
