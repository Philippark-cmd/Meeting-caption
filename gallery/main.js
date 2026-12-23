import * as THREE from 'three';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

// ---------------------------------------------------------------------------
// 기본 설정
// ---------------------------------------------------------------------------
const EYE = 1.6;
const ROOM_H = 4.2;
const S = 6;                            // 방 하나는 12m × 12m (중심에서 벽까지 6m)
const DOOR_HALF = 1.4, DOOR_H = 3.0;    // 문 (벽에 뚫린 구멍)
const TRIM = 0.08;                      // 문틀 두께. 실제로 지나갈 수 있는 폭은 DOOR_HALF - TRIM
const ART_CY = 1.68;                    // 작품 중심 높이

// 가운데 로비에서 동서남북으로 1~4관, 5관은 4관 뒤에 붙는다.
// out: 로비(또는 앞 방)에서 이 방으로 들어가는 방향. back: 뒤쪽 벽에도 문이 있으면 true
const LOBBY = { name: '로비', wall: '#ece6db', trim: '#3b2c21', dark: false, cx: 0, cz: 0 };
const ROOMS = [
  { name: '1관 · 밤의 온기', wall: '#ebe5da', trim: '#3b2c21', dark: false, cx: 0, cz: -12, out: [0, -1],
    ids: ['lighthouse', 'alley', 'campfire', 'cat_window', 'snow_cabin', 'candle', 'rainy_coffee', 'fireflies', 'lanterns', 'night_train'] },
  { name: '2관 · 먼 곳의 풍경', wall: '#2b3442', trim: '#1a1f27', dark: true, cx: 12, cz: 0, out: [1, 0],
    ids: ['space_whale', 'cherry', 'goldfish', 'aurora', 'sunset_sea', 'galaxy', 'retro_grid', 'jellyfish', 'windmill', 'tiny_planet'] },
  { name: '3관 · 네온과 노을', wall: '#2a2433', trim: '#16121c', dark: true, cx: 0, cz: 12, out: [0, 1],
    ids: ['x_neon_city', 'x_cp_street', 'x_warped_city', 'x_skyline_night', 'x_cp_night_city', 'x_monorail', 'x_skyline_sunset', 'x_cp_sunset_city', 'x_cp_sea', 'x_mountain_dusk'] },
  { name: '4관 · 그 시절 일본의 거리', wall: '#e6dcc8', trim: '#4a3626', dark: false, cx: -12, cz: 0, out: [-1, 0], back: true,
    ids: ['y_crossing', 'y_seaside_train', 'y_rooftop', 'y_tatami_room', 'x_sakura_city', 'y_vending', 'y_konbini', 'y_yatai', 'y_city_pop_drive', 'x_rainy_window'] },
  { name: '5관 · 환상의 풍경', wall: '#26302d', trim: '#141a18', dark: true, cx: -24, cz: 0, out: [-1, 0],
    ids: ['z_moss_forest', 'z_sea_stacks', 'z_cliff_temple', 'z_night_falls', 'z_snow_forest', 'z_crystal_cave',
      'z_dark_mountain', 'z_cave_sea', 'z_desert_gate', 'z_night_ruins', 'z_violet_castle', 'z_hill_ruins'] },
];
const SPACES = [LOBBY, ...ROOMS];
// 문: 두 공간 사이 경계의 가운데. o는 a 공간에서 b 공간 쪽을 향하는 방향
const DOORS = [];
for (const R of ROOMS) {
  const [ox, oz] = R.out;
  const from = R === ROOMS[4] ? ROOMS[3] : LOBBY;
  DOORS.push({ a: from, b: R, x: R.cx - ox * S, z: R.cz - oz * S, o: R.out });
}
const sideKey = (o) => `${o[0]},${o[1]}`;
function doorSides(sp) {
  const set = new Set();
  for (const d of DOORS) {
    if (d.a === sp) set.add(sideKey(d.o));
    if (d.b === sp) set.add(sideKey([-d.o[0], -d.o[1]]));
  }
  return set;
}
// 이 자리가 어느 전시실인지 (로비는 -1)
function roomAt(x, z) {
  for (let r = 0; r < ROOMS.length; r++) {
    if (Math.abs(x - ROOMS[r].cx) <= S && Math.abs(z - ROOMS[r].cz) <= S) return r;
  }
  return -1;
}
const spaceOf = (r) => (r < 0 ? LOBBY : ROOMS[r]);

// 벽면 자리 (관람 순서: 들어가서 왼쪽부터 한 바퀴). n: 작품이 바라보는 방향
function slotsFor(room) {
  const R = ROOMS[room];
  const u = R.out, L = [u[1], -u[0]];          // u: 안쪽(뒤쪽 벽) 방향, L: 들어가며 본 왼쪽
  const at = (du, dl) => [R.cx + u[0] * du + L[0] * dl, ART_CY, R.cz + u[1] * du + L[1] * dl];
  const many = R.ids.length > 10;
  const sideT = [-3.6, 0, 3.6];
  const backS = R.back ? [3.7, -3.7] : many ? [4.05, 1.35, -1.35, -4.05] : [3.3, -3.3];
  const inset = 0.15;                          // 문이 있는 벽은 두께 절반만큼 안쪽
  const list = [];
  list.push({ p: at(-S + inset, 3.7), n: [u[0], 0, u[1]] });                         // 입구 벽 왼쪽
  for (const t of sideT) list.push({ p: at(t, S), n: [-L[0], 0, -L[1]] });          // 왼쪽 벽
  for (const s of backS) list.push({ p: at(S - (R.back ? inset : 0), s), n: [-u[0], 0, -u[1]] }); // 뒤쪽 벽
  for (const t of [...sideT].reverse()) list.push({ p: at(t, -S), n: [L[0], 0, L[1]] }); // 오른쪽 벽
  list.push({ p: at(-S + inset, -3.7), n: [u[0], 0, u[1]] });                        // 입구 벽 오른쪽
  return list;
}

const FRAME_STYLES = [
  { color: '#2e2119', metal: 0.0, rough: 0.55 },   // 호두나무
  { color: '#141414', metal: 0.1, rough: 0.4 },    // 검정
  { color: '#b08a3e', metal: 0.85, rough: 0.35 },  // 금색
  { color: '#c9a77c', metal: 0.0, rough: 0.6 },    // 밝은 원목
];

