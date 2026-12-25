import type { AtlasData } from './gedcom';

const DATABASE_NAME = 'uroot-family-atlas-local';
const DATABASE_VERSION = 1;
const STORE_NAME = 'workspace';
const WORKSPACE_KEY = 'current';

export type StoredWorkspace = {
  key: typeof WORKSPACE_KEY;
  schemaVersion: 1;
  savedAt: string;
  atlas: AtlasData;
};

function openDatabase(): Promise<IDBDatabase> {
  if (typeof indexedDB === 'undefined') {
    return Promise.reject(new Error('此浏览器不支持本地数据库。'));
  }

  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DATABASE_NAME, DATABASE_VERSION);
    let settled = false;
    request.onupgradeneeded = () => {
      const database = request.result;
      if (!database.objectStoreNames.contains(STORE_NAME)) {
        database.createObjectStore(STORE_NAME, { keyPath: 'key' });
      }
    };
    request.onsuccess = () => {
      if (settled) request.result.close();
      else {
        settled = true;
        resolve(request.result);
      }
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

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function isStringArray(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string');
}

function isAtlasData(value: unknown): value is AtlasData {
  if (!isRecord(value)) return false;
  const peopleValid = Array.isArray(value.people) && value.people.every((person) => isRecord(person)
    && typeof person.id === 'string' && typeof person.xref === 'string' && typeof person.name === 'string'
    && typeof person.rawName === 'string' && typeof person.sex === 'string'
    && (person.livingStatus === 'living' || person.livingStatus === 'deceased' || person.livingStatus === 'unknown')
    && isStringArray(person.alternateNames) && isStringArray(person.sourceIds)
    && isStringArray(person.familyIds) && isStringArray(person.notes)
    && Array.isArray(person.events) && person.events.every((event) => isRecord(event)
      && typeof event.label === 'string' && typeof event.date === 'string' && typeof event.place === 'string'
      && isStringArray(event.sourceIds))
    && Array.isArray(person.parentages) && person.parentages.every((parentage) => isRecord(parentage)
      && typeof parentage.familyId === 'string' && typeof parentage.relation === 'string' && typeof parentage.note === 'string'
      && isStringArray(parentage.sourceIds)));
  const familiesValid = Array.isArray(value.families) && value.families.every((family) => isRecord(family)
    && typeof family.id === 'string' && typeof family.xref === 'string' && isStringArray(family.partners)
    && typeof family.marriageDate === 'string' && typeof family.marriagePlace === 'string'
    && isStringArray(family.sourceIds) && isStringArray(family.notes)
    && Array.isArray(family.children) && family.children.every((child) => isRecord(child)
      && typeof child.personId === 'string' && typeof child.relation === 'string' && typeof child.note === 'string'
      && isStringArray(child.sourceIds)));
  const sourcesValid = Array.isArray(value.sources) && value.sources.every((source) => isRecord(source)
    && typeof source.id === 'string' && typeof source.title === 'string' && typeof source.note === 'string');
  const placesValid = value.places === undefined || (Array.isArray(value.places) && value.places.every((place) => isRecord(place)
    && typeof place.id === 'string' && typeof place.title === 'string' && isStringArray(place.names)
    && isStringArray(place.hierarchy) && isStringArray(place.modernMappings) && isStringArray(place.sourceIds)));
  const migrationsValid = value.migrations === undefined || (Array.isArray(value.migrations) && value.migrations.every((migration) => isRecord(migration)
    && typeof migration.id === 'string' && typeof migration.title === 'string' && isStringArray(migration.personIds)
    && typeof migration.migrationType === 'string' && typeof migration.date === 'string'
    && typeof migration.fromPlace === 'string' && typeof migration.toPlace === 'string'
    && isStringArray(migration.sourceIds) && typeof migration.note === 'string'));

  return peopleValid && familiesValid && sourcesValid && placesValid && migrationsValid && isStringArray(value.warnings)
    && (value.missingRequired === undefined || isStringArray(value.missingRequired))
    && typeof value.fileName === 'string' && typeof value.originalText === 'string'
    && typeof value.recordCount === 'number' && typeof value.fictional === 'boolean'
    && (value.importKind === undefined || value.importKind === 'gedcom' || value.importKind === 'vault');
}

function isStoredWorkspace(value: unknown): value is StoredWorkspace {
  if (!isRecord(value)) return false;
  return value.key === WORKSPACE_KEY
    && value.schemaVersion === 1
    && typeof value.savedAt === 'string'
    && isAtlasData(value.atlas);
}

export async function loadWorkspace(): Promise<StoredWorkspace | null> {
  const database = await openDatabase();
  return new Promise((resolve, reject) => {
    const transaction = database.transaction(STORE_NAME, 'readonly');
    const request = transaction.objectStore(STORE_NAME).get(WORKSPACE_KEY);
    request.onsuccess = () => {
      const result: unknown = request.result;
      if (result == null) resolve(null);
      else if (isStoredWorkspace(result)) resolve(result);
      else reject(new Error('浏览器中的保存副本格式无法识别；为避免覆盖，已停止自动恢复。'));
    };
    request.onerror = () => reject(request.error ?? new Error('无法读取浏览器中的保存副本。'));
    transaction.oncomplete = () => database.close();
    transaction.onerror = () => {
      database.close();
      reject(transaction.error ?? new Error('读取浏览器保存副本时出错。'));
    };
    transaction.onabort = () => {
      database.close();
      reject(transaction.error ?? new Error('读取浏览器保存副本已中止。'));
    };
  });
}

export async function saveWorkspace(atlas: AtlasData): Promise<StoredWorkspace> {
  const database = await openDatabase();
  const record: StoredWorkspace = {
    key: WORKSPACE_KEY,
    schemaVersion: 1,
    savedAt: new Date().toISOString(),
    atlas,
  };
  return new Promise((resolve, reject) => {
    const transaction = database.transaction(STORE_NAME, 'readwrite');
    transaction.objectStore(STORE_NAME).put(record);
    transaction.oncomplete = () => {
      database.close();
      resolve(record);
    };
    transaction.onerror = () => {
      database.close();
      reject(transaction.error ?? new Error('无法保存到浏览器本地空间。'));
    };
    transaction.onabort = () => {
      database.close();
      reject(transaction.error ?? new Error('保存到浏览器本地空间已中止。'));
    };
  });
}

export async function deleteWorkspace(): Promise<void> {
  const database = await openDatabase();
  return new Promise((resolve, reject) => {
    const transaction = database.transaction(STORE_NAME, 'readwrite');
    transaction.objectStore(STORE_NAME).delete(WORKSPACE_KEY);
    transaction.oncomplete = () => {
      database.close();
      resolve();
    };
    transaction.onerror = () => {
      database.close();
      reject(transaction.error ?? new Error('无法删除浏览器中的保存副本。'));
    };
    transaction.onabort = () => {
      database.close();
      reject(transaction.error ?? new Error('删除浏览器保存副本已中止。'));
    };
  });
}
