export type EvidenceSource = {
  id: string;
  title: string;
  note: string;
};

export type PersonEvent = {
  type: 'birth' | 'death' | 'residence' | 'other';
  label: string;
  date: string;
  place: string;
  sourceIds: string[];
};

export type Parentage = {
  familyId: string;
  relation: string;
  note: string;
  sourceIds: string[];
};

export type Person = {
  id: string;
  xref: string;
  name: string;
  rawName: string;
  alternateNames: string[];
  sex: string;
  livingStatus: 'living' | 'deceased' | 'unknown';
  events: PersonEvent[];
  sourceIds: string[];
  parentages: Parentage[];
  familyIds: string[];
  notes: string[];
  researchStatus?: string;
  evidenceTier?: string;
};

export type FamilyChild = {
  personId: string;
  relation: string;
  note: string;
  sourceIds: string[];
};

export type Family = {
  id: string;
  xref: string;
  partners: string[];
  children: FamilyChild[];
  marriageDate: string;
  marriagePlace: string;
  sourceIds: string[];
  notes: string[];
  relationshipType?: string;
  researchStatus?: string;
  evidenceTier?: string;
};

export type AtlasPlace = {
  id: string;
  title: string;
  names: string[];
  hierarchy: string[];
  modernMappings: string[];
  sourceIds: string[];
};

export type AtlasMigration = {
  id: string;
  title: string;
  personIds: string[];
  migrationType: string;
  date: string;
  fromPlace: string;
  toPlace: string;
  sourceIds: string[];
  note: string;
  researchStatus?: string;
  evidenceTier?: string;
};

export type AtlasData = {
  people: Person[];
  families: Family[];
  sources: EvidenceSource[];
  warnings: string[];
  fileName: string;
  originalText: string;
  recordCount: number;
  fictional: boolean;
  importKind?: 'gedcom' | 'vault';
  places?: AtlasPlace[];
  migrations?: AtlasMigration[];
  missingRequired?: string[];
};

type GedcomNode = {
  level: number;
  tag: string;
  value: string;
  xref: string | null;
  line: number;
  children: GedcomNode[];
};

type RawRecord = GedcomNode & { xref: string };

const LABELS: Record<string, string> = {
  BIRT: '出生',
  DEAT: '逝世',
  RESI: '居住',
  MARR: '婚姻',
  CHR: '受洗',
  BURI: '安葬',
  EVEN: '其他事件',
};

function children(node: GedcomNode, tag: string): GedcomNode[] {
  return node.children.filter((child) => child.tag === tag);
}

function first(node: GedcomNode, tag: string): GedcomNode | undefined {
  return children(node, tag)[0];
}

function pointer(value: string): string | null {
  const match = value.trim().match(/^@([^@]+)@$/);
  return match?.[1] ?? null;
}

function sourceRefs(node: GedcomNode): string[] {
  const refs: string[] = [];
  const visit = (current: GedcomNode) => {
    for (const child of current.children) {
      if (child.tag === 'SOUR') {
        const ref = pointer(child.value);
        if (ref && !refs.includes(ref)) refs.push(ref);
      }
      visit(child);
    }
  };
  visit(node);
  return refs;
}

function plainText(node: GedcomNode | undefined): string {
  if (!node) return '';
  let result = node.value;
  for (const child of node.children) {
    if (child.tag === 'CONT') result += `${result ? '\n' : ''}${child.value}`;
    else if (child.tag === 'CONC') result += child.value;
  }
  return result.trim();
}

function parseName(raw: string): string {
  const match = raw.match(/^(.*?)\/([^/]*)\/(.*)$/);
  if (!match) return raw.trim();
  const parts = [match[1].trim(), match[2].trim(), match[3].trim()].filter(Boolean);
  return parts.join(' ').replace(/\s+/g, ' ');
}

function eventOf(node: GedcomNode): PersonEvent {
  return {
    type: node.tag === 'BIRT' ? 'birth' : node.tag === 'DEAT' ? 'death' : node.tag === 'RESI' ? 'residence' : 'other',
    label: LABELS[node.tag] ?? node.tag,
    date: plainText(first(node, 'DATE')),
    place: plainText(first(node, 'PLAC')),
    sourceIds: sourceRefs(node),
  };
}