// ---------------------------------------------------------------------------
// 화면 요소
// ---------------------------------------------------------------------------
const $ = (id) => document.getElementById(id);
const canvas = $('view');
const isTouch = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window;
if (isTouch) document.body.classList.add('touch');

$('howto').innerHTML = isTouch
  ? '<b>이동</b><span>왼쪽 아래 조이스틱</span><b>둘러보기</b><span>화면을 끌기</span><b>감상</b><span>그림을 탭</span>'
  : '<b>이동</b><span>W A S D 또는 방향키 (Shift: 빠르게)</span><b>둘러보기</b><span>마우스로 끌기</span><b>감상</b><span>그림을 클릭 · Esc로 닫기</span>';

// ---------------------------------------------------------------------------
// 렌더러, 장면
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, isTouch ? 2 : 1.75));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.background = new THREE.Color('#16130f');
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.32;

const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.1, 70);
const maxAniso = renderer.capabilities.getMaxAnisotropy();

// ---------------------------------------------------------------------------
// 캔버스로 만드는 질감
// ---------------------------------------------------------------------------
function rand(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

function canvasTex(w, h, draw, { repeat = null, srgb = true } = {}) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = maxAniso;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}

function woodFloor() {
  return canvasTex(1024, 1024, (g, w, h) => {
    const r = rand(7);
    const cols = ['#7a5034', '#865a3a', '#6f4830', '#8f6440', '#7e5536', '#6a432b'];
    const pw = 64;
    for (let x = 0; x < w; x += pw) {
      let y = -r() * 300;
      while (y < h) {
        const len = 220 + r() * 300;
        g.fillStyle = cols[Math.floor(r() * cols.length)];
        g.fillRect(x, y, pw, len);
        // 나뭇결
        for (let k = 0; k < 18; k++) {
          const gx = x + r() * pw;
          g.strokeStyle = `rgba(${r() < 0.5 ? '40,24,14' : '170,120,80'},${0.08 + r() * 0.12})`;
          g.lineWidth = 0.6 + r() * 1.4;
          g.beginPath();
          g.moveTo(gx, y);
          for (let yy = y; yy < y + len; yy += 16) g.lineTo(gx + Math.sin(yy * 0.02 + k) * 2.5, yy);
          g.stroke();
        }
        g.fillStyle = 'rgba(25,14,8,.75)';
        g.fillRect(x, y + len - 2, pw, 2);
        y += len;
      }
      g.fillStyle = 'rgba(25,14,8,.8)';
      g.fillRect(x + pw - 2, 0, 2, h);
    }
  }, { repeat: [6, 3] });
}

function plaster(seed) {
  return canvasTex(256, 256, (g, w, h) => {
    const r = rand(seed);
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) {
      const v = 228 + Math.floor(r() * 27);
      g.fillStyle = `rgba(${v},${v},${v},.35)`;
      g.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 3);
    }
  });
}

function poolTex() {
  // 천장 조명이 벽에 만드는 빛 웅덩이 (위쪽이 더 밝고 가장자리는 0으로 사라진다)
  return canvasTex(128, 160, (g, w, h) => {
    const img = g.createImageData(w, h);
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const dx = (x + 0.5 - w / 2) / (w / 2);
        const dy = (y + 0.5 - h * 0.42) / (h * (y < h * 0.42 ? 0.42 : 0.58));
        const d = Math.min(1, Math.hypot(dx, dy));
        const v = Math.pow(1 - d, 1.6) * (1 - 0.35 * Math.max(0, (y / h) - 0.4));
        const i = (y * w + x) * 4;
        img.data[i] = 255; img.data[i + 1] = 232; img.data[i + 2] = 194; img.data[i + 3] = Math.round(v * 255);
      }
    }
    g.putImageData(img, 0, 0);
  });
}

function shadowTex() {
  return canvasTex(128, 128, (g, w, h) => {
    const grd = g.createRadialGradient(w / 2, h / 2, w * 0.25, w / 2, h / 2, w * 0.5);
    grd.addColorStop(0, 'rgba(0,0,0,1)');
    grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
  }, { srgb: false });
}

function textTex(w, h, draw) {
  return canvasTex(w, h, (g) => { g.textBaseline = 'alphabetic'; draw(g, w, h); });
}
const FONT = '-apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif';

// ---------------------------------------------------------------------------
// 방 만들기
// ---------------------------------------------------------------------------
const colliders = [];   // 화분 등 {x0,x1,z0,z1}
const occluders = [];   // 작품 고를 때 시선을 가리는 벽

function box(w, h, d, mat, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  scene.add(m);
  return m;
}

function wall(...args) {
  const m = box(...args);
  occluders.push(m);
  return m;
}

function wallMaterial(color, rx, ry, seed) {
  const t = plaster(seed);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  return new THREE.MeshStandardMaterial({ color, map: t, roughness: 0.92, metalness: 0 });
}

