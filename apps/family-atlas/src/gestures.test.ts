import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GESTURE_LIMITS,
  classifyTap,
  clampViewport,
  panViewport,
  pinchCenter,
  pinchDistance,
  pinchFactor,
  resetViewport,
  zoomViewport,
  type Viewport,
} from './gestures.ts';

test('clampViewport enforces scale and pan bounds', () => {
  assert.deepEqual(clampViewport({ scale: 99, tx: 9999, ty: -9999 }), {
    scale: GESTURE_LIMITS.maxScale,
    tx: GESTURE_LIMITS.maxPan,
    ty: -GESTURE_LIMITS.maxPan,
  });
  assert.deepEqual(clampViewport({ scale: 0.01, tx: 0, ty: 0 }), {
    scale: GESTURE_LIMITS.minScale,
    tx: 0,
    ty: 0,
  });
});

test('zoomViewport keeps focal point fixed', () => {
  const v: Viewport = { scale: 1, tx: 0, ty: 0 };
  const z = zoomViewport(v, 2, { cx: 100, cy: 50 });
  assert.equal(z.scale, 2);
  assert.equal(z.tx, -100);
  assert.equal(z.ty, -50);
});

test('panViewport clamps displacement', () => {
  const v = panViewport(resetViewport(), 5000, -5000);
  assert.equal(v.tx, GESTURE_LIMITS.maxPan);
  assert.equal(v.ty, -GESTURE_LIMITS.maxPan);
});

test('pinch geometry helpers', () => {
  const a = { x: 0, y: 0 };
  const b = { x: 30, y: 40 };
  assert.equal(pinchDistance(a, b), 50);
  assert.deepEqual(pinchCenter(a, b), { cx: 15, cy: 20 });
  assert.equal(pinchFactor(50, 100), 2);
  assert.equal(pinchFactor(0, 100), 1);
});

test('classifyTap distinguishes tap / double-tap / long-press / pan', () => {
  const base = { movedPx: 2, durationMs: 120, nowMs: 1000, lastTapMs: null };
  assert.equal(classifyTap(base), 'tap');
  assert.equal(classifyTap({ ...base, nowMs: 1200, lastTapMs: 1000 }), 'double-tap');
  assert.equal(classifyTap({ ...base, nowMs: 2000, lastTapMs: 1000 }), 'tap');
  assert.equal(classifyTap({ ...base, durationMs: 600 }), 'long-press');
  assert.equal(classifyTap({ ...base, movedPx: 40 }), 'none');
});
