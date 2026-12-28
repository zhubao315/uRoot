import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readZip, safeZipPath, writeZip, ZIP_LIMITS } from './zip';

test('zip round-trip preserves paths and contents', async () => {
  const entries = [
    { path: 'people/P000001-a.md', bytes: new TextEncoder().encode('---\nid: P000001\n---\n') },
    { path: '_meta/uRoot-vault.yml', bytes: new TextEncoder().encode('schema_version: "1.0"\n') },
  ];
  const buffer = writeZip(entries).buffer as ArrayBuffer;
  const result = await readZip(buffer);
  assert.equal(result.fileCount, 2);
  assert.deepEqual(result.entries.map((e) => e.path), entries.map((e) => e.path));
  assert.deepEqual(result.entries[0].bytes, entries[0].bytes);
});

test('zip rejects path traversal and absolute paths', () => {
  assert.throws(() => safeZipPath('../evil.md'), /路径穿越/);
  assert.throws(() => safeZipPath('/etc/passwd'), /不安全路径/);
  assert.throws(() => safeZipPath('C:\\Windows\\evil.md'), /不安全路径/);
  assert.equal(safeZipPath('a\\b\\c.md'), 'a/b/c.md');
});

test('zip rejects empty and corrupted archives', async () => {
  await assert.rejects(() => readZip(new Uint8Array([1, 2, 3]).buffer as ArrayBuffer), /不是有效的 ZIP/);
});

test('zip limits are conservative', () => {
  assert.equal(ZIP_LIMITS.maxFiles, 10_000);
  assert.equal(ZIP_LIMITS.maxTotalBytes, 24 * 1024 * 1024);
  assert.equal(ZIP_LIMITS.maxFileBytes, 256 * 1024);
});