function buildRooms() {
  const floorMat = new THREE.MeshStandardMaterial({ map: woodFloor(), roughness: 0.38, metalness: 0.0, color: '#ffffff' });
  floorMat.map.repeat.set(3, 3);
  const ceilMat = new THREE.MeshStandardMaterial({ color: '#f4f1ec', roughness: 1, emissive: '#5a554e' });
  const skyTex = canvasTex(512, 256, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#fff8ec'); grd.addColorStop(1, '#ffefd8');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d8d0c4';
    for (let x = 0; x <= w; x += w / 6) g.fillRect(x - 4, 0, 8, h);
    for (let y = 0; y <= h; y += h / 3) g.fillRect(0, y - 4, w, 8);
  });
  const rim = new THREE.MeshStandardMaterial({ color: '#d6d0c6', roughness: 0.9 });
  const doorTrim = new THREE.MeshStandardMaterial({ color: '#3b2c21', roughness: 0.5 });
  const SIDES = [[0, -1], [1, 0], [0, 1], [-1, 0]];

  SPACES.forEach((sp, k) => {
    const { cx, cz } = sp;
    // 바닥, 천장, 천창
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(S * 2, S * 2), floorMat);
    floor.rotation.x = -Math.PI / 2; floor.position.set(cx, 0, cz); scene.add(floor);
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(S * 2, S * 2), ceilMat);
    ceil.rotation.x = Math.PI / 2; ceil.position.set(cx, ROOM_H, cz); scene.add(ceil);
    const sk = new THREE.Mesh(new THREE.PlaneGeometry(6, 3), new THREE.MeshBasicMaterial({ map: skyTex, color: '#ffffff' }));
    sk.rotation.x = Math.PI / 2; sk.position.set(cx, ROOM_H - 0.01, cz); scene.add(sk);
    box(6.3, 0.12, 0.15, rim, cx, ROOM_H - 0.06, cz - 1.55);
    box(6.3, 0.12, 0.15, rim, cx, ROOM_H - 0.06, cz + 1.55);
    box(0.15, 0.12, 3.2, rim, cx - 3.1, ROOM_H - 0.06, cz);
    box(0.15, 0.12, 3.2, rim, cx + 3.1, ROOM_H - 0.06, cz);

    // 벽 네 면. 문이 있는 면은 두께 절반(0.15)만 이 방 쪽에 세우고, 옆 방이 나머지 절반을 세운다
    const doors = doorSides(sp);
    const base = new THREE.MeshStandardMaterial({ color: sp.trim, roughness: 0.6 });
    for (const o of SIDES) {
      const along = o[0] === 0;                      // 벽이 x축을 따라 놓이는지
      const place = (len, hgt, thick, mat, off, t, y) => {
        // off: 중심에서 벽 쪽으로 간 거리, t: 벽을 따라간 거리
        const x = cx + o[0] * off + (along ? t : 0);
        const z = cz + o[1] * off + (along ? 0 : t);
        return along ? box(len, hgt, thick, mat, x, y, z) : box(thick, hgt, len, mat, x, y, z);
      };
      if (doors.has(sideKey(o))) {
        const half = S - DOOR_HALF;
        const m = wallMaterial(sp.wall, 2.3, 2, 31 + k * 4 + SIDES.indexOf(o));
        for (const ts of [-1, 1]) {
          const t = ts * (DOOR_HALF + half / 2);
          occluders.push(place(half, ROOM_H, 0.15, m, S - 0.075, t, ROOM_H / 2));
          place(half, 0.12, 0.03, base, S - 0.165, t, 0.06);
        }
        occluders.push(place(DOOR_HALF * 2, ROOM_H - DOOR_H, 0.15, m, S - 0.075, 0, (ROOM_H + DOOR_H) / 2));
      } else {
        const m = wallMaterial(sp.wall, 6, 2, 11 + k * 4 + SIDES.indexOf(o));
        occluders.push(place(S * 2 + 0.4, ROOM_H, 0.2, m, S + 0.1, 0, ROOM_H / 2));
        place(S * 2, 0.12, 0.03, base, S - 0.015, 0, 0.06);
      }
    }

    // 은은한 방 조명
    const pl = new THREE.PointLight('#fff1dc', sp.dark ? 26 : 30, 0, 2);
    pl.position.set(cx, ROOM_H - 0.5, cz);
    scene.add(pl);
  });

  // 문틀: 벽 구멍보다 조금 안쪽, 조금 두껍게 둘러 벽 면과 겹치지 않게 한다 (겹치면 깜빡이며 깨져 보임)
  const DEPTH = 0.3 + 0.08;
  for (const d of DOORS) {
    const along = d.o[0] === 0;      // 문이 놓인 경계가 x축을 따라가는지 (남북 방향 문)
    const put = (len, hgt, t, y) => {
      const x = d.x + (along ? t : 0), z = d.z + (along ? 0 : t);
      return along ? box(len, hgt, DEPTH, doorTrim, x, y, z) : box(DEPTH, hgt, len, doorTrim, x, y, z);
    };
    for (const ts of [-1, 1]) put(TRIM + 0.02, DOOR_H - TRIM, ts * (DOOR_HALF - TRIM / 2 + 0.01), (DOOR_H - TRIM) / 2);
    put(DOOR_HALF * 2 + 0.04, TRIM + 0.04, 0, DOOR_H - TRIM / 2 + 0.02);
  }

  // 표지판 글씨
  const title = (main, sub, color, w = 3.2) => {
    const t = textTex(1024, 320, (g, W, H) => {
      g.fillStyle = color; g.textAlign = 'center';
      let fs = 120;
      do { g.font = `700 ${fs}px ${FONT}`; fs -= 4; } while (g.measureText(main).width > W * 0.94 && fs > 40);
      g.fillText(main, W / 2, sub ? 150 : 200);
      g.font = `500 52px ${FONT}`; g.globalAlpha = 0.7; g.fillText(sub, W / 2, 250);
    });
    return new THREE.Mesh(new THREE.PlaneGeometry(w, w * 320 / 1024), decal({ map: t, transparent: true, toneMapped: false }));
  };
  const ink = (sp) => (sp.dark ? '#e9e4da' : '#3a2c22');
  const hang = (mesh, x, y, z, nx, nz) => {
    mesh.position.set(x, y, z); mesh.rotation.y = Math.atan2(nx, nz); scene.add(mesh);
  };
  // 문 위: 양쪽에서 건너편 공간 이름을 보여 준다
  for (const d of DOORS) {
    const [ox, oz] = d.o;
    hang(title(d.b.name, '', ink(d.a), 2.4), d.x - ox * 0.2, 3.55, d.z - oz * 0.2, -ox, -oz);
    hang(title(d.a.name, '', ink(d.b), 2.4), d.x + ox * 0.2, 3.55, d.z + oz * 0.2, ox, oz);
  }
  // 1~4관 뒤쪽 벽 가운데에 방 이름 (로비에서 문 너머로 보인다). 4관은 뒤에 문이 있어 문 위 표지로 대신한다
  for (const R of ROOMS) {
    const [ox, oz] = R.out;
    const [ln, ls] = R.name.split(' · ');
    if (R.back) continue;
    const many = R.ids.length > 10;
    const t = title(ls, ln, ink(R), many ? 2.1 : 2.5);
    hang(t, R.cx + ox * (S - 0.02), many ? 3.35 : 2.15, R.cz + oz * (S - 0.02), -ox, -oz);
  }
  // 로비 북쪽 벽: 제목과 안내도
  const lw = LOBBY.cz - S + 0.17;
  hang(title('도트 갤러리', `전시실 ${ROOMS.length}곳 · 작품 ${ROOMS.reduce((n, R) => n + R.ids.length, 0)}점`, ink(LOBBY), 3.0), -3.75, 2.15, lw, 0, 1);
  const map = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.9 * 0.8), decal({ map: mapTex(), toneMapped: false }));
  hang(map, 3.75, 1.75, lw, 0, 1);

  // 화분: 로비 네 모서리, 5관 안쪽 두 모서리
  for (const [i, [px, pz]] of [[-1, -1], [1, -1], [-1, 1], [1, 1]].entries()) plant(LOBBY.cx + px * (S - 0.7), LOBBY.cz + pz * (S - 0.7), i);
  const R5 = ROOMS[4];
  for (const zs of [-1, 1]) plant(R5.cx + R5.out[0] * (S - 0.7), R5.cz + zs * (S - 0.7), 8 + zs);

  scene.add(new THREE.HemisphereLight('#fff3e2', '#3a2c20', 0.55));
}

