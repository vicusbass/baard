/** The middle of the part of a piece that is not covered by others, and how far it is from there to its edge. */
export interface Aim {
  id: string;
  x: number;
  y: number;
  r: number;
}

const STEP = 8;

function inside(x: number, y: number, polygon: number[][]) {
  let odd = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const [ax, ay] = polygon[i];
    const [bx, by] = polygon[j];
    if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) odd = !odd;
  }
  return odd;
}

/** Runs at build. Pieces are in painting order: a later one covers an earlier one. */
export function findAims(pieces: { id: string; points: string }[]): Aim[] {
  const polygons = pieces.map(({ points }) =>
    points.split(' ').map((point) => point.split(',').map(Number)),
  );
  const visible = polygons.map(() => [] as number[][]);
  const owner = new Map<string, number>();
  for (let x = 0; x <= 1600; x += STEP) {
    for (let y = 0; y <= 900; y += STEP) {
      const top = polygons.findLastIndex((polygon) => inside(x, y, polygon));
      owner.set(`${x},${y}`, top);
      if (top >= 0) visible[top].push([x, y]);
    }
  }
  return pieces.map(({ id }, piece) => {
    const edge: number[][] = [];
    for (const [x, y] of visible[piece]) {
      for (const [i, j] of [
        [STEP, 0],
        [-STEP, 0],
        [0, STEP],
        [0, -STEP],
      ]) {
        if (owner.get(`${x + i},${y + j}`) !== piece) edge.push([x + i, y + j]);
      }
    }
    let best: Aim = { id, x: 0, y: 0, r: 0 };
    for (const [x, y] of visible[piece]) {
      const r = Math.min(...edge.map(([i, j]) => Math.hypot(i - x, j - y))) - STEP / 2;
      if (r > best.r) best = { id, x, y, r };
    }
    return best;
  });
}

/**
 * The piece a finger meant. What is under it wins, unless a smaller piece is closer: every piece counts as
 * at least `reach` in radius. Also catches taps that land just beside the kit.
 */
export function pickTarget(
  aims: Aim[],
  x: number,
  y: number,
  under: string | undefined,
  reach: number,
) {
  const gap = (aim: Aim) => Math.hypot(aim.x - x, aim.y - y) - Math.max(aim.r, reach);
  const hit = aims.find(({ id }) => id === under);
  let best = hit;
  let least = hit ? Math.min(gap(hit), 0) : 0;
  for (const aim of aims) {
    if (hit && aim.r >= hit.r) continue;
    if (gap(aim) < least) {
      best = aim;
      least = gap(aim);
    }
  }
  return best?.id;
}