function relationshipOf(famc: GedcomNode): string {
  const explicit = plainText(first(famc, '_HRRL')).toLowerCase();
  if (explicit) return explicit;
  const pedi = plainText(first(famc, 'PEDI')).toUpperCase();
  const map: Record<string, string> = {
    BIRTH: 'biological',
    ADOPTED: 'adopted',
    FOSTER: 'foster',
    SEALING: 'lineage_designated',
    OTHER: 'unknown',
  };
  return map[pedi] ?? 'unknown';
}

function noteText(node: GedcomNode): string[] {
  return children(node, 'NOTE').map(plainText).filter(Boolean);
}

function researchMeta(notes: string[]) {
  const note = notes.find((item) => /\[uRoot:[^\]]+\]\s+status=/i.test(item));
  if (!note) return {};
  const status = note.match(/\bstatus=([a-z_]+)/i)?.[1];
  const evidenceTier = note.match(/\btier=([a-z_]+)/i)?.[1];
  return { ...(status ? { researchStatus: status } : {}), ...(evidenceTier ? { evidenceTier } : {}) };
}

function stableId(xref: string, prefix: string): string {
  return xref.startsWith(prefix) ? xref : `GEDCOM:${xref}`;
}

function parseNodes(text: string, warnings: string[]): GedcomNode[] {
  const records: GedcomNode[] = [];
  const stack: GedcomNode[] = [];
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/);

  for (let index = 0; index < lines.length; index += 1) {
    const rawLine = lines[index];
    if (!rawLine.trim()) continue;
    const match = rawLine.match(/^(\d+)\s+(?:(@[^@\s]+@)\s+)?([A-Za-z0-9_]+)(?:\s(.*))?$/);
    if (!match) {
      warnings.push(`第 ${index + 1} 行格式无法识别，已保留在原文件但未进入视图。`);
      continue;
    }

    const level = Number(match[1]);
    const node: GedcomNode = {
      level,
      xref: match[2] ? pointer(match[2]) : null,
      tag: match[3].toUpperCase(),
      value: match[4] ?? '',
      line: index + 1,
      children: [],
    };

    while (stack.length && stack[stack.length - 1].level >= level) stack.pop();
    if (level === 0) records.push(node);
    else if (stack.length) stack[stack.length - 1].children.push(node);
    else warnings.push(`第 ${index + 1} 行缺少上级记录。`);
    stack.push(node);
  }
  return records;
}

export function emptyAtlas(): AtlasData {
  return {
    people: [],
    families: [],
    sources: [],
    warnings: [],
    fileName: '尚未导入',
    originalText: '',
    recordCount: 0,
    fictional: false,
    importKind: 'gedcom',
    places: [],
    migrations: [],
  };
}