// 벽에 붙는 평면(그림자, 빛, 글씨)이 벽과 겹쳐 깜빡이지 않도록 앞으로 당겨 그린다
function decal(opts) {
  return new THREE.MeshBasicMaterial({ depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, ...opts });
}

// 로비 안내도 (위가 북쪽)
function mapTex() {
  return canvasTex(800, 640, (g, W, H) => {
    g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, W, H);
    g.strokeStyle = '#3b2c21'; g.lineWidth = 6; g.strokeRect(3, 3, W - 6, H - 6);
    g.fillStyle = '#3a2c22'; g.font = `700 40px ${FONT}`; g.textAlign = 'left'; g.fillText('안내도', 36, 62);
    const cell = 150, x0 = W / 2 - cell * 2, z0 = 110;          // x: -30..18m, z: -18..18m
    const px = (x) => x0 + ((x + 30) / 12) * cell, pz = (z) => z0 + ((z + 18) / 12) * cell;
    const draw = (sp, label, sub) => {
      const x = px(sp.cx - S), y = pz(sp.cz - S);
      g.fillStyle = sp.dark ? '#3a3f48' : '#e4dccd';
      g.fillRect(x + 3, y + 3, cell - 6, cell - 6);
      g.fillStyle = sp.dark ? '#f1ede6' : '#3a2c22'; g.textAlign = 'center';
      g.font = `700 34px ${FONT}`; g.fillText(label, x + cell / 2, y + cell / 2 + (sub ? -4 : 12));
      if (sub) {
        let fs = 22;
        do { g.font = `500 ${fs}px ${FONT}`; fs -= 1; } while (g.measureText(sub).width > cell - 16 && fs > 12);
        g.fillText(sub, x + cell / 2, y + cell / 2 + 30);
      }
    };
    draw(LOBBY, '로비', '지금 여기');
    for (const R of ROOMS) { const [n, s] = R.name.split(' · '); draw(R, n, s); }
  });
}

function plant(x, z, seed) {
  const r = rand(100 + seed * 7);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.2, 0.5, 20),
    new THREE.MeshStandardMaterial({ color: '#d9d2c6', roughness: 0.7 }));
  pot.position.set(x, 0.25, z);
  scene.add(pot);
  // 산세베리아처럼 곧게 뻗은 잎
  const greens = ['#2f5a34', '#3d6e3c', '#4f7f44', '#36633a'].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, side: THREE.DoubleSide }));
  const edge = new THREE.MeshStandardMaterial({ color: '#b9b36a', roughness: 0.6 });
  for (let i = 0; i < 14; i++) {
    const hgt = 0.6 + r() * 0.65;
    const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.055, hgt, 4, 1), i % 5 === 0 ? edge : greens[i % greens.length]);
    leaf.scale.z = 0.28;
    const ang = r() * Math.PI * 2, rad = r() * 0.12;
    leaf.position.set(x + Math.cos(ang) * rad, 0.48 + hgt / 2, z + Math.sin(ang) * rad);
    leaf.rotation.set((r() - 0.5) * 0.35, r() * Math.PI, (r() - 0.5) * 0.35);
    scene.add(leaf);
  }
  const soil = new THREE.Mesh(new THREE.CircleGeometry(0.24, 20), new THREE.MeshStandardMaterial({ color: '#2a1e16', roughness: 1 }));
  soil.rotation.x = -Math.PI / 2; soil.position.set(x, 0.47, z);
  scene.add(soil);
  colliders.push({ x0: x - 0.35, x1: x + 0.35, z0: z - 0.35, z1: z + 0.35 });
}

// ---------------------------------------------------------------------------
// 작품과 액자
// ---------------------------------------------------------------------------
const arts = [];         // {data, tex, mesh, group, center, normal, size, room}
const pickables = [];
let POOL, SHADOW;

function placard(idx, a) {
  const t = textTex(512, 256, (g, W, H) => {
    g.fillStyle = '#f6f3ee'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#9a8f82'; g.font = `600 30px ${FONT}`; g.fillText(String(idx + 1).padStart(2, '0'), 34, 62);
    g.fillStyle = '#231c16'; g.font = `700 46px ${FONT}`; g.fillText(a.title, 34, 128);
    g.fillStyle = '#7c7166'; g.font = `400 28px ${FONT}`;
    if (a.credit) {
      g.fillText(`${a.credit.author}`, 34, 178);
      g.fillText(a.credit.url ? `${a.credit.license} · OpenGameArt.org` : a.credit.license, 34, 214);
    } else {
      g.fillText(`도트 애니메이션 · ${a.w}×${a.h}`, 34, 178);
      g.fillText(`${a.frames}프레임 · 2026`, 34, 214);
    }
  });
  return new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshStandardMaterial({ map: t, roughness: 0.8 }));
}

