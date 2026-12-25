import { parseDocument } from 'yaml';
import type { AtlasData, AtlasMigration, AtlasPlace, EvidenceSource, Family, FamilyChild, Person, PersonEvent } from './gedcom';

export type VaultMarkdownInput = { path: string; text: string };
export type VaultDirectoryFileHandle = { kind: 'file'; name: string; getFile(): Promise<File> };
export type VaultDirectoryHandle = {
  kind: 'directory';
  name: string;
  entries(): AsyncIterableIterator<[string, VaultDirectoryHandle | VaultDirectoryFileHandle]>;
};

const ENTITY_FOLDERS = new Set(['people', 'families', 'sources', 'places', 'migrations', 'events']);
const ENTITY_TYPES = new Set(['person', 'family', 'source', 'place', 'migration', 'event']);
const MAX_FILE_BYTES = 256 * 1024;
const MAX_TOTAL_BYTES = 24 * 1024 * 1024;
const MAX_FILE_COUNT = 10_000;
const ID_PATTERN = /^(?:P\d{6}|FAM\d{6}|SRC\d{4}|PLACE\d{4}|MIG\d{4}|EVT\d{4})$/;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function asList(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function stringValue(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function stringList(value: unknown): string[] {
  return asList(value).filter((item): item is string => typeof item === 'string');
}

function rawValue(value: unknown): string {
  if (typeof value === 'string') return value;
  if (isRecord(value)) return stringValue(value.raw);
  return '';
}

function rawPlace(value: unknown): string {
  return rawValue(value);
}

function sourceIds(value: unknown): string[] {
  return stringList(value);
}

function parseYaml(source: string, path: string): Record<string, unknown> {
  const document = parseDocument(source, { uniqueKeys: true, schema: 'core' });
  if (document.errors.length) {
    throw new Error(`${path}: YAML 无法解析：${document.errors[0].message}`);
  }
  const value: unknown = document.toJS({ maxAliasCount: 10 });
  if (!isRecord(value)) throw new Error(`${path}: frontmatter 必须是 YAML 对象。`);
  return value;
}

function splitFrontmatter(text: string, path: string): string | null {
  const normalized = text.replace(/^\uFEFF/, '');
  const lines = normalized.split(/\r?\n/);
  if (lines[0]?.trim() !== '---') return null;
  for (let index = 1; index < lines.length; index += 1) {
    if (lines[index].trim() === '---' || lines[index].trim() === '...') {
      return lines.slice(1, index).join('\n');
    }
  }
  throw new Error(`${path}: frontmatter 缺少结束标记。`);
}

function folderFor(path: string): string | null {
  const parts = path.replaceAll('\\', '/').split('/').filter(Boolean);
  return parts.find((part) => ENTITY_FOLDERS.has(part)) ?? null;
}

function safePath(path: string): boolean {
  return !path.startsWith('/') && !path.includes('\\') && !path.split('/').some((part) => part === '..' || part === '.');
}

function statusOf(meta: Record<string, unknown>): string | undefined {
  return typeof meta.status === 'string' ? meta.status : undefined;
}

function evidenceTierOf(meta: Record<string, unknown>): string | undefined {
  return typeof meta.evidence_tier === 'string' ? meta.evidence_tier : undefined;
}

function personDateEvent(type: 'birth' | 'death', label: string, date: unknown, place: unknown): PersonEvent | null {
  if (!date && !place) return null;
  return {
    type,
    label,
    date: rawValue(date),
    place: rawPlace(place),
    sourceIds: isRecord(date) ? sourceIds(date.source_ids) : [],
  };
}

function personEvents(meta: Record<string, unknown>): PersonEvent[] {
  const events = [
    personDateEvent('birth', '出生', meta.birth_date, meta.birth_place),
    personDateEvent('death', '逝世', meta.death_date, meta.death_place),
  ].filter((event): event is PersonEvent => Boolean(event));
  for (const residence of asList(meta.residence_places)) {
    if (!isRecord(residence)) continue;
    const place = rawPlace(residence);
    if (!place) continue;
    events.push({
      type: 'residence',
      label: '居住',
      date: rawValue(residence.date),
      place,
      sourceIds: sourceIds(residence.source_ids),
    });
  }
  return events;
}

function parsePerson(meta: Record<string, unknown>): Person | null {
  if (meta.entity_type !== 'person' || typeof meta.id !== 'string') return null;
  const name = isRecord(meta.name) ? meta.name : {};
  const variants = asList(name.variants).flatMap((variant) => isRecord(variant) && typeof variant.text === 'string' ? [variant.text] : []);
  const livingStatus = meta.living_status === 'deceased' || meta.living_status === 'living' ? meta.living_status : 'unknown';
  const title = stringValue(meta.title);
  const primary = stringValue(name.primary) || title || `未命名 ${meta.id}`;
  const events = personEvents(meta);
  const linkedSources = [...new Set([...sourceIds(meta.source_ids), ...events.flatMap((event) => event.sourceIds)])];
  return {
    id: meta.id,
    xref: meta.id,
    name: primary,
    rawName: stringValue(name.raw) || primary,
    alternateNames: variants,
    sex: meta.gender === 'male' ? 'M' : meta.gender === 'female' ? 'F' : meta.gender === 'other' ? 'O' : 'U',
    livingStatus,
    events,
    sourceIds: linkedSources,
    parentages: [],
    familyIds: stringList(meta.family_ids),
    notes: [],
    ...(statusOf(meta) ? { researchStatus: statusOf(meta) } : {}),
    ...(evidenceTierOf(meta) ? { evidenceTier: evidenceTierOf(meta) } : {}),
  };
}

function parseFamily(meta: Record<string, unknown>): Family | null {
  if (meta.entity_type !== 'family' || typeof meta.id !== 'string') return null;
  const children: FamilyChild[] = asList(meta.children).flatMap((entry) => {
    if (!isRecord(entry) || typeof entry.person_id !== 'string') return [];
    return [{
      personId: entry.person_id,
      relation: stringValue(entry.relation_type) || 'unknown',
      note: stringValue(entry.note),
      sourceIds: sourceIds(entry.source_ids),
    }];
  });
  const partners = asList(meta.partners).flatMap((entry) => isRecord(entry) && typeof entry.person_id === 'string' ? [entry.person_id] : []);
  const marriageDate = rawValue(meta.marriage_date);
  const marriagePlace = rawPlace(meta.marriage_place);
  const notes = [stringValue(meta.relationship_type), stringValue(meta.residence_type)].filter(Boolean);
  return {
    id: meta.id,
    xref: meta.id,
    partners,
    children,
    marriageDate,
    marriagePlace,
    sourceIds: sourceIds(meta.source_ids),
    notes,
    ...(typeof meta.relationship_type === 'string' ? { relationshipType: meta.relationship_type } : {}),
    ...(statusOf(meta) ? { researchStatus: statusOf(meta) } : {}),
    ...(evidenceTierOf(meta) ? { evidenceTier: evidenceTierOf(meta) } : {}),
  };
}

function parseSource(meta: Record<string, unknown>): EvidenceSource | null {
  if (meta.entity_type !== 'source' || typeof meta.id !== 'string') return null;
  const details = [
    stringValue(meta.citation),
    meta.repository ? `馆藏：${stringValue(meta.repository)}` : '',
    meta.call_number ? `档号：${stringValue(meta.call_number)}` : '',
    meta.source_type ? `类型：${stringValue(meta.source_type)}` : '',
    meta.reliability ? `来源性质：${stringValue(meta.reliability)}` : '',
  ].filter(Boolean);
  return { id: meta.id, title: stringValue(meta.title) || stringValue(meta.citation) || meta.id, note: details.join(' · ') };
}

function parsePlace(meta: Record<string, unknown>): AtlasPlace | null {
  if (meta.entity_type !== 'place' || typeof meta.id !== 'string') return null;
  const names = asList(meta.names).flatMap((item) => isRecord(item) && typeof item.text === 'string' ? [item.text] : []);
  const modernMappings = asList(meta.modern_mapping).flatMap((item) => {
    if (!isRecord(item)) return [];
    const name = stringValue(item.modern_name);
    const verification = stringValue(item.verification);
    const note = stringValue(item.note);
    return [name ? `${name}${verification ? ` · ${verification}` : ''}${note ? ` · ${note}` : ''}` : ''].filter(Boolean);
  });
  return {
    id: meta.id,
    title: stringValue(meta.title) || names[0] || meta.id,
    names,
    hierarchy: stringList(meta.historical_hierarchy),
    modernMappings,
    sourceIds: sourceIds(meta.source_ids),
  };
}

function parseMigration(meta: Record<string, unknown>): AtlasMigration | null {
  if (meta.entity_type !== 'migration' || typeof meta.id !== 'string') return null;
  return {
    id: meta.id,
    title: stringValue(meta.title) || meta.id,
    personIds: stringList(meta.person_ids),
    migrationType: stringValue(meta.migration_type) || 'unknown',
    date: rawValue(meta.date),
    fromPlace: rawPlace(meta.from_place),
    toPlace: rawPlace(meta.to_place),
    sourceIds: sourceIds(meta.source_ids),
    note: stringValue(meta.route_note),
    ...(statusOf(meta) ? { researchStatus: statusOf(meta) } : {}),
    ...(evidenceTierOf(meta) ? { evidenceTier: evidenceTierOf(meta) } : {}),
  };
}

function parseEvent(meta: Record<string, unknown>): { personIds: string[]; event: PersonEvent } | null {
  if (meta.entity_type !== 'event' || typeof meta.id !== 'string') return null;
  const place = rawPlace(meta.place);
  const description = stringValue(meta.description);
  return {
    personIds: stringList(meta.person_ids),
    event: {
      type: 'other',
      label: [stringValue(meta.event_type), description].filter(Boolean).join(' · ') || '家族事件',
      date: rawValue(meta.date),
      place,
      sourceIds: sourceIds(meta.source_ids),
    },
  };
}

function parseMetadata(source: string, path: string): Record<string, unknown> {
  return parseYaml(source, path);
}

export function parseVaultMarkdown(
  inputs: VaultMarkdownInput[],
  fileName = 'Obsidian Vault',
  options: { allowPartial?: boolean } = {},
): AtlasData {
  if (inputs.length > MAX_FILE_COUNT) throw new Error(`Vault 文件数量超过限制（${MAX_FILE_COUNT}）。`);
  let totalBytes = 0;
  const warnings: string[] = [];
  const entities: Array<{ path: string; meta: Record<string, unknown> }> = [];
  let vaultMetadata: Record<string, unknown> | null = null;
  const seenIds = new Map<string, string>();

  for (const input of inputs) {
    if (!safePath(input.path)) {
      warnings.push(`忽略不安全的本地路径：${input.path}`);
      continue;
    }
    const bytes = new TextEncoder().encode(input.text).byteLength;
    totalBytes += bytes;
    if (bytes > MAX_FILE_BYTES) {
      warnings.push(`${input.path}: 文件头超过 256 KB 限制，已跳过。`);
      continue;
    }
    if (totalBytes > MAX_TOTAL_BYTES) throw new Error('Vault 可读文件总量超过 24 MB 限制。');

    if (/(^|\/)uRoot-vault\.ya?ml$/i.test(input.path)) {
      vaultMetadata = parseMetadata(input.text, input.path);
      continue;
    }
    const yaml = splitFrontmatter(input.text, input.path);
    if (yaml === null) continue;
    const meta = parseYaml(yaml, input.path);
    const entityType = stringValue(meta.entity_type);
    if (!ENTITY_TYPES.has(entityType)) continue;
    const folder = folderFor(input.path);
    const expectedEntity: Record<string, string> = { people: 'person', families: 'family', sources: 'source', places: 'place', migrations: 'migration', events: 'event' };
    if (folder && expectedEntity[folder] !== entityType) {
      warnings.push(`${input.path}: 目录与 entity_type 不匹配，已跳过。`);
      continue;
    }
    if (typeof meta.id !== 'string' || !ID_PATTERN.test(meta.id)) {
      warnings.push(`${input.path}: 实体 ID 缺失或格式不受支持，已跳过。`);
      continue;
    }
    const previous = seenIds.get(meta.id);
    if (previous) throw new Error(`发现重复实体 ID ${meta.id}：${previous} 与 ${input.path}。为避免误合并，已停止导入。`);
    seenIds.set(meta.id, input.path);
    entities.push({ path: input.path, meta });
  }

  const people = entities.map(({ meta }) => parsePerson(meta)).filter((entity): entity is Person => Boolean(entity));
  const families = entities.map(({ meta }) => parseFamily(meta)).filter((entity): entity is Family => Boolean(entity));
  const sources = entities.map(({ meta }) => parseSource(meta)).filter((entity): entity is EvidenceSource => Boolean(entity));
  const places = entities.map(({ meta }) => parsePlace(meta)).filter((entity): entity is AtlasPlace => Boolean(entity));
  const migrations = entities.map(({ meta }) => parseMigration(meta)).filter((entity): entity is AtlasMigration => Boolean(entity));
  const eventRecords = entities.map(({ meta }) => parseEvent(meta)).filter((entity): entity is { personIds: string[]; event: PersonEvent } => Boolean(entity));

  const missingRequired: string[] = [];
  if (!people.length) missingRequired.push('人物 people/');
  if (!sources.length) missingRequired.push('来源 sources/');
  if (missingRequired.length && !options.allowPartial) {
    throw new Error(`未找到必要的 Vault 记录：${missingRequired.join('、')}。请选择 Vault 根目录，或分批添加对应文件夹中的 Markdown。`);
  }
  if (missingRequired.length) warnings.push(`尚缺必要的记录：${missingRequired.join('、')}。可继续添加其他 Markdown 文件。`);
  if (people.length && !families.length) warnings.push('未找到家庭记录；人物将显示为无家庭链接，不自动建立关系。');

  const personById = new Map(people.map((person) => [person.id, person]));
  const familyById = new Map(families.map((family) => [family.id, family]));
  const sourceIdSet = new Set(sources.map((source) => source.id));
  const placeIdSet = new Set(places.map((place) => place.id));
  const checkSourceRefs = (ids: string[], label: string) => {
    for (const id of ids) if (!sourceIdSet.has(id)) warnings.push(`${label}: 引用缺失来源 ${id}。`);
  };
  const checkPlaceRef = (value: unknown, label: string) => {
    if (!isRecord(value) || typeof value.place_id !== 'string' || !value.place_id) return;
    if (!placeIdSet.has(value.place_id)) warnings.push(`${label}: 引用缺失地点 ${value.place_id}。`);
  };
  for (const { path, meta } of entities) {
    const label = stringValue(meta.id) || path;
    checkSourceRefs(sourceIds(meta.source_ids), label);
    if (meta.entity_type === 'person') {
      checkPlaceRef(meta.birth_place, `${label}.birth_place`);
      checkPlaceRef(meta.death_place, `${label}.death_place`);
      if (isRecord(meta.birth_date)) checkSourceRefs(sourceIds(meta.birth_date.source_ids), `${label}.birth_date`);
      if (isRecord(meta.death_date)) checkSourceRefs(sourceIds(meta.death_date.source_ids), `${label}.death_date`);
      for (const residence of asList(meta.residence_places)) {
        checkPlaceRef(residence, `${label}.residence_places`);
        if (isRecord(residence)) checkSourceRefs(sourceIds(residence.source_ids), `${label}.residence_places`);
      }
    } else if (meta.entity_type === 'family') checkPlaceRef(meta.marriage_place, `${label}.marriage_place`);
    else if (meta.entity_type === 'migration') {
      checkPlaceRef(meta.from_place, `${label}.from_place`);
      checkPlaceRef(meta.to_place, `${label}.to_place`);
    } else if (meta.entity_type === 'event') checkPlaceRef(meta.place, `${label}.place`);
  }

  for (const family of families) {
    for (const partnerId of family.partners) {
      const person = personById.get(partnerId);
      if (!person) warnings.push(`${family.id}: 伴侣 ${partnerId} 不在已导入人物中。`);
      else if (!person.familyIds.includes(family.id)) warnings.push(`${family.id} 与 ${partnerId} 的 family_ids 不互反。`);
    }
    for (const child of family.children) {
      const person = personById.get(child.personId);
      if (!person) warnings.push(`${family.id}: 子女 ${child.personId} 不在已导入人物中。`);
      else {
        if (!person.familyIds.includes(family.id)) warnings.push(`${family.id} 与 ${child.personId} 的 family_ids 不互反。`);
        if (child.relation !== 'biological' && !child.note.trim()) warnings.push(`${family.id} → ${child.personId}: 非 biological 关系未附说明。`);
        person.parentages.push({
          familyId: family.id,
          relation: child.relation,
          note: child.note,
          sourceIds: child.sourceIds.length ? child.sourceIds : family.sourceIds,
        });
      }
    }
    for (const child of family.children) checkSourceRefs(child.sourceIds, `${family.id} → ${child.personId}`);
  }

  for (const person of people) {
    for (const familyId of person.familyIds) {
      const family = familyById.get(familyId);
      if (!family) warnings.push(`${person.id}: family_ids 引用了缺失家庭 ${familyId}。`);
      else if (![...family.partners, ...family.children.map((child) => child.personId)].includes(person.id)) {
        warnings.push(`${person.id} 与 ${familyId} 的家庭成员链接不互反。`);
      }
    }
    // Entity-level and claim-level sources were checked above; missing family links remain warnings only.
  }

  for (const eventRecord of eventRecords) {
    for (const personId of eventRecord.personIds) {
      const person = personById.get(personId);
      if (person) person.events.push(eventRecord.event);
      else warnings.push(`事件记录引用缺失人物 ${personId}。`);
    }
  }
  for (const migration of migrations) {
    for (const personId of migration.personIds) {
      if (!personById.has(personId)) warnings.push(`${migration.id}: 引用缺失人物 ${personId}。`);
    }
    // Migration source references are checked with the other entity frontmatter above.
  }

  const entitiesAreSynthetic = entities.length > 0 && entities.every(({ meta }) => meta.synthetic === true);
  const fictional = vaultMetadata?.fictional === true && typeof vaultMetadata.synthetic_marker === 'string' && Boolean(vaultMetadata.synthetic_marker.trim())
    || entitiesAreSynthetic;
  const unknownPeople = people.filter((person) => person.livingStatus === 'unknown' || person.livingStatus === 'living').length;
  if (unknownPeople) warnings.push(`${unknownPeople} 位人物为在世或生存状态未知；本地查看不代表可公开分享。`);
  if (!vaultMetadata) warnings.push('未找到 _meta/uRoot-vault.yml；隐私截止规则与 Vault 元数据未导入。');

  return {
    people,
    families,
    sources,
    warnings: [...new Set(warnings)],
    fileName,
    originalText: '',
    recordCount: entities.length,
    fictional,
    importKind: 'vault',
    places,
    migrations,
    missingRequired,
  };
}

export async function readMarkdownHead(file: File, path: string): Promise<VaultMarkdownInput> {
  const buffer = await file.slice(0, MAX_FILE_BYTES).arrayBuffer();
  let text: string;
  try {
    text = new TextDecoder('utf-8', { fatal: true }).decode(buffer);
  } catch {
    throw new Error(`${path}: 文件不是有效 UTF-8。`);
  }
  if (file.size > MAX_FILE_BYTES && !text.includes('\n---\n') && !text.includes('\r\n---\r\n')) {
    throw new Error(`${path}: frontmatter 超过 256 KB，已停止读取。`);
  }
  return { path, text };
}

export async function readVaultDirectory(root: VaultDirectoryHandle): Promise<{ files: VaultMarkdownInput[]; directoryName: string }> {
  const inputs: VaultMarkdownInput[] = [];
  let bytesRead = 0;
  let count = 0;
  for await (const [folderName, folder] of root.entries()) {
    if (folderName === '_meta' && folder.kind === 'directory') {
      for await (const [name, fileHandle] of folder.entries()) {
        if (fileHandle.kind !== 'file' || !/^uRoot-vault\.ya?ml$/i.test(name)) continue;
        count += 1;
        if (count > MAX_FILE_COUNT) throw new Error(`文件数量超过限制（${MAX_FILE_COUNT}）。`);
        const file = await fileHandle.getFile();
        bytesRead += Math.min(file.size, MAX_FILE_BYTES);
        if (bytesRead > MAX_TOTAL_BYTES) throw new Error('Vault 可读文件总量超过 24 MB 限制。');
        inputs.push(await readMarkdownHead(file, `_meta/${name}`));
      }
      continue;
    }
    if (!ENTITY_FOLDERS.has(folderName) || folder.kind !== 'directory') continue;
    for await (const [name, fileHandle] of folder.entries()) {
      if (fileHandle.kind !== 'file' || !/^(?:P\d{6}|FAM\d{6}|SRC\d{4}|PLACE\d{4}|MIG\d{4}|EVT\d{4})-.+\.md$/i.test(name)) continue;
      count += 1;
      if (count > MAX_FILE_COUNT) throw new Error(`文件数量超过限制（${MAX_FILE_COUNT}）。`);
      const file = await fileHandle.getFile();
      bytesRead += Math.min(file.size, MAX_FILE_BYTES);
      if (bytesRead > MAX_TOTAL_BYTES) throw new Error('Vault 可读文件总量超过 24 MB 限制。');
      inputs.push(await readMarkdownHead(file, `${folderName}/${name}`));
    }
  }
  return { files: inputs, directoryName: root.name };
}
