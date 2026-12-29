// Encrypted-only local persistence for DNA research data.
// DNA datasets are NEVER written to IndexedDB in plaintext: a password is
// required and the payload is encrypted with AES-GCM + PBKDF2 (crypto.ts).
import { decryptPayload, encryptPayload, type UrootBackup } from './crypto';
import { DNA_SCHEMA_VERSION, dnaRecordCount, emptyDnaDataset, type DNADataset } from './dna';

const DATABASE_NAME = 'uroot-dna-local';
const DATABASE_VERSION = 1;
const STORE_NAME = 'dna';
const RECORD_KEY = 'dna:current';

export type DnaStoreMeta = {
  schemaVersion: string;
  updatedAt: string;
  recordCount: number;
  encrypted: true;
};

type DnaStoreRecord = {
  key: string;
  kind: 'dna-dataset';
  schemaVersion: string;
  meta: DnaStoreMeta;
  encryptedPayload: UrootBackup;
};

function openDatabase(): Promise<IDBDatabase> {
  if (typeof indexedDB === 'undefined') return Promise.reject(new Error('此浏览器不支持本地数据库。'));
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DATABASE_NAME, DATABASE_VERSION);
    let settled = false;
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) db.createObjectStore(STORE_NAME, { keyPath: 'key' });
    };
    request.onsuccess = () => {
      if (settled) request.result.close();
      else { settled = true; resolve(request.result); }
    };
    request.onerror = () => {
      if (settled) return;
      settled = true;
      reject(request.error ?? new Error('无法打开 DNA 本地数据库。'));
    };
    request.onblocked = () => {
      if (settled) return;
      settled = true;
      reject(new Error('DNA 本地数据库正被其他页面占用，请关闭其他标签页后重试。'));
    };
  });
}

function readRecord(): Promise<DnaStoreRecord | null> {
  return openDatabase().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readonly');
    const req = tx.objectStore(STORE_NAME).get(RECORD_KEY);
    req.onsuccess = () => resolve((req.result as DnaStoreRecord | undefined) ?? null);
    req.onerror = () => reject(req.error ?? new Error('无法读取 DNA 本地记录。'));
    tx.oncomplete = () => db.close();
    tx.onerror = () => { db.close(); reject(tx.error ?? new Error('读取 DNA 本地记录出错。')); };
  }));
}

function putRecord(record: DnaStoreRecord): Promise<void> {
  return openDatabase().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).put(record);
    tx.oncomplete = () => { db.close(); resolve(); };
    tx.onerror = () => { db.close(); reject(tx.error ?? new Error('保存 DNA 数据失败。')); };
    tx.onabort = () => { db.close(); reject(tx.error ?? new Error('保存 DNA 数据已中止。')); };
  }));
}

function deleteRecord(): Promise<void> {
  return openDatabase().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).delete(RECORD_KEY);
    tx.oncomplete = () => { db.close(); resolve(); };
    tx.onerror = () => { db.close(); reject(tx.error ?? new Error('删除 DNA 数据失败。')); };
  }));
}

export function isValidDnaDataset(value: unknown): value is DNADataset {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return typeof v.schemaVersion === 'string'
    && Array.isArray(v.profiles) && Array.isArray(v.matches) && Array.isArray(v.segments)
    && Array.isArray(v.sharedMatches) && Array.isArray(v.haplogroups) && Array.isArray(v.clusters)
    && Array.isArray(v.triangulations) && Array.isArray(v.claims) && Array.isArray(v.consents)
    && Array.isArray(v.importReports);
}

/** Persist the DNA dataset encrypted. Refuses to save without a password. */
export async function saveEncryptedDna(dataset: DNADataset, password: string): Promise<DnaStoreMeta> {
  if (!password) throw new Error('DNA 数据必须加密保存：请输入加密口令，不会写入未加密的 IndexedDB。');
  if (!isValidDnaDataset(dataset)) throw new Error('DNA 数据结构无效，已拒绝保存。');
  if (dataset.schemaVersion !== DNA_SCHEMA_VERSION) throw new Error(`不支持的 DNA 数据版本 ${dataset.schemaVersion}。`);
  const meta: DnaStoreMeta = {
    schemaVersion: dataset.schemaVersion,
    updatedAt: dataset.updatedAt || new Date().toISOString(),
    recordCount: dnaRecordCount(dataset),
    encrypted: true,
  };
  const encryptedPayload = await encryptPayload(JSON.stringify({ ...dataset, updatedAt: meta.updatedAt }), password, dataset.schemaVersion);
  await putRecord({ key: RECORD_KEY, kind: 'dna-dataset', schemaVersion: dataset.schemaVersion, meta, encryptedPayload });
  return meta;
}

/** Decrypt and load the saved DNA dataset; rejects wrong password or tampering. */
export async function loadEncryptedDna(password: string): Promise<DNADataset> {
  if (!password) throw new Error('请输入解锁口令。');
  const record = await readRecord();
  if (!record) throw new Error('尚未保存加密 DNA 数据。');
  const plaintext = await decryptPayload(record.encryptedPayload, password);
  let parsed: unknown;
  try { parsed = JSON.parse(plaintext); } catch { throw new Error('DNA 数据解密后不是有效 JSON。'); }
  if (!isValidDnaDataset(parsed)) throw new Error('DNA 数据内容无效。');
  if (parsed.schemaVersion !== DNA_SCHEMA_VERSION) throw new Error(`不支持的 DNA 数据版本 ${parsed.schemaVersion}。`);
  return parsed;
}

export async function deleteDnaLocal(): Promise<void> {
  await deleteRecord();
}

export async function getDnaStoreMeta(): Promise<DnaStoreMeta | null> {
  try {
    const record = await readRecord();
    return record?.meta ?? null;
  } catch {
    return null;
  }
}

export function emptyEncryptedDna(): DNADataset {
  return emptyDnaDataset();
}