function makeArt(a, idx, slot, room) {
  const aspect = a.w / a.h;
  const area = room >= 2 ? 2.1 : 1.75;   // 3·4관은 해상도가 높아 조금 크게 건다
  const h = Math.sqrt(area / aspect);
  const w = h * aspect;
  const style = FRAME_STYLES[idx % FRAME_STYLES.length];
  const matB = w > 1.4 ? 0.14 : 0.12;   // 매트(흰 여백)
  const fw = 0.075, depth = 0.06;
  const OW = w + matB * 2, OH = h + matB * 2;

  const g = new THREE.Group();
  const frameMat = new THREE.MeshStandardMaterial({ color: style.color, metalness: style.metal, roughness: style.rough });
  const matMat = new THREE.MeshStandardMaterial({ color: '#f3efe7', roughness: 0.95 });
  const back = new THREE.Mesh(new THREE.BoxGeometry(OW, OH, 0.02), matMat);
  back.position.z = 0.02; g.add(back);
  const bars = [
    [OW + fw * 2, fw, 0, OH / 2 + fw / 2], [OW + fw * 2, fw, 0, -OH / 2 - fw / 2],
    [fw, OH, -OW / 2 - fw / 2, 0], [fw, OH, OW / 2 + fw / 2, 0],
  ];
  for (const [bw, bh, bx, by] of bars) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, depth), frameMat);
    m.position.set(bx, by, depth / 2);
    g.add(m);
  }
  // 매트 안쪽 얇은 그림자 테두리
  const lip = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.024, h + 0.024), new THREE.MeshBasicMaterial({ color: '#2a241e', polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }));
  lip.position.z = 0.0305; g.add(lip);

  // 스프라이트 시트 텍스처
  const tex = a.tex;
  tex.colorSpace = THREE.SRGBColorSpace;
  // 받은 움짤은 크기를 줄였으므로 부드럽게, 직접 그린 도트는 또렷하게
  tex.magFilter = a.smooth ? THREE.LinearFilter : THREE.NearestFilter;
  // 큰 시트는 밉맵을 만들지 않아 메모리를 아낀다 (휴대폰 대비)
  const big = a.w * a.cols * a.h * a.rows > 1.2e6;
  tex.generateMipmaps = !big;
  tex.minFilter = big ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter;
  tex.anisotropy = maxAniso;
  tex.repeat.set(1 / a.cols, 1 / a.rows);
  const art = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }));
  art.position.z = 0.032;
  art.userData.idx = idx;
  g.add(art);

  // 벽에 지는 부드러운 그림자, 조명 빛 웅덩이
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(OW + 0.5, OH + 0.5),
    decal({ alphaMap: SHADOW, color: '#000000', transparent: true, opacity: ROOMS[room].dark ? 0.5 : 0.32 }));
  sh.position.set(0.03, -0.07, 0.004); g.add(sh);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(OW + 1.6, OH + 2.0),
    decal({ map: POOL, transparent: true, opacity: ROOMS[room].dark ? 0.5 : 0.55, blending: THREE.AdditiveBlending }));
  pool.position.set(0, 0.35, 0.002); g.add(pool);

  // 명판
  const pc = placard(idx, a);
  pc.position.set(OW / 2 + fw + 0.32, -0.42, 0.006);
  g.add(pc);

  const n = new THREE.Vector3(...slot.n);
  const p = new THREE.Vector3(...slot.p);
  g.position.copy(p);
  g.rotation.y = Math.atan2(n.x, n.z);
  scene.add(g);

  // 천장 스포트 조명 기구
  const fixturePos = p.clone().addScaledVector(n, 1.25); fixturePos.y = ROOM_H - 0.28;
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 0.22, 16),
    new THREE.MeshStandardMaterial({ color: ROOMS[room].dark ? '#d8d8d8' : '#1d1d1d', metalness: 0.6, roughness: 0.35 }));
  head.position.copy(fixturePos);
  head.lookAt(p.x, p.y + 0.3, p.z);
  head.rotateX(Math.PI / 2);
  scene.add(head);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.22, 8), head.material);
  stem.position.set(fixturePos.x, ROOM_H - 0.11, fixturePos.z);
  scene.add(stem);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.055, 16), new THREE.MeshBasicMaterial({ color: '#fff3d6', toneMapped: false }));
  lens.position.copy(fixturePos).addScaledVector(new THREE.Vector3(p.x, p.y + 0.3, p.z).sub(fixturePos).normalize(), 0.112);
  lens.lookAt(p.x, p.y + 0.3, p.z);
  scene.add(lens);

  pickables.push(art);
  const center = p.clone().addScaledVector(n, 0.032);
  arts.push({ data: a, tex, mat: art.material, mesh: art, group: g, center, normal: n, size: [OW + fw * 2, OH + fw * 2], room, idx });
}

function buildTracks() {
  // 벽을 따라 달린 조명 레일 (전시실마다)
  for (const R of ROOMS) {
    const mat = new THREE.MeshStandardMaterial({ color: R.dark ? '#cfcfcf' : '#222222', metalness: 0.5, roughness: 0.4 });
    const { cx, cz } = R;
    box(S * 2 - 1.2, 0.04, 0.05, mat, cx, ROOM_H - 0.02, cz - S + 1.25);
    box(S * 2 - 1.2, 0.04, 0.05, mat, cx, ROOM_H - 0.02, cz + S - 1.25);
    box(0.05, 0.04, S * 2 - 2.5, mat, cx - S + 1.25, ROOM_H - 0.02, cz);
    box(0.05, 0.04, S * 2 - 2.5, mat, cx + S - 1.25, ROOM_H - 0.02, cz);
  }
}

// 휴대폰 메모리를 아끼려고, 지금 있는 곳에서 가까운 전시실(방 중심끼리 20m 안쪽)의 그림만 GPU에 올려 둔다.
// 로비에서는 1~4관, 4관에서는 로비 쪽 방들과 5관. 먼 전시실 그림은 어두운 빈 텍스처로 바꿔 두고, 가까워지면 다시 올린다.
const FAR_TEX = new THREE.DataTexture(new Uint8Array([40, 40, 44, 255]), 1, 1);
FAR_TEX.needsUpdate = true;
let residentRoom = -1;
function updateResidency() {
  const r = roomAt(state.pos.x, state.pos.z);
  if (r === residentRoom) return;
  residentRoom = r;
  const here = spaceOf(r);
  for (const a of arts) {
    const R = ROOMS[a.room];
    const near = Math.hypot(R.cx - here.cx, R.cz - here.cz) < 20;
    if (near && a.mat.map !== a.tex) a.mat.map = a.tex;
    else if (!near && a.mat.map === a.tex) { a.mat.map = FAR_TEX; a.tex.dispose(); }
  }
}