export function parseGedcom(text: string, fileName = '本地 GEDCOM'): AtlasData {
  const warnings: string[] = [];
  const records = parseNodes(text, warnings);
  const header = records.find((record) => record.tag === 'HEAD');
  const encoding = plainText(header ? first(header, 'CHAR') : undefined).toUpperCase();
  if (encoding && encoding !== 'UTF-8' && encoding !== 'UNICODE') {
    warnings.push(`文件声明编码为 ${encoding}；当前版本只安全解析 UTF-8。请先使用可信工具转换编码。`);
  }

  const allRecords = records.filter((record): record is RawRecord => Boolean(record.xref));
  const byXref = new Map<string, RawRecord>();
  for (const record of allRecords) {
    if (byXref.has(record.xref)) warnings.push(`发现重复记录 ID @${record.xref}@，视图采用首次出现的记录。`);
    else byXref.set(record.xref, record);
  }

  const sourceRecords = allRecords.filter((record) => record.tag === 'SOUR');
  const sources: EvidenceSource[] = sourceRecords.map((record) => ({
    id: stableId(record.xref, 'SRC'),
    title: plainText(first(record, 'TITL')) || plainText(first(record, 'NAME')) || `来源记录 @${record.xref}@`,
    note: noteText(record).join(' · '),
  }));
  const sourceIdByXref = new Map(sourceRecords.map((record) => [record.xref, stableId(record.xref, 'SRC')]));
  const mapSourceIds = (refs: string[]) => refs.map((ref) => sourceIdByXref.get(ref) ?? `GEDCOM:${ref}`);

  const familyRecords = allRecords.filter((record) => record.tag === 'FAM');
  const families: Family[] = familyRecords.map((record) => {
    const partners = [...children(record, 'HUSB'), ...children(record, 'WIFE'), ...children(record, 'PART')]
      .map((node) => pointer(node.value))
      .filter((value): value is string => Boolean(value));
    const marriage = first(record, 'MARR');
    const notes = noteText(record);
    const relationshipType = notes.find((note) => /关系类型[:：]/.test(note))?.match(/关系类型[:：]\s*([^；;]+)/)?.[1]?.trim();
    return {
      id: stableId(record.xref, 'FAM'),
      xref: record.xref,
      partners,
      children: children(record, 'CHIL').map((node) => ({
        personId: pointer(node.value) ?? node.value.trim(),
        relation: 'unknown',
        note: '',
        sourceIds: [],
      })),
      marriageDate: plainText(marriage ? first(marriage, 'DATE') : undefined),
      marriagePlace: plainText(marriage ? first(marriage, 'PLAC') : undefined),
      sourceIds: mapSourceIds(sourceRefs(record)),
      notes,
      ...(relationshipType ? { relationshipType } : {}),
      ...researchMeta(notes),
    };
  });
  const familyByXref = new Map(familyRecords.map((record) => [record.xref, record]));
  const personRecords = allRecords.filter((record) => record.tag === 'INDI');
  const people: Person[] = personRecords.map((record) => {
    const names = children(record, 'NAME').map(plainText).filter(Boolean);
    const rawName = names[0] ?? `未命名 @${record.xref}@`;
    const notes = noteText(record);
    const personFamilyNodes = [...children(record, 'FAMC'), ...children(record, 'FAMS')];
    const parentages = children(record, 'FAMC').map((famc) => {
      const familyXref = pointer(famc.value) ?? famc.value.trim();
      const familyRecord = familyByXref.get(familyXref);
      const familySources = familyRecord ? sourceRefs(familyRecord) : [];
      const refs = [...sourceRefs(famc), ...familySources];
      const uniqueRefs = [...new Set(refs)];
      return {
        familyId: stableId(familyXref, 'FAM'),
        relation: relationshipOf(famc),
        note: noteText(famc).join(' · '),
        sourceIds: mapSourceIds(uniqueRefs),
      };
    });
    const familyIds = [...new Set(personFamilyNodes.map((node) => pointer(node.value)).filter((value): value is string => Boolean(value)))];
    const events = record.children.filter((node) => ['BIRT', 'DEAT', 'RESI', 'CHR', 'BURI', 'EVEN'].includes(node.tag)).map(eventOf);
    const death = events.some((event) => event.type === 'death');
    const sourceIds = mapSourceIds(sourceRefs(record));
    for (const famc of children(record, 'FAMC')) {
      sourceIds.push(...parentages.find((item) => item.familyId === stableId(pointer(famc.value) ?? famc.value.trim(), 'FAM'))?.sourceIds ?? []);
    }
    const uniqueSourceIds = [...new Set(sourceIds)];

    return {
      id: stableId(record.xref, 'P'),
      xref: record.xref,
      name: parseName(rawName),
      rawName,
      alternateNames: names.slice(1).map(parseName),
      sex: plainText(first(record, 'SEX')) || 'U',
      livingStatus: death ? 'deceased' : 'unknown',
      events,
      sourceIds: uniqueSourceIds,
      parentages,
      familyIds,
      notes,
      ...researchMeta(notes),
    };
  });

  const personXrefs = new Set(personRecords.map((record) => record.xref));
  const personRecordByXref = new Map(personRecords.map((record) => [record.xref, record]));
  for (const family of families) {
    const rawFamily = familyRecords.find((record) => record.xref === family.xref);
    if (!rawFamily) continue;
    for (const member of family.partners) {
      if (!personXrefs.has(member)) warnings.push(`家庭 @${family.xref}@ 引用缺失的人物 @${member}@。`);
      else if (!children(personRecordByXref.get(member)!, 'FAMS').some((node) => pointer(node.value) === family.xref)) {
        warnings.push(`家庭 @${family.xref}@ 与人物 @${member}@ 的伴侣链接不互反；请人工复核。`);
      }
    }
    for (const child of family.children) {
      const member = child.personId;
      if (!personXrefs.has(member)) warnings.push(`家庭 @${family.xref}@ 引用缺失的人物 @${member}@。`);
      else if (!children(personRecordByXref.get(member)!, 'FAMC').some((node) => pointer(node.value) === family.xref)) {
        warnings.push(`家庭 @${family.xref}@ 与人物 @${member}@ 的子女链接不互反；请人工复核。`);
      }
    }
    for (const sourceRef of sourceRefs(rawFamily)) {
      if (!sourceIdByXref.has(sourceRef)) warnings.push(`家庭 @${family.xref}@ 引用缺失来源 @${sourceRef}@。`);
    }

    for (const child of family.children) {
      const personRecord = personRecords.find((record) => record.xref === child.personId);
      const famc = personRecord && children(personRecord, 'FAMC').find((node) => pointer(node.value) === family.xref);
      if (!famc) continue;
      child.relation = relationshipOf(famc);
      child.note = noteText(famc).join(' · ');
      child.sourceIds = mapSourceIds([...new Set([...sourceRefs(famc), ...sourceRefs(rawFamily)])]);
    }
  }

  for (const personRecord of personRecords) {
    for (const famc of children(personRecord, 'FAMC')) {
      const familyXref = pointer(famc.value);
      const familyRecord = familyXref ? familyByXref.get(familyXref) : undefined;
      if (!familyRecord) warnings.push(`人物 @${personRecord.xref}@ 引用缺失的父母家庭 ${famc.value}。`);
      else if (!children(familyRecord, 'CHIL').some((node) => pointer(node.value) === personRecord.xref)) {
        warnings.push(`人物 @${personRecord.xref}@ 与家庭 @${familyRecord.xref}@ 的 FAMC / CHIL 链接不互反；请人工复核。`);
      }
    }
    for (const fams of children(personRecord, 'FAMS')) {
      const familyXref = pointer(fams.value);
      const familyRecord = familyXref ? familyByXref.get(familyXref) : undefined;
      if (!familyRecord) warnings.push(`人物 @${personRecord.xref}@ 引用缺失的伴侣家庭 ${fams.value}。`);
      else if (![...children(familyRecord, 'HUSB'), ...children(familyRecord, 'WIFE'), ...children(familyRecord, 'PART')].some((node) => pointer(node.value) === personRecord.xref)) {
        warnings.push(`人物 @${personRecord.xref}@ 与家庭 @${familyRecord.xref}@ 的 FAMS / 伴侣链接不互反；请人工复核。`);
      }
    }
  }

  if (!people.length) throw new Error('没有找到 INDI 人物记录。请确认文件是 UTF-8 编码的 GEDCOM。');
  for (const record of allRecords) {
    for (const ref of sourceRefs(record)) {
      if (!sourceIdByXref.has(ref)) warnings.push(`记录 @${record.xref}@ 引用了缺失来源 @${ref}@。`);
    }
  }

  const allNotes = records.flatMap((record) => noteText(record));
  const fictional = /synthetic|fictional|虚构|示例数据/i.test(allNotes.join('\n'));
  if (!sources.length) warnings.push('文件没有 SOUR 来源记录；人物与关系将标记为未附来源。');
  if (people.some((person) => person.livingStatus === 'unknown')) {
    warnings.push('未发现死亡记录的人物按生存状态未知处理；本地显示不等于可公开分享或导出许可。');
  }

  return {
    people,
    families,
    sources,
    warnings: [...new Set(warnings)],
    fileName,
    originalText: text,
    recordCount: allRecords.length,
    fictional,
    importKind: 'gedcom',
    places: [],
    migrations: [],
  };
}

