// Multi-workspace local store with optional AES-GCM encryption and lossless
// migration from schemaVersion:1 (single unencrypted `current` workspace).
import type { AtlasData } from './gedcom';
import { decryptPayload, encryptPayload, parseUrootBackup, type UrootBackup } from './crypto';

const DATABASE_NAME = 'uroot-family-atlas-local';
const DATABASE_VERSION = 2; // v1 -> v2: multi-workspace
const STORE_NAME = 'workspace';
const LEGACY_KEY = 'current';

export type WorkspaceMeta = {
  workspace_id: string;
  name: string;
  schema_version: string;
  import_source: string;
  created_at: string;
  last_accessed_at: string;
  encrypted: boolean;
  backed_up_at: string | null;
};

export type WorkspaceRecord = {
  key: string; // `ws:<workspace_id>`
  kind: 'workspace';
  schemaVersion: 2;
  meta: WorkspaceMeta;
  atlas?: AtlasData; // present when unencrypted
  encryptedPayload?: UrootBackup; // present when encrypted (JSON of AtlasData)
};

export type LegacyRecord = {
  key: typeof LEGACY_KEY;
  schemaVersion: 1;
  savedAt: string;
  atlas: AtlasData;
};

function openDatabase(): Promise<IDBDatabase> {
  if (typeof indexedDB === 'undefined') return Promise.reject(new Error('此浏览器不支持本地数据库。'));
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DATABASE_NAME, DATABASE_VERSION);
    let settled = false;
    request.onupgradeneeded = () => {
      const database = request.result;
      if (!database.objectStoreNames.contains(STORE_NAME)) {
        database.createObjectStore(STORE_NAME, { keyPath: 'key' });
      }
      // v1 records are kept intact during upgrade; migrated lazily on first read.
    };
    request.onsuccess = () => {
      if (settled) request.result.close();
      else { settled = true; resolve(request.result); }
    };
    request.onerror = () => {
      if (settled) return;
      settled = true;
      reject(request.error ?? new Error('无法打开本地数据库。'));
    };
    request.onblocked = () => {
      if (settled) return;
      settled = true;
      reject(new Error('本地数据库正在被其他页面占用，请关闭其他 Family Atlas 标签页后重试。'));
    };
  });
}

function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null;
}