function setFrame(a, t) {
  const d = a.data;
  const i = Math.floor(t * d.fps) % d.frames;
  const c = i % d.cols, r = Math.floor(i / d.cols);
  a.tex.offset.set(c / d.cols, 1 - (r + 1) / d.rows);
}

// ---------------------------------------------------------------------------
// 불러오기
// ---------------------------------------------------------------------------
let ART_LIST = [];
const sheetOf = (a) => a.sheet || `${a.id}_sheet.png`;
async function load() {
  const res = await fetch('art/art.json', { cache: 'no-cache' });
  const list = await res.json();
  const byId = Object.fromEntries(list.map((a) => [a.id, a]));
  ART_LIST = ROOMS.flatMap((R) => R.ids.map((id) => byId[id]).filter(Boolean));

  const manager = new THREE.LoadingManager();
  manager.onProgress = (_u, done, total) => { $('bar').style.width = `${(done / total) * 100}%`; };
  const loader = new THREE.TextureLoader(manager);
  await Promise.all(ART_LIST.map((a) => new Promise((ok, fail) => {
    loader.load(`art/${sheetOf(a)}`, (t) => { a.tex = t; ok(); }, undefined, fail);
  })));

  POOL = poolTex();
  SHADOW = shadowTex();
  buildRooms();
  buildTracks();
  let k = 0;
  for (let r = 0; r < ROOMS.length; r++) {
    const slots = slotsFor(r);
    ROOMS[r].ids.forEach((id, j) => {
      const a = byId[id];
      if (a) makeArt(a, k++, slots[j], r);
    });
  }
  buildList();
  // 셰이더를 미리 컴파일해 첫 움직임이 끊기지 않게
  renderer.compile(scene, camera);
  $('enter').textContent = '입장하기';
  $('enter').classList.add('ready');
}

// ---------------------------------------------------------------------------
// 조작
// ---------------------------------------------------------------------------
const state = {
  pos: new THREE.Vector3(0, EYE, 4.5),   // 로비 남쪽에서 1관(북쪽)을 바라보며 시작
  yaw: 0, pitch: 0.02,
  keys: new Set(), stick: { x: 0, y: 0 },
  walk: 0, mode: 'walk', focus: -1, tween: null, shift: 0, shiftTarget: 0,
};

addEventListener('keydown', (e) => {
  if (e.target && e.target.tagName === 'INPUT') return;
  const k = e.key.toLowerCase();
  if (k === 'escape') { closeInfo(); closeList(); return; }
  if (state.mode === 'focus') {
    if (k === 'arrowright') { e.preventDefault(); return step(1); }
    if (k === 'arrowleft') { e.preventDefault(); return step(-1); }
  }
  if (['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift', 'q', 'e'].includes(k)) {
    if (k.startsWith('arrow')) e.preventDefault();
    state.keys.add(k);
    if (state.mode === 'focus' && k !== 'shift') closeInfo();
  }
});
addEventListener('keyup', (e) => state.keys.delete(e.key.toLowerCase()));
addEventListener('blur', () => state.keys.clear());

