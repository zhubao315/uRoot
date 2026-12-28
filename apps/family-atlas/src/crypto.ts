// Local encryption & versioned .uroot backup format.
// Uses Web Crypto API (AES-GCM 256 + PBKDF2 SHA-256) only — never custom crypto.
// Derived keys live only in memory; no plaintext key/password is persisted.

export const UROOT_FORMAT = 'uroot-encrypted-workspace';
export const UROOT_FORMAT_VERSION = 1;
export const KDF_ITERATIONS = 310_000;

export type UrootBackup = {
  format: typeof UROOT_FORMAT;
  format_version: number;
  schema_version: string;
  kdf: { algorithm: 'PBKDF2'; hash: 'SHA-256'; iterations: number; salt_b64: string };
  cipher: { algorithm: 'AES-GCM'; iv_b64: string };
  checksum: string;
  ciphertext_b64: string;
};

function subtle(): SubtleCrypto {
  const c = (globalThis as unknown as { crypto?: { subtle?: SubtleCrypto } }).crypto;
  if (!c?.subtle) {
    throw new Error('此环境不支持 Web Crypto（需要 HTTPS 或 localhost 安全上下文）；加密功能已禁用，不会降级为明文保存。');
  }
  return c.subtle;
}

function randomBytes(length: number): Uint8Array {
  const c = (globalThis as unknown as { crypto?: { getRandomValues?: (a: Uint8Array) => Uint8Array } }).crypto;
  if (!c?.getRandomValues) throw new Error('此环境不支持安全随机数生成器。');
  return c.getRandomValues(new Uint8Array(length));
}

function toB64(bytes: Uint8Array): string {
  let binary = '';
  for (const b of bytes) binary += String.fromCharCode(b);
  return btoa(binary);
}

function fromB64(value: string): Uint8Array {
  const binary = atob(value);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) out[i] = binary.charCodeAt(i);
  return out;
}

async function sha256Hex(text: string): Promise<string> {
  const digest = await subtle().digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

export async function deriveKey(password: string, salt: Uint8Array, iterations = KDF_ITERATIONS): Promise<CryptoKey> {
  const baseKey = await subtle().importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
  return subtle().deriveKey(
    { name: 'PBKDF2', salt: salt as BufferSource, iterations, hash: 'SHA-256' },
    baseKey,
    { name: 'AES-GCM', length: 256 },
    false,
    ['encrypt', 'decrypt'],
  );
}

/** Encrypt arbitrary plaintext bytes with a random salt & IV; returns a versioned .uroot object. */
export async function encryptPayload(plaintext: string, password: string, schemaVersion = '1.0'): Promise<UrootBackup> {
  if (!password) throw new Error('请输入加密口令。');
  const salt = randomBytes(16);
  const iv = randomBytes(12);
  const key = await deriveKey(password, salt);
  const ciphertext = await subtle().encrypt(
    { name: 'AES-GCM', iv: iv as BufferSource },
    key,
    new TextEncoder().encode(plaintext),
  );
  return {
    format: UROOT_FORMAT,
    format_version: UROOT_FORMAT_VERSION,
    schema_version: schemaVersion,
    kdf: { algorithm: 'PBKDF2', hash: 'SHA-256', iterations: KDF_ITERATIONS, salt_b64: toB64(salt) },
    cipher: { algorithm: 'AES-GCM', iv_b64: toB64(iv) },
    checksum: await sha256Hex(plaintext),
    ciphertext_b64: toB64(new Uint8Array(ciphertext)),
  };
}

/** Decrypt & verify a .uroot backup; rejects tampering, wrong password, or unsupported versions. */
export async function decryptPayload(backup: UrootBackup, password: string): Promise<string> {
  if (!backup || backup.format !== UROOT_FORMAT) throw new Error('不是有效的 .uroot 加密备份文件。');
  if (backup.format_version !== UROOT_FORMAT_VERSION) {
    throw new Error(`不支持的备份格式版本 ${backup.format_version}（当前支持 ${UROOT_FORMAT_VERSION}）。`);
  }
  if (backup.kdf?.algorithm !== 'PBKDF2' || backup.kdf?.hash !== 'SHA-256' || backup.cipher?.algorithm !== 'AES-GCM') {
    throw new Error('备份文件声明了不支持的加密算法。');
  }
  if (!Number.isInteger(backup.kdf.iterations) || backup.kdf.iterations < 100_000) {
    throw new Error('备份文件的密钥派生参数过弱或无效，已拒绝解密。');
  }
  const salt = fromB64(backup.kdf.salt_b64);
  const iv = fromB64(backup.cipher.iv_b64);
  if (salt.length !== 16 || iv.length !== 12) throw new Error('备份文件的 salt / IV 长度无效。');
  const key = await deriveKey(password, salt, backup.kdf.iterations);
  let plaintextBytes: ArrayBuffer;
  try {
    plaintextBytes = await subtle().decrypt(
      { name: 'AES-GCM', iv: iv as BufferSource },
      key,
      fromB64(backup.ciphertext_b64) as BufferSource,
    );
  } catch {
    throw new Error('解密失败：口令错误或文件已损坏。');
  }
  const plaintext = new TextDecoder('utf-8', { fatal: true }).decode(plaintextBytes);
  if ((await sha256Hex(plaintext)) !== backup.checksum) {
    throw new Error('备份完整性校验失败：内容可能被篡改。');
  }
  return plaintext;
}

export function parseUrootBackup(text: string): UrootBackup {
  try {
    const parsed: unknown = JSON.parse(text);
    if (typeof parsed !== 'object' || parsed === null) throw new Error('empty');
    return parsed as UrootBackup;
  } catch {
    throw new Error('不是有效的 .uroot JSON 备份文件。');
  }
}