function makeId(): string {
  const c = (globalThis as unknown as { crypto?: { randomUUID?: () => string } }).crypto;
  return `ws-${c?.randomUUID ? c.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`}`;
}

function allRecords(): Promise<unknown[]> {
  return openDatabase().then((database) => new Promise((resolve, reject) => {
    const tx = database.transaction(STORE_NAME, 'readonly');
    const request = tx.objectStore(STORE_NAME).getAll();
    request.onsuccess = () => resolve(request.result as unknown[]);
    request.onerror = () => reject(request.error ?? new Error('无法读取工作区列表。'));
    tx.oncomplete = () => database.close();
    tx.onerror = () => { database.close(); reject(tx.error ?? new Error('读取工作区列表出错。')); };
  }));
}

function putRecord(record: WorkspaceRecord): Promise<void> {
  return openDatabase().then((database) => new Promise((resolve, reject) => {
    const tx = database.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).put(record);
    tx.oncomplete = () => { database.close(); resolve(); };
    tx.onerror = () => { database.close(); reject(tx.error ?? new Error('保存工作区失败。')); };
    tx.onabort = () => { database.close(); reject(tx.error ?? new Error('保存工作区已中止。')); };
  }));
}

function deleteRecord(key: string): Promise<void> {
  return openDatabase().then((database) => new Promise((resolve, reject) => {
    const tx = database.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).delete(key);
    tx.oncomplete = () => { database.close(); resolve(); };
    tx.onerror = () => { database.close(); reject(tx.error ?? new Error('删除工作区失败。')); };
  }));
}

/** Losslessly migrate a v1 single `current` record into a v2 workspace (keeps the old record). */
export async function migrateLegacyIfNeeded(): Promise<WorkspaceMeta | null> {
  const records = await allRecords();
  const legacy = records.find((r) => isRecord(r) && r.key === LEGACY_KEY && r.schemaVersion === 1) as LegacyRecord | undefined;
  if (!legacy || !isRecord(legacy.atlas)) return null;
  const existing = records.find((r) => isRecord(r) && r.kind === 'workspace' && isRecord(r.meta) && (r.meta as Record<string, unknown>).import_source === 'legacy-v1') as WorkspaceRecord | undefined;
  if (existing && isRecord(existing.meta)) return existing.meta;
  const now = new Date().toISOString();
  const meta: WorkspaceMeta = {
    workspace_id: makeId(),
    name: legacy.atlas.fileName || '从旧版迁移的工作区',
    schema_version: '1.0',
    import_source: 'legacy-v1',
    created_at: legacy.savedAt || now,
    last_accessed_at: now,
    encrypted: false,
    backed_up_at: null,
  };
  await putRecord({ key: `ws:${meta.workspace_id}`, kind: 'workspace', schemaVersion: 2, meta, atlas: legacy.atlas });
  return meta;
}

export async function listWorkspaces(): Promise<WorkspaceMeta[]> {
  await migrateLegacyIfNeeded();
  const records = await allRecords();
  return records
    .filter((r): r is WorkspaceRecord => isRecord(r) && r.kind === 'workspace' && r.schemaVersion === 2 && isRecord(r.meta))
    .map((r) => r.meta)
    .sort((a, b) => b.last_accessed_at.localeCompare(a.last_accessed_at));
}

export async function getWorkspace(id: string, password?: string): Promise<{ meta: WorkspaceMeta; atlas: AtlasData } | null> {
  const records = await allRecords();
  const rec = records.find((r) => isRecord(r) && r.key === `ws:${id}`) as WorkspaceRecord | undefined;
  if (!rec || rec.kind !== 'workspace') return null;
  let atlas: AtlasData | undefined = rec.atlas;
  if (rec.encryptedPayload) {
    if (!password) throw new Error('该工作区已加密，请输入解锁口令。');
    atlas = JSON.parse(await decryptPayload(rec.encryptedPayload, password)) as AtlasData;
  }
  if (!atlas) return null;
  const meta = { ...rec.meta, last_accessed_at: new Date().toISOString() };
  await putRecord({ ...rec, meta });
  return { meta, atlas };
}

export async function saveWorkspace(
  atlas: AtlasData,
  opts: { id?: string; name?: string; password?: string; backedUpAt?: string | null } = {},
): Promise<WorkspaceMeta> {
  const existing = opts.id ? await getRecord(opts.id) : null;
  const now = new Date().toISOString();
  const encrypt = Boolean(opts.password);
  const meta: WorkspaceMeta = {
    workspace_id: opts.id || existing?.meta.workspace_id || makeId(),
    name: opts.name || existing?.meta.name || atlas.fileName || '未命名研究项目',
    schema_version: '1.0',
    import_source: existing?.meta.import_source || (atlas.importKind === 'vault' ? 'vault' : 'gedcom'),
    created_at: existing?.meta.created_at || now,
    last_accessed_at: now,
    encrypted: encrypt,
    backed_up_at: opts.backedUpAt !== undefined ? opts.backedUpAt : existing?.meta.backed_up_at || null,
  };
  const record: WorkspaceRecord = {
    key: `ws:${meta.workspace_id}`,
    kind: 'workspace',
    schemaVersion: 2,
    meta,
    atlas: encrypt ? undefined : atlas,
    encryptedPayload: encrypt ? await encryptPayload(JSON.stringify(atlas), opts.password!, meta.schema_version) : undefined,
  };
  await putRecord(record);
  return meta;
}

async function getRecord(id: string): Promise<WorkspaceRecord | null> {
  const records = await allRecords();
  const rec = records.find((r) => isRecord(r) && r.key === `ws:${id}`) as WorkspaceRecord | undefined;
  return rec && rec.kind === 'workspace' ? rec : null;
}

export async function deleteWorkspace(id: string): Promise<void> {
  await deleteRecord(`ws:${id}`);
}

/** Delete only the legacy v1 `current` record (keeps v2 workspaces intact). */
export async function deleteLegacyWorkspace(): Promise<void> {
  await deleteRecord(LEGACY_KEY);
}

/** Export an encrypted .uroot backup from a workspace's AtlasData. */
export async function exportEncryptedBackup(atlas: AtlasData, password: string): Promise<string> {
  return JSON.stringify(await encryptPayload(JSON.stringify(atlas), password, '1.0'), null, 2);
}

/** Import a .uroot backup, verify integrity, and optionally persist as a new workspace. */
export async function importEncryptedBackup(text: string, password: string, persist = false): Promise<AtlasData> {
  const backup = parseUrootBackup(text);
  const plaintext = await decryptPayload(backup, password);
  const atlas = JSON.parse(plaintext) as AtlasData;
  if (!isRecord(atlas) || !Array.isArray(atlas.people) || !Array.isArray(atlas.families)) {
    throw new Error('备份内容不是有效的 Family Atlas 数据结构。');
  }
  if (persist) await saveWorkspace(atlas, { name: `${atlas.fileName || '恢复的项目'}（加密恢复）`, password });
  return atlas;
}