// 화면 끌기(둘러보기)와 탭(작품 선택)
let look = null;
canvas.addEventListener('pointerdown', (e) => {
  if (look) return;
  look = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now(), moved: 0 };
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener('pointermove', (e) => {
  if (!look || e.pointerId !== look.id) return;
  const dx = e.clientX - look.x, dy = e.clientY - look.y;
  look.x = e.clientX; look.y = e.clientY;
  look.moved = Math.max(look.moved, Math.hypot(e.clientX - look.x0, e.clientY - look.y0));
  if (look.moved < 6) return;
  if (state.mode === 'focus') closeInfo();
  if (state.tween) return;
  const k = e.pointerType === 'touch' ? 0.0062 : 0.0042;
  state.yaw += dx * k;
  state.pitch = THREE.MathUtils.clamp(state.pitch + dy * k, -1.1, 1.1);
});
const endLook = (e) => {
  if (!look || e.pointerId !== look.id) return;
  const tap = look.moved < 8 && performance.now() - look.t0 < 400;
  look = null;
  if (tap && e.type === 'pointerup') pickAt(e.clientX, e.clientY);
};
canvas.addEventListener('pointerup', endLook);
canvas.addEventListener('pointercancel', endLook);

// 조이스틱
const stickEl = $('stick'), knob = stickEl.querySelector('i');
let stickId = null;
function stickMove(e) {
  const r = stickEl.getBoundingClientRect();
  let x = e.clientX - (r.left + r.width / 2), y = e.clientY - (r.top + r.height / 2);
  const max = r.width * 0.36, len = Math.hypot(x, y);
  if (len > max) { x *= max / len; y *= max / len; }
  knob.style.transform = `translate(${x}px, ${y}px)`;
  state.stick.x = x / max; state.stick.y = y / max;
}
stickEl.addEventListener('pointerdown', (e) => {
  stickId = e.pointerId; stickEl.setPointerCapture(e.pointerId);
  if (state.mode === 'focus') closeInfo();
  stickMove(e); e.preventDefault();
});
stickEl.addEventListener('pointermove', (e) => { if (e.pointerId === stickId) stickMove(e); });
const stickEnd = (e) => {
  if (e.pointerId !== stickId) return;
  stickId = null; state.stick.x = state.stick.y = 0; knob.style.transform = '';
};
stickEl.addEventListener('pointerup', stickEnd);
stickEl.addEventListener('pointercancel', stickEnd);

// 작품 고르기
const ray = new THREE.Raycaster();
const ndc = new THREE.Vector2();
function hitAt(cx, cy, maxDist = 30) {
  ndc.set((cx / innerWidth) * 2 - 1, -(cy / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  ray.far = maxDist;
  const hit = ray.intersectObjects([...pickables, ...occluders], false)[0];
  if (!hit || hit.object.userData.idx === undefined) return -1;
  return hit.object.userData.idx;
}
function pickAt(x, y) {
  const i = hitAt(x, y);
  if (i >= 0) focusArt(i);
}


// ---------------------------------------------------------------------------
// 작품 감상 모드
// ---------------------------------------------------------------------------
const info = $('info');

function focusArt(i) {
  const a = arts[i];
  // 다른 방의 작품이면 벽을 뚫고 날아가지 않도록 그 방 안쪽으로 먼저 옮긴다
  if (roomAt(state.pos.x, state.pos.z) !== a.room) {
    const near = a.center.clone().addScaledVector(a.normal, 3.2);
    near.y = EYE;
    state.pos.copy(near);
    state.yaw = Math.atan2(a.normal.x, a.normal.z);
  }
  state.mode = 'focus'; state.focus = i;
  showInfo(a);
  const vh = innerHeight;
  const ph = Math.min(info.offsetHeight + 24, vh * 0.6);   // 아래 정보 패널
  const top = 56;                                          // 위쪽 버튼
  const avail = Math.max(0.25, (vh - ph - top) / vh);
  const tanH = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const [ow, oh] = a.size;
  let D = Math.max(oh / (0.88 * avail * 2 * tanH), ow / (0.88 * 2 * tanH * camera.aspect));
  D = THREE.MathUtils.clamp(D, 1.1, 4.8);
  const to = a.center.clone().addScaledVector(a.normal, D);
  to.y = a.center.y;
  // 시선은 그림 정면 그대로 두고, 화면의 중심만 위로 옮겨 패널에 가리지 않게 한다
  state.shiftTarget = (ph - top) / 2;
  const dir = a.center.clone().sub(to);
  startTween(to, Math.atan2(-dir.x, -dir.z), 0, 0.9);
}

function startTween(to, yaw, pitch, dur) {
  let dy = yaw - state.yaw;
  dy = Math.atan2(Math.sin(dy), Math.cos(dy));
  state.tween = { from: state.pos.clone(), to, y0: state.yaw, y1: state.yaw + dy, p0: state.pitch, p1: pitch, t: 0, dur };
}

function showInfo(a) {
  const d = a.data;
  $('infoNo').textContent = `${String(a.idx + 1).padStart(2, '0')} / ${arts.length} · ${ROOMS[a.room].name}`;
  $('infoTitle').textContent = d.title;
  $('infoDesc').textContent = d.desc;
  const file = d.file || `${d.id}.gif`;
  const ext = file.split('.').pop();
  $('infoMeta').textContent = d.file
    ? `원본 ${d.gifW}×${d.gifH} · ${d.frames}프레임 · 내려받기는 받은 원본 그대로`
    : `도트 ${d.w}×${d.h} · ${d.frames}프레임 · 내려받기 GIF ${d.gifW}×${d.gifH}`;
  const cr = $('infoCredit');
  cr.textContent = '';
  if (d.credit && !d.credit.url) {
    cr.textContent = `${d.credit.author} · 사용자가 보내 준 작품`;
  } else if (d.credit) {
    cr.append(`원작: ${d.credit.author} · ${d.credit.license} · `);
    const link = document.createElement('a');
    link.href = d.credit.url; link.target = '_blank'; link.rel = 'noopener';
    link.textContent = '출처 보기';
    cr.append(link);
  } else {
    cr.textContent = '이 갤러리를 위해 코드로 직접 그린 작품';
  }
  const dl = $('dlBtn');
  dl.href = `art/${file}`;
  dl.setAttribute('download', `dot-gallery-${file}`);
  dl.textContent = `${ext.toUpperCase()} 내려받기`;
  info.classList.add('on');
  document.body.classList.add('focus');
  $('hint').classList.remove('on');
}
function closeInfo() {
  if (state.mode !== 'focus') return;
  state.mode = 'walk'; state.focus = -1; state.shiftTarget = 0;
  info.classList.remove('on');
  document.body.classList.remove('focus');
}
function step(dir) {
  if (state.focus < 0) return;
  focusArt((state.focus + dir + arts.length) % arts.length);
}
$('prevBtn').addEventListener('click', () => step(-1));
$('nextBtn').addEventListener('click', () => step(1));
$('closeBtn').addEventListener('click', closeInfo);

// ---------------------------------------------------------------------------
// 작품 목록
// ---------------------------------------------------------------------------
const thumbs = [];
function buildList() {
  const grid = $('grid');
  ART_LIST.forEach((a, i) => {
    const b = document.createElement('button');
    b.className = 'item';
    const th = document.createElement('div');
    th.className = 'thumb';
    th.style.aspectRatio = `${a.w} / ${a.h}`;
    if (a.w >= a.h) th.style.width = '100%'; else th.style.height = '100%';
    const tb = document.createElement('div');
    tb.className = 'tbox';
    tb.append(th);
    th.style.backgroundImage = `url(art/${sheetOf(a)})`;
    th.style.backgroundSize = `${a.cols * 100}% ${a.rows * 100}%`;
    const name = document.createElement('span');
    name.textContent = `${String(i + 1).padStart(2, '0')}  ${a.title}`;
    const sm = document.createElement('small');
    const room = ROOMS.findIndex((R) => R.ids.includes(a.id));
    sm.textContent = ROOMS[room].name + (a.credit ? ` · ${a.credit.author}` : '');
    b.append(tb, name, sm);
    b.addEventListener('click', () => { closeList(); jumpTo(i); });
    grid.append(b);
    thumbs.push({ el: th, a });
  });
}
let listTimer = 0;
function openList() {
  $('list').classList.add('on');
  const t0 = performance.now();
  const tick = () => {
    const t = (performance.now() - t0) / 1000;
    for (const { el, a } of thumbs) {
      const i = Math.floor(t * a.fps) % a.frames;
      const c = i % a.cols, r = Math.floor(i / a.cols);
      el.style.backgroundPosition = `${a.cols > 1 ? (c / (a.cols - 1)) * 100 : 0}% ${a.rows > 1 ? (r / (a.rows - 1)) * 100 : 0}%`;
    }
  };
  tick();
  listTimer = setInterval(tick, 90);
}
function closeList() { $('list').classList.remove('on'); clearInterval(listTimer); }
$('listBtn').addEventListener('click', openList);
$('listClose').addEventListener('click', closeList);
$('helpBtn').addEventListener('click', () => {
  const intro = $('intro');
  $('enter').textContent = '계속 보기';
  intro.classList.remove('hide');
});

function jumpTo(i) {
  focusArt(i);   // 다른 방이면 focusArt가 그 방으로 먼저 옮긴다
}

// ---------------------------------------------------------------------------
// 이동과 충돌
// ---------------------------------------------------------------------------
const R_BODY = 0.38;
function blocked(x, z) {
  // 방 안쪽(벽에서 몸 반지름만큼 떨어진 곳)이거나 문을 지나는 통로면 걸을 수 있다
  let free = false;
  for (const sp of SPACES) {
    if (Math.abs(x - sp.cx) < S - R_BODY && Math.abs(z - sp.cz) < S - R_BODY) { free = true; break; }
  }
  if (!free) {
    const open = DOOR_HALF - TRIM - R_BODY, depth = 0.19 + R_BODY + 0.05;
    for (const d of DOORS) {
      const along = d.o[0] === 0;
      const t = along ? x - d.x : z - d.z, n = along ? z - d.z : x - d.x;
      if (Math.abs(t) < open && Math.abs(n) < depth) { free = true; break; }
    }
  }
  if (!free) return true;
  for (const c of colliders) {
    if (x > c.x0 - R_BODY && x < c.x1 + R_BODY && z > c.z0 - R_BODY && z < c.z1 + R_BODY) return true;
  }
  return false;
}

function update(dt) {
  if (state.tween) {
    const tw = state.tween;
    tw.t = Math.min(1, tw.t + dt / tw.dur);
    const k = tw.t < 0.5 ? 4 * tw.t ** 3 : 1 - (-2 * tw.t + 2) ** 3 / 2;
    state.pos.lerpVectors(tw.from, tw.to, k);
    state.yaw = tw.y0 + (tw.y1 - tw.y0) * k;
    state.pitch = tw.p0 + (tw.p1 - tw.p0) * k;
    if (tw.t >= 1) state.tween = null;
  } else {
    const K = state.keys;
    let f = (K.has('w') || K.has('arrowup') ? 1 : 0) - (K.has('s') || K.has('arrowdown') ? 1 : 0) - state.stick.y;
    let sx = (K.has('d') ? 1 : 0) - (K.has('a') ? 1 : 0) + state.stick.x;
    if (state.mode === 'walk') {
      state.yaw += ((K.has('arrowleft') || K.has('q') ? 1 : 0) - (K.has('arrowright') || K.has('e') ? 1 : 0)) * 1.9 * dt;
    }
    const len = Math.hypot(f, sx);
    if (len > 1) { f /= len; sx /= len; }
    const speed = (K.has('shift') ? 3.6 : 2.1) * dt;
    const fx = -Math.sin(state.yaw), fz = -Math.cos(state.yaw);
    const rx = Math.cos(state.yaw), rz = -Math.sin(state.yaw);
    const mx = (fx * f + rx * sx) * speed, mz = (fz * f + rz * sx) * speed;
    if (mx || mz) {
      if (!blocked(state.pos.x + mx, state.pos.z)) state.pos.x += mx;
      if (!blocked(state.pos.x, state.pos.z + mz)) state.pos.z += mz;
      state.walk += Math.hypot(mx, mz) * 5.5;
      // 걸으면서 자연스럽게 눈높이로 돌아온다
      state.pos.y += (EYE - state.pos.y) * Math.min(1, dt * 4);
      state.pitch += (0 - state.pitch) * Math.min(1, dt * 0.8);
    }
  }
  state.shift += (state.shiftTarget - state.shift) * Math.min(1, dt * 5);
  if (Math.abs(state.shift) > 0.5) camera.setViewOffset(innerWidth, innerHeight, 0, state.shift, innerWidth, innerHeight);
  else if (camera.view && camera.view.enabled) camera.clearViewOffset();
  camera.position.copy(state.pos);
  if (state.mode === 'walk' && !state.tween) camera.position.y += Math.sin(state.walk) * 0.018;
  camera.rotation.set(-state.pitch, state.yaw, 0, 'YXZ');
}

// ---------------------------------------------------------------------------
// 화면 가운데 작품 안내
// ---------------------------------------------------------------------------
const hint = $('hint'), reticle = $('reticle');
let lastHint = -2, hintTimer = 0;
function updateHint(dt) {
  hintTimer += dt;
  if (hintTimer < 0.12) return;
  hintTimer = 0;
  let i = -1;
  if (state.mode === 'walk' && !state.tween) i = hitAt(innerWidth / 2, innerHeight / 2, 6.5);
  reticle.classList.toggle('on', i >= 0);
  if (i !== lastHint) {
    lastHint = i;
    if (i >= 0) hint.textContent = `${isTouch ? '탭' : '클릭'}해서 감상 · ${arts[i].data.title}`;
    hint.classList.toggle('on', i >= 0);
  }
  const rn = spaceOf(roomAt(state.pos.x, state.pos.z)).name;
  if ($('roomName').textContent !== rn) $('roomName').textContent = rn;
}

// ---------------------------------------------------------------------------
// 시작
// ---------------------------------------------------------------------------
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

$('enter').addEventListener('click', () => {
  $('intro').classList.add('hide');
  canvas.focus();
});

let elapsed = 0, last = performance.now();
function loop() {
  const now = performance.now();
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  elapsed += dt;
  update(dt);
  updateResidency();
  for (const a of arts) setFrame(a, elapsed);
  updateHint(dt);
  renderer.render(scene, camera);
}

// 시험용: ?still=초 를 주면 시계를 고정하고 한 장만 그린다
window.__gallery = { state, arts, focusArt, tick: (dt) => update(dt), render: (t) => { elapsed = t; update(0); updateResidency(); for (const a of arts) setFrame(a, t); renderer.render(scene, camera); } };

load().then(() => {
  update(0);
  if (!new URLSearchParams(location.search).has('still')) renderer.setAnimationLoop(loop);
  else window.__gallery.render(0);
}).catch((err) => {
  $('enter').textContent = '불러오기 실패. 새로고침해 주세요';
  console.error(err);
});
