import assert from 'node:assert/strict';
import { test } from 'node:test';
import { decryptPayload, encryptPayload, parseUrootBackup, UROOT_FORMAT } from './crypto';

test('encrypt/decrypt round-trip with integrity', async () => {
  const plaintext = JSON.stringify({ fileName: 'synthetic.ged', people: [{ id: 'P000001' }] });
  const backup = await encryptPayload(plaintext, 'correct horse battery staple');
  assert.equal(backup.format, UROOT_FORMAT);
  assert.equal(backup.format_version, 1);
  assert.equal(backup.kdf.iterations, 310_000);
  assert.equal(await decryptPayload(backup, 'correct horse battery staple'), plaintext);
});

test('wrong password is rejected', async () => {
  const backup = await encryptPayload('secret-family-data', 'right-pass');
  await assert.rejects(() => decryptPayload(backup, 'wrong-pass'), /口令错误|解密失败/);
});

test('tampered ciphertext fails integrity check', async () => {
  const backup = await encryptPayload('data', 'pass');
  const chars = backup.ciphertext_b64.split('');
  chars[0] = chars[0] === 'A' ? 'B' : 'A';
  backup.ciphertext_b64 = chars.join('');
  await assert.rejects(() => decryptPayload(backup, 'pass'), /解密失败|完整性/);
});

test('unsupported format version is rejected', async () => {
  const backup = await encryptPayload('data', 'pass');
  backup.format_version = 99;
  await assert.rejects(() => decryptPayload(backup, 'pass'), /不支持的备份格式版本/);
});

test('parseUrootBackup rejects malformed JSON', () => {
  assert.throws(() => parseUrootBackup('not json'), /不是有效的 .uroot/);
});