export function parseGedcomBytes(bytes: ArrayBuffer, fileName: string): AtlasData {
  const header = new TextDecoder('ascii').decode(bytes.slice(0, Math.min(bytes.byteLength, 8192)));
  if (/^1\s+CHAR\s+ANSEL\b/im.test(header)) {
    throw new Error('该 GEDCOM 使用 ANSEL 编码。为避免姓名乱码，本地导入器目前只支持 UTF-8。');
  }
  let text: string;
  try {
    text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch {
    throw new Error('文件不是有效 UTF-8。请先用可信的本地工具转换编码后再导入。');
  }
  return parseGedcom(text, fileName);
}

export function eventYear(date: string): number | null {
  const match = date.match(/\b((?:1[0-9]{3}|20[0-9]{2}|21[0-9]{2}))\b/);
  return match ? Number(match[1]) : null;
}

export function familyRelationLabel(relation: string): string {
  const labels: Record<string, string> = {
    biological: '亲生/生物学关系（原文件标记）',
    adopted: '收养关系（原文件标记）',
    foster: '寄养关系（原文件标记）',
    jisi: '嗣子/嗣女（原文件标记）',
    lineage_designated: '承祧/指定继承（原文件标记）',
    step: '继亲关系（原文件标记）',
    unknown: '关系类型未知',
  };
  return labels[relation] ?? `${relation}（原文件标记）`;
}

export function eventLabel(event: PersonEvent): string {
  return event.label;
}
