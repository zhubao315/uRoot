/**
 * Touch / pointer gesture state machine for the Family Atlas tree canvas (0.0.3).
 * Independently implemented; pure functions, no DOM listener side effects.
 * Design reference: Strom's mobile-first PWA interaction model (design only,
 * no upstream code copied). Multi-touch behaviour remains pending real-device
 * verification; the pure state machine is unit-tested here.
 */

export type Viewport = { scale: number; tx: number; ty: number };

export const GESTURE_LIMITS = {
  minScale: 0.6,
  maxScale: 2.4,
  maxPan: 480,
  longPressMs: 500,
  doubleTapMs: 320,
  tapSlopPx: 10,
} as const;

export const INITIAL_VIEWPORT: Viewport = { scale: 1, tx: 0, ty: 0 };

export function clampViewport(v: Viewport): Viewport {
  const scale = Math.min(GESTURE_LIMITS.maxScale, Math.max(GESTURE_LIMITS.minScale, v.scale));
  const tx = Math.min(GESTURE_LIMITS.maxPan, Math.max(-GESTURE_LIMITS.maxPan, v.tx));
  const ty = Math.min(GESTURE_LIMITS.maxPan, Math.max(-GESTURE_LIMITS.maxPan, v.ty));
  return { scale, tx, ty };
}

/** Zoom around an optional focal point (cx, cy) so the point stays fixed. */
export function zoomViewport(
  v: Viewport,
  factor: number,
  focus?: { cx: number; cy: number },
): Viewport {
  const scale = Math.min(GESTURE_LIMITS.maxScale, Math.max(GESTURE_LIMITS.minScale, v.scale * factor));
  const ratio = scale / v.scale;
  if (!focus) return clampViewport({ scale, tx: v.tx, ty: v.ty });
  return clampViewport({
    scale,
    tx: focus.cx - (focus.cx - v.tx) * ratio,
    ty: focus.cy - (focus.cy - v.ty) * ratio,
  });
}

export function panViewport(v: Viewport, dx: number, dy: number): Viewport {
  return clampViewport({ ...v, tx: v.tx + dx, ty: v.ty + dy });
}

export function resetViewport(): Viewport {
  return { ...INITIAL_VIEWPORT };
}

/** Distance between two pointer/touch points, used for pinch scaling. */
export function pinchDistance(
  a: { x: number; y: number },
  b: { x: number; y: number },
): number {
  return Math.hypot(a.x - b.x, a.y - b.y);
}

/** Midpoint of two pointer/touch points, used as the pinch focal point. */
export function pinchCenter(
  a: { x: number; y: number },
  b: { x: number; y: number },
): { cx: number; cy: number } {
  return { cx: (a.x + b.x) / 2, cy: (a.y + b.y) / 2 };
}

/** Compute a pinch zoom factor from a start/current pair of distances. */
export function pinchFactor(startDistance: number, currentDistance: number): number {
  if (startDistance <= 0) return 1;
  return currentDistance / startDistance;
}

export type GestureKind = 'tap' | 'double-tap' | 'long-press' | 'pan' | 'pinch' | 'none';

/**
 * Stateless tap classifier: decide whether a completed pointer sequence is a
 * tap, double-tap, or long-press based on movement, duration and last tap time.
 */
export function classifyTap(args: {
  movedPx: number;
  durationMs: number;
  nowMs: number;
  lastTapMs: number | null;
}): GestureKind {
  if (args.movedPx > GESTURE_LIMITS.tapSlopPx) return 'none';
  if (args.durationMs >= GESTURE_LIMITS.longPressMs) return 'long-press';
  if (
    args.lastTapMs !== null &&
    args.nowMs - args.lastTapMs <= GESTURE_LIMITS.doubleTapMs
  ) {
    return 'double-tap';
  }
  return 'tap';
}
