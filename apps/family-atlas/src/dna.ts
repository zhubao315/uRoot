// uRoot DNA Research Data Layer — TypeScript deterministic core (schema 1.0).
// All cM / coordinate / overlap / clustering calculations are deterministic and
// versioned.  AI hypotheses stay at possible/unresolved and never auto-merge or
// write to the master vault.  Raw genotype files are rejected.

export const DNA_SCHEMA_VERSION = '1.0';
export const DNA_ENGINE_VERSION = '1.0.0';
export const ALGORITHM_VERSION = '1.0';
export const EXECUTION_MODE = 'local_deterministic_simulation';
export const RELATIONSHIP_REFERENCE_VERSION = 'isogg-shared-cm-screening-2024';
export const RELATIONSHIP_REFERENCE_SOURCE =
  'ISOGG Autosomal DNA statistics / Shared cM Project approximate ranges (screening envelope only; overlapping ranges are not probabilities)';
export const RELATIONSHIP_DISCLAIMER =
  '共享 cM 不能唯一确定亲属称谓，也不能当作概率；近亲繁殖、家谱坍缩与检测覆盖率都会让范围重叠。缺少可检测片段不能证明家谱关系不存在。';
export const DELETION_BOUNDARY =
  '本工作台只能删除此浏览器中由本应用保存的 DNA 研究数据与本地加密副本；无法删除检测平台、操作系统备份、浏览器历史记录或你已导出的外部文件。';

export const GENOME_BUILDS = ['GRCh37', 'GRCh38', 'T2T-CHM13', 'unknown'] as const;
export type GenomeBuild = (typeof GENOME_BUILDS)[number];

export const TEST_TYPES = ['autosomal', 'y_dna', 'mt_dna', 'x_dna', 'unknown'] as const;
export type DnaTestType = (typeof TEST_TYPES)[number];

export const PROVIDERS = ['uroot', 'ancestrydna', '23andme', 'myheritage', 'familytreedna', 'generic', 'unknown'] as const;
export type DnaProvider = (typeof PROVIDERS)[number];

export const RAW_GENOTYPE_EXTENSIONS = ['.vcf', '.bam', '.cram', '.fastq', '.fq', '.fasta', '.fa', '.sam', '.bed'];

export type RelationshipReferenceEntry = {
  relationship: string;
  labelZh: string;
  degree: number;
  minCm: number;
  maxCm: number;
  typicalCm: number;
};

export const RELATIONSHIP_REFERENCE: RelationshipReferenceEntry[] = [
  { relationship: 'parent_child', labelZh: '父母-子女', degree: 1, minCm: 3330, maxCm: 3720, typicalCm: 3485 },
  { relationship: 'full_sibling', labelZh: '全同胞', degree: 1, minCm: 2300, maxCm: 3400, typicalCm: 2613 },
  { relationship: 'half_sibling', labelZh: '半同胞', degree: 2, minCm: 1150, maxCm: 2300, typicalCm: 1736 },
  { relationship: 'grandparent', labelZh: '祖父母/外祖父母', degree: 2, minCm: 600, maxCm: 1700, typicalCm: 874 },
  { relationship: 'avuncular', labelZh: '叔伯姑舅姨与侄甥', degree: 2, minCm: 1300, maxCm: 2300, typicalCm: 1750 },
  { relationship: 'first_cousin', labelZh: '一代表亲（堂/表兄妹）', degree: 3, minCm: 400, maxCm: 1300, typicalCm: 866 },
  { relationship: 'first_cousin_once_removed', labelZh: '一代表亲隔一代', degree: 4, minCm: 200, maxCm: 850, typicalCm: 433 },
  { relationship: 'half_first_cousin', labelZh: '半一代表亲', degree: 4, minCm: 100, maxCm: 650, typicalCm: 290 },
  { relationship: 'second_cousin', labelZh: '二代表亲', degree: 5, minCm: 75, maxCm: 400, typicalCm: 229 },
  { relationship: 'second_cousin_once_removed', labelZh: '二代表亲隔一代', degree: 6, minCm: 40, maxCm: 250, typicalCm: 120 },
  { relationship: 'third_cousin', labelZh: '三代表亲', degree: 7, minCm: 20, maxCm: 120, typicalCm: 65 },
  { relationship: 'fourth_cousin', labelZh: '四代表亲', degree: 8, minCm: 10, maxCm: 70, typicalCm: 35 },
  { relationship: 'distant_relative', labelZh: '远亲/无法细分', degree: 9, minCm: 0, maxCm: 60, typicalCm: 20 },
];

export type ConsentStatus = 'granted' | 'limited' | 'withdrawn' | 'expired';

export type ConsentRecord = {
  consentId: string;
  subjectRef: string;
  provider: string;
  scope: string[];
  purpose: string;
  grantedAt: string;
  expiresAt?: string | null;
  status: ConsentStatus;
  withdrawnAt?: string | null;
  notes: string;
};

export type DNAProfile = {
  profileId: string;
  pseudonymousKitId: string;
  provider: DnaProvider;
  testType: DnaTestType;
  genomeBuild: GenomeBuild;
  ownerPersonRef?: string | null;
  dataVersion: string;
  importedAt: string;
  consentRef?: string | null;
  encryptionStatus: string;
  rawRetained: false;
  notes: string;
};

export type DNAMatch = {
  matchId: string;
  profileId: string;
  externalMatchId: string;
  displayAlias: string;
  totalSharedCm: number;
  segmentCount: number;
  largestSegmentCm: number;
  providerRelationshipRaw: string;
  sharedMatchRefs: string[];
  provider: DnaProvider;
  sourceArtifactSha256: string;
  importedAt: string;
  linkedPersonRef?: string | null;
  status: 'unreviewed' | 'in_review' | 'linked' | 'excluded';
  rawFields: Record<string, string>;
};

export type DNASegment = {
  segmentId: string;
  matchId: string;
  chromosome: string;
  startPosition: number;
  endPosition: number;
  startCm?: number | null;
  endCm?: number | null;
  snpCount?: number | null;
  genomeBuild: GenomeBuild;
  phase: '' | 'paternal' | 'maternal' | 'unknown';
  sourceRowRef: string;
  qualityStatus: 'unchecked' | 'valid' | 'warning' | 'rejected';
};

export type HaplogroupObservation = {
  observationId: string;
  profileId: string;
  lineageType: 'y_dna' | 'mt_dna';
  haplogroup: string;
  terminalSnp: string;
  markerDataReference: string;
  provider: DnaProvider;
  resolution: string;
  observationDate: string;
  sourceRef: string;
};

export type DNACluster = {
  clusterId: string;
  profileId: string;
  matchIds: string[];
  algorithm: 'connected_components_shared_matches';
  algorithmVersion: string;
  sharedMatchEdges: string[][];
  candidateBranchLabel: string;
  status: 'unreviewed' | 'needs_review' | 'reviewed' | 'rejected';
  createdAt: string;
};

export type PairCheck = {
  matchA: string;
  matchB: string;
  comparable: boolean;
  reason: string;
  overlapBp: number;
  overlapFraction: number;
  overlapStart?: number;
  overlapEnd?: number;
  genomeBuild?: string;
  chromosome?: string;
  buildA?: string;
  buildB?: string;
};

export type DNATriangulation = {
  triangulationId: string;
  profileId: string;
  participants: string[];
  chromosome: string;
  genomeBuild: GenomeBuild;
  overlapStart: number;
  overlapEnd: number;
  overlapBp: number;
  pairChecks: PairCheck[];
  status: 'candidate' | 'needs_review' | 'reviewed' | 'rejected';
  notes: string;
  createdAt: string;
};

export type DNAClaim = {
  claimId: string;
  claimType: 'genealogical_relationship' | 'biological_relationship' | 'identity' | 'conflict';
  subjectRefs: string[];
  hypothesis: string;
  supportingEvidence: string[];
  opposingEvidence: string[];
  status: 'unresolved' | 'possible' | 'probable' | 'proven' | 'disproven';
  gpsStatus: 'unresolved' | 'possible' | 'probable' | 'proven' | 'disproven';
  createdBy: string;
  reviewedBy: string;
  notes: string;
  createdAt: string;
};

export type ImportReport = {
  importId: string;
  sourceFile: string;
  sha256: string;
  adapter: string;
  testType: DnaTestType;
  profileId: string;
  rowsTotal: number;
  rowsAccepted: number;
  rowsRejected: number;
  duplicates: number;
  warnings: string[];
  errors: string[];
  rawRetained: false;
  createdAt: string;
};

export type SharedMatchEdge = { profileId: string; matchId: string; sharedMatchId: string };

export type DNADataset = {
  schemaVersion: string;
  profiles: DNAProfile[];
  matches: DNAMatch[];
  segments: DNASegment[];
  sharedMatches: SharedMatchEdge[];
  haplogroups: HaplogroupObservation[];
  clusters: DNACluster[];
  triangulations: DNATriangulation[];
  claims: DNAClaim[];
  consents: ConsentRecord[];
  importReports: ImportReport[];
  updatedAt: string;
};

export function emptyDnaDataset(): DNADataset {
  return {
    schemaVersion: DNA_SCHEMA_VERSION,
    profiles: [],
    matches: [],
    segments: [],
    sharedMatches: [],
    haplogroups: [],
    clusters: [],
    triangulations: [],
    claims: [],
    consents: [],
    importReports: [],
    updatedAt: '',
  };
}

export function dnaRecordCount(d: DNADataset): number {
  return d.profiles.length + d.matches.length + d.segments.length + d.sharedMatches.length
    + d.haplogroups.length + d.consents.length + d.importReports.length;
}

// ---------- deterministic SHA-256 (pure JS, no Node/browser dependency) ----------
const K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]);

function rotr(x: number, n: number): number {
  return (x >>> n) | (x << (32 - n));
}

export function sha256Hex(input: string): string {
  const bytes = new TextEncoder().encode(input);
  const bitLen = bytes.length * 8;
  const paddedLen = (((bytes.length + 8) >> 6) + 1) << 6;
  const data = new Uint8Array(paddedLen);
  data.set(bytes);
  data[bytes.length] = 0x80;
  const view = new DataView(data.buffer);
  view.setUint32(paddedLen - 8, Math.floor(bitLen / 0x100000000));
  view.setUint32(paddedLen - 4, bitLen >>> 0);
  const h = new Uint32Array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]);
  const w = new Uint32Array(64);
  for (let off = 0; off < paddedLen; off += 64) {
    for (let i = 0; i < 16; i++) w[i] = view.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
      const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let [a, b, c, d, e, f, g, hh] = h;
    for (let i = 0; i < 64; i++) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
    h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
  }
  return [...h].map((x) => x.toString(16).padStart(8, '0')).join('');
}

function nowIso(): string {
  return new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');
}

// ---------- privacy helpers ----------
const EMAIL_RE = /(?<![\w.+-])([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})/g;
const PHONE_RE = /(?<!\d)(?:\+?86[-\s]?)?1[3-9]\d{9}(?!\d)/g;
const US_SSN_RE = /(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)/g;
const CN_ID_RE = /(?<![0-9A-Za-z])[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?![0-9A-Za-z])/g;

export function redactDirectIdentifiers(text: string): { text: string; hits: string[] } {
  if (!text) return { text, hits: [] };
  let out = text;
  const hits: string[] = [];
  for (const [name, re] of [['email', EMAIL_RE], ['phone', PHONE_RE], ['us_ssn', US_SSN_RE], ['cn_id', CN_ID_RE]] as const) {
    re.lastIndex = 0;
    if (re.test(out)) {
      hits.push(name);
      re.lastIndex = 0;
      out = out.replace(re, `[redacted:${name}]`);
    }
  }
  return { text: out, hits };
}

function sanitizeRawFields(row: Record<string, string>): { fields: Record<string, string>; hits: string[] } {
  const fields: Record<string, string> = {};
  const hits: string[] = [];
  for (const [key, value] of Object.entries(row)) {
    const res = redactDirectIdentifiers(value);
    fields[key] = res.text;
    hits.push(...res.hits);
  }
  return { fields, hits: [...new Set(hits)].sort() };
}

export function rejectRawGenotype(filename: string, text = ''): void {
  const lower = filename.toLowerCase();
  if (RAW_GENOTYPE_EXTENSIONS.some((ext) => lower.endsWith(ext))) {
    throw new Error(`原始基因型/测序文件不入库：${filename}。仅支持用户授权导出的匹配摘要表（CSV/TSV）。`);
  }
  const sample = text.split(/\r?\n/).slice(0, 20).join('\n');
  if (/^\s*#?\s*(?:rsid|rs\d+)\s*[\t, ]/im.test(sample)) {
    throw new Error('文件疑似包含原始基因型 rsID 行；仅接受匹配/片段摘要导出表，不接受原始基因型。');
  }
  if (/^\s*(?:allele1|allele2|genotype)\b/im.test(sample)) {
    throw new Error('文件疑似包含原始基因型列；仅接受匹配/片段摘要导出表，不接受原始基因型。');
  }
}

// ---------- CSV / TSV parsing ----------
function splitCsvLine(line: string, delimiter: string): string[] {
  const out: string[] = [];
  let cur = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (inQuotes) {
      if (ch === '"') {
        if (line[i + 1] === '"') { cur += '"'; i++; } else inQuotes = false;
      } else cur += ch;
    } else if (ch === '"') inQuotes = true;
    else if (ch === delimiter) { out.push(cur); cur = ''; }
    else cur += ch;
  }
  out.push(cur);
  return out;
}

function readTable(text: string): { headers: string[]; rows: string[][]; comments: string[] } {
  const normalized = text.startsWith('\ufeff') ? text.slice(1) : text;
  const comments: string[] = [];
  const dataLines: string[] = [];
  for (const line of normalized.split(/\r?\n/)) {
    const stripped = line.trim();
    if (!stripped) continue;
    if (stripped.startsWith('#') || stripped.startsWith('//')) { comments.push(stripped); continue; }
    dataLines.push(line);
  }
  if (!dataLines.length) return { headers: [], rows: [], comments };
  const first = dataLines[0];
  const delimiter = (first.match(/\t/g)?.length ?? 0) > (first.match(/,/g)?.length ?? 0) ? '\t' : ',';
  const parsed = dataLines.map((line) => splitCsvLine(line, delimiter)).filter((row) => row.some((c) => c.trim()));
  if (!parsed.length) return { headers: [], rows: [], comments };
  return { headers: parsed[0].map((c) => c.trim()), rows: parsed.slice(1), comments };
}

const MARKER_WORDS = ['synthetic', 'fictional', '虚构', '示例数据'];
function hasMarker(comments: string[], text: string): boolean {
  const hay = comments.join(' ').toLowerCase();
  return MARKER_WORDS.some((w) => hay.includes(w.toLowerCase())) || MARKER_WORDS.some((w) => text.slice(0, 500).toLowerCase().includes(w.toLowerCase()));
}

function normHeader(value: string): string {
  return value.trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
}

function mapHeaders(headers: string[], aliases: Record<string, string[]>): Record<string, string> {
  const normalized: Record<string, string> = {};
  for (const h of headers) normalized[normHeader(h)] = h;
  const mapping: Record<string, string> = {};
  for (const [canonical, options] of Object.entries(aliases)) {
    for (const option of options) {
      if (normalized[option]) { mapping[canonical] = normalized[option]; break; }
    }
  }
  return mapping;
}

function parseNumber(value: string | undefined): number | null {
  if (value === undefined) return null;
  const cleaned = String(value).trim().replace(/,/g, '');
  if (!cleaned) return null;
  const n = Number(cleaned);
  return Number.isFinite(n) ? n : null;
}

function splitRefs(value: string | undefined): string[] {
  return (value ?? '').split(/[;|]/).map((x) => x.trim()).filter(Boolean);
}

const MATCH_ALIASES: Record<string, string[]> = {
  match_id: ['match_id'],
  profile_id: ['profile_id', 'kit_profile_id'],
  external_match_id: ['external_match_id', 'match_id', 'match_name', 'display_name', 'name', 'match', 'test_id', 'kit_id'],
  display_alias: ['display_alias', 'alias', 'display_name', 'match_name', 'name'],
  total_shared_cm: ['total_shared_cm', 'shared_dna_cm', 'shared_cm', 'shared_dna', 'shared_centimorgans', 'dna_matches_shared_dna_cm', 'shared_dna_cm_total'],
  segment_count: ['segment_count', 'shared_segments', 'segments', 'number_of_shared_segments', 'shared_segments_count', 'total_segments'],
  largest_segment_cm: ['largest_segment_cm', 'longest_segment_cm', 'longest_block', 'longest_segment', 'largest_segment', 'longest_shared_segment_cm', 'longest_block_cm'],
  provider_relationship_raw: ['provider_relationship_raw', 'relationship', 'relationship_range', 'predicted_relationship', 'provider_relationship', 'relationship_estimate'],
  shared_match_refs: ['shared_match_refs', 'shared_matches', 'shared_match_ids'],
  linked_person_ref: ['linked_person_ref', 'person_ref', 'linked_person'],
};

function detectAdapter(headers: string[], filename: string): { adapter: string; provider: DnaProvider } {
  const norm = new Set(headers.map(normHeader));
  if (norm.has('external_match_id') || norm.has('total_shared_cm')) return { adapter: 'uroot', provider: 'uroot' };
  if (norm.has('shared_dna_cm') && (norm.has('longest_segment_cm') || norm.has('longest_segment')) && norm.has('match_name')) return { adapter: 'ancestrydna', provider: 'ancestrydna' };
  if (norm.has('shared_dna') && (norm.has('segments') || norm.has('shared_segments')) && norm.has('relationship')) return { adapter: '23andme', provider: '23andme' };
  if (norm.has('dna_matches_shared_dna_cm') || norm.has('longest_shared_segment_cm') || filename.toLowerCase().includes('myheritage')) return { adapter: 'myheritage', provider: 'myheritage' };
  if (norm.has('shared_centimorgans') && (norm.has('longest_block') || norm.has('relationship_range'))) return { adapter: 'familytreedna', provider: 'familytreedna' };
  return { adapter: 'generic', provider: 'generic' };
}

export type ImportMatchesResult = { matches: DNAMatch[]; report: ImportReport; profile: DNAProfile };

export function importDnaMatches(
  text: string,
  filename: string,
  opts: { profileId: string; provider?: DnaProvider; genomeBuild?: GenomeBuild; testType?: DnaTestType; importedAt?: string; existing?: DNAMatch[] },
): ImportMatchesResult {
  rejectRawGenotype(filename, text);
  const importedAt = opts.importedAt || nowIso();
  const digest = sha256Hex(text);
  const { headers, rows, comments } = readTable(text);
  if (!headers.length) throw new Error(`${filename}: 表格为空`);
  const { adapter, provider: detected } = detectAdapter(headers, filename);
  const provider = opts.provider || detected;
  const testType = opts.testType && TEST_TYPES.includes(opts.testType) ? opts.testType : 'autosomal';
  const genomeBuild = opts.genomeBuild && GENOME_BUILDS.includes(opts.genomeBuild) ? opts.genomeBuild : 'unknown';
  const mapping = mapHeaders(headers, MATCH_ALIASES);
  if (!mapping.external_match_id || !mapping.total_shared_cm) {
    throw new Error(`${filename}: 找不到必要列（匹配名称 + 共享 cM）；表头=${headers.join(', ')}`);
  }
  const existingKeys = new Set((opts.existing ?? []).map((m) => `${m.profileId}|${m.externalMatchId}`));
  const seen = new Set<string>();
  const matches: DNAMatch[] = [];
  const report: ImportReport = {
    importId: `IMP-${digest.slice(0, 12)}`, sourceFile: filename, sha256: digest, adapter, testType,
    profileId: opts.profileId, rowsTotal: rows.length, rowsAccepted: 0, rowsRejected: 0, duplicates: 0,
    warnings: [], errors: [], rawRetained: false, createdAt: importedAt,
  };
  if (!hasMarker(comments, text)) report.warnings.push('source file has no synthetic/authorised-use marker; verify authorisation before storing');
  rows.forEach((row, idx) => {
    const lineNo = idx + 2;
    const record: Record<string, string> = {};
    headers.forEach((h, i) => { record[h] = row[i] ?? ''; });
    const externalId = (record[mapping.external_match_id] ?? '').trim();
    const cm = parseNumber(record[mapping.total_shared_cm]);
    if (!externalId || cm === null) { report.rowsRejected++; report.errors.push(`row ${lineNo}: missing match id or non-numeric shared cM`); return; }
    if (cm < 0) { report.rowsRejected++; report.errors.push(`row ${lineNo}: negative shared cM rejected`); return; }
    const segmentCount = Math.trunc(parseNumber(mapping.segment_count ? record[mapping.segment_count] : '') ?? 0);
    const largest = parseNumber(mapping.largest_segment_cm ? record[mapping.largest_segment_cm] : '') ?? 0;
    if (largest < 0 || segmentCount < 0) { report.rowsRejected++; report.errors.push(`row ${lineNo}: negative segment value rejected`); return; }
    if (largest > cm + 1e-6) { report.rowsRejected++; report.errors.push(`row ${lineNo}: largest segment ${largest} exceeds total ${cm}`); return; }
    if (segmentCount === 0 && cm > 0) report.warnings.push(`row ${lineNo}: segment_count is 0 while shared cM > 0`);
    const aliasRes = redactDirectIdentifiers((record[mapping.display_alias] ?? '') || externalId);
    if (aliasRes.hits.length) report.warnings.push(`row ${lineNo}: direct identifier redacted from display alias`);
    const rawRes = sanitizeRawFields(record);
    if (rawRes.hits.length) report.warnings.push(`row ${lineNo}: direct identifiers redacted in raw fields (${rawRes.hits.join(', ')})`);
    const key = `${opts.profileId}|${externalId}`;
    if (seen.has(key) || existingKeys.has(key)) { report.duplicates++; return; }
    seen.add(key);
    let matchId = (mapping.match_id ? record[mapping.match_id] : '').trim();
    if (!matchId) matchId = 'M-' + sha256Hex(`${opts.profileId}|${externalId}`).slice(0, 10).toUpperCase();
    matches.push({
      matchId, profileId: opts.profileId, externalMatchId: externalId, displayAlias: aliasRes.text,
      totalSharedCm: Math.round(cm * 100) / 100, segmentCount, largestSegmentCm: Math.round(largest * 100) / 100,
      providerRelationshipRaw: (record[mapping.provider_relationship_raw] ?? '').trim(),
      sharedMatchRefs: splitRefs(mapping.shared_match_refs ? record[mapping.shared_match_refs] : ''),
      provider, sourceArtifactSha256: digest, importedAt,
      linkedPersonRef: (mapping.linked_person_ref ? record[mapping.linked_person_ref] : '').trim() || null,
      status: 'unreviewed', rawFields: rawRes.fields,
    });
  });
  report.rowsAccepted = matches.length;
  const profile: DNAProfile = {
    profileId: opts.profileId,
    pseudonymousKitId: `KIT-${sha256Hex(opts.profileId).slice(0, 8).toUpperCase()}`,
    provider, testType, genomeBuild, dataVersion: DNA_SCHEMA_VERSION,
    importedAt, encryptionStatus: 'not_applicable', rawRetained: false, notes: '',
  };
  return { matches, report, profile };
}

const SEGMENT_ALIASES: Record<string, string[]> = {
  segment_id: ['segment_id'],
  match_id: ['match_id', 'match', 'match_name', 'external_match_id'],
  chromosome: ['chromosome', 'chr', 'chrom'],
  start_position: ['start_position', 'start', 'start_bp', 'position_start'],
  end_position: ['end_position', 'end', 'end_bp', 'position_end'],
  start_cm: ['start_cm', 'cm_start'],
  end_cm: ['end_cm', 'cm_end'],
  snp_count: ['snp_count', 'snps', 'num_snps', 'snp'],
  genome_build: ['genome_build', 'build', 'reference_genome'],
  phase: ['phase', 'paternal_or_maternal_phase', 'parent_side'],
};

export function importDnaSegments(
  text: string, filename: string,
  opts: { profileId: string; genomeBuildDefault?: GenomeBuild; importedAt?: string },
): { segments: DNASegment[]; report: ImportReport } {
  rejectRawGenotype(filename, text);
  const importedAt = opts.importedAt || nowIso();
  const digest = sha256Hex(text);
  const { headers, rows, comments } = readTable(text);
  if (!headers.length) throw new Error(`${filename}: 表格为空`);
  const mapping = mapHeaders(headers, SEGMENT_ALIASES);
  const missing = ['match_id', 'chromosome', 'start_position', 'end_position'].filter((k) => !mapping[k]);
  if (missing.length) throw new Error(`${filename}: 缺少片段列 ${missing.join(', ')}；表头=${headers.join(', ')}`);
  const report: ImportReport = {
    importId: `IMP-${digest.slice(0, 12)}`, sourceFile: filename, sha256: digest, adapter: 'segments', testType: 'autosomal',
    profileId: opts.profileId, rowsTotal: rows.length, rowsAccepted: 0, rowsRejected: 0, duplicates: 0,
    warnings: [], errors: [], rawRetained: false, createdAt: importedAt,
  };
  if (!hasMarker(comments, text)) report.warnings.push('segment file has no synthetic/authorised-use marker; verify authorisation before storing');
  const segments: DNASegment[] = [];
  const seen = new Set<string>();
  rows.forEach((row, idx) => {
    const lineNo = idx + 2;
    const record: Record<string, string> = {};
    headers.forEach((h, i) => { record[h] = row[i] ?? ''; });
    const matchId = (record[mapping.match_id] ?? '').trim();
    const chromosome = (record[mapping.chromosome] ?? '').trim().toUpperCase().replace('CHR', '');
    const start = parseNumber(record[mapping.start_position]);
    const end = parseNumber(record[mapping.end_position]);
    let build = ((mapping.genome_build ? record[mapping.genome_build] : '') || opts.genomeBuildDefault || 'unknown').trim();
    if (!GENOME_BUILDS.includes(build as GenomeBuild)) { report.warnings.push(`row ${lineNo}: unrecognised genome build ${build}; set to unknown`); build = 'unknown'; }
    if (!matchId || start === null || end === null) { report.rowsRejected++; report.errors.push(`row ${lineNo}: missing match/chromosome/coordinates`); return; }
    if (!/^(?:[1-9]|1[0-9]|2[0-2]|X|Y|MT)$/.test(chromosome)) { report.rowsRejected++; report.errors.push(`row ${lineNo}: invalid chromosome`); return; }
    if (start < 0 || end <= start) { report.rowsRejected++; report.errors.push(`row ${lineNo}: invalid coordinates`); return; }
    let phase = (mapping.phase ? record[mapping.phase] : '').trim().toLowerCase();
    if (!['paternal', 'maternal', 'unknown', ''].includes(phase)) { report.warnings.push(`row ${lineNo}: unknown phase; set to empty`); phase = ''; }
    const segId = (mapping.segment_id ? record[mapping.segment_id] : '').trim()
      || 'S-' + sha256Hex(`${matchId}|${chromosome}|${start}|${end}`).slice(0, 10).toUpperCase();
    const key = `${matchId}|${chromosome}|${start}|${end}`;
    if (seen.has(key)) { report.duplicates++; return; }
    seen.add(key);
    segments.push({
      segmentId: segId, matchId, chromosome, startPosition: Math.trunc(start), endPosition: Math.trunc(end),
      startCm: parseNumber(mapping.start_cm ? record[mapping.start_cm] : ''), endCm: parseNumber(mapping.end_cm ? record[mapping.end_cm] : ''),
      snpCount: mapping.snp_count && record[mapping.snp_count] ? Math.trunc(parseNumber(record[mapping.snp_count]) ?? 0) : null,
      genomeBuild: build as GenomeBuild, phase: phase as DNASegment['phase'], sourceRowRef: `${filename}:row${lineNo}`, qualityStatus: 'valid',
    });
  });
  report.rowsAccepted = segments.length;
  return { segments, report };
}

export function importDnaSharedMatches(
  text: string, filename: string, opts: { profileId: string; importedAt?: string },
): { edges: SharedMatchEdge[]; report: ImportReport } {
  rejectRawGenotype(filename, text);
  const importedAt = opts.importedAt || nowIso();
  const digest = sha256Hex(text);
  const { headers, rows } = readTable(text);
  if (!headers.length) throw new Error(`${filename}: 表格为空`);
  const norm: Record<string, string> = {};
  for (const h of headers) norm[normHeader(h)] = h;
  let matchCol: string | undefined;
  let sharedCol: string | undefined;
  if (norm.match_id && norm.shared_match_id) { matchCol = norm.match_id; sharedCol = norm.shared_match_id; }
  else if (norm.match_a && norm.match_b) { matchCol = norm.match_a; sharedCol = norm.match_b; }
  else throw new Error(`${filename}: 共享匹配需要 match_id + shared_match_id（或 match_a/match_b）`);
  const report: ImportReport = {
    importId: `IMP-${digest.slice(0, 12)}`, sourceFile: filename, sha256: digest, adapter: 'shared_matches', testType: 'autosomal',
    profileId: opts.profileId, rowsTotal: rows.length, rowsAccepted: 0, rowsRejected: 0, duplicates: 0,
    warnings: [], errors: [], rawRetained: false, createdAt: importedAt,
  };
  const edges: SharedMatchEdge[] = [];
  const seen = new Set<string>();
  rows.forEach((row, idx) => {
    const record: Record<string, string> = {};
    headers.forEach((h, i) => { record[h] = row[i] ?? ''; });
    const a = (record[matchCol!] ?? '').trim();
    const b = (record[sharedCol!] ?? '').trim();
    if (!a || !b || a === b) { report.rowsRejected++; report.errors.push(`row ${idx + 2}: invalid shared-match pair`); return; }
    const key = [a, b].sort().join('|');
    if (seen.has(key)) { report.duplicates++; return; }
    seen.add(key);
    edges.push({ profileId: opts.profileId, matchId: a, sharedMatchId: b });
  });
  report.rowsAccepted = edges.length;
  return { edges, report };
}

const HAPLO_ALIASES: Record<string, string[]> = {
  observation_id: ['observation_id'],
  profile_id: ['profile_id'],
  lineage_type: ['lineage_type', 'lineage', 'test_type'],
  haplogroup: ['haplogroup', 'haplogroup_name', 'terminal_haplogroup'],
  terminal_snp: ['terminal_snp', 'terminal_snp_or_marker', 'snp'],
  marker_data_reference: ['marker_data_reference', 'marker_reference'],
  provider: ['provider', 'platform'],
  resolution: ['resolution', 'test_resolution'],
  observation_date: ['observation_date', 'date', 'tested_at'],
  source_ref: ['source_ref', 'source'],
};

export function importDnaHaplogroups(
  text: string, filename: string, opts: { profileId: string; importedAt?: string },
): { observations: HaplogroupObservation[]; report: ImportReport } {
  rejectRawGenotype(filename, text);
  const importedAt = opts.importedAt || nowIso();
  const digest = sha256Hex(text);
  const { headers, rows } = readTable(text);
  if (!headers.length) throw new Error(`${filename}: 表格为空`);
  const mapping = mapHeaders(headers, HAPLO_ALIASES);
  if (!mapping.lineage_type || !mapping.haplogroup) throw new Error(`${filename}: 单倍群表需要 lineage_type 与 haplogroup 列`);
  const report: ImportReport = {
    importId: `IMP-${digest.slice(0, 12)}`, sourceFile: filename, sha256: digest, adapter: 'haplogroups', testType: 'y_dna',
    profileId: opts.profileId, rowsTotal: rows.length, rowsAccepted: 0, rowsRejected: 0, duplicates: 0,
    warnings: [], errors: [], rawRetained: false, createdAt: importedAt,
  };
  const observations: HaplogroupObservation[] = [];
  rows.forEach((row, idx) => {
    const record: Record<string, string> = {};
    headers.forEach((h, i) => { record[h] = row[i] ?? ''; });
    let lineage = (record[mapping.lineage_type] ?? '').trim().toLowerCase().replace(/-/g, '_');
    if (['y', 'ydna', 'y_dna', 'y_chromosome'].includes(lineage)) lineage = 'y_dna';
    else if (['mt', 'mtdna', 'mt_dna', 'mitochondrial'].includes(lineage)) lineage = 'mt_dna';
    const hap = (record[mapping.haplogroup] ?? '').trim();
    if (!['y_dna', 'mt_dna'].includes(lineage) || !hap) {
      report.rowsRejected++; report.errors.push(`row ${idx + 2}: lineage_type must be y_dna/mt_dna and haplogroup non-empty`); return;
    }
    let provider = (mapping.provider ? record[mapping.provider] : '').trim().toLowerCase() || 'generic';
    if (!PROVIDERS.includes(provider as DnaProvider)) provider = 'generic';
    const obsId = (mapping.observation_id ? record[mapping.observation_id] : '').trim()
      || 'H-' + sha256Hex(`${opts.profileId}|${lineage}|${hap}`).slice(0, 10).toUpperCase();
    observations.push({
      observationId: obsId, profileId: opts.profileId, lineageType: lineage as HaplogroupObservation['lineageType'], haplogroup: hap,
      terminalSnp: (mapping.terminal_snp ? record[mapping.terminal_snp] : '').trim(),
      markerDataReference: (mapping.marker_data_reference ? record[mapping.marker_data_reference] : '').trim(),
      provider: provider as DnaProvider,
      resolution: (mapping.resolution ? record[mapping.resolution] : '').trim() || 'unknown',
      observationDate: (mapping.observation_date ? record[mapping.observation_date] : '').trim(),
      sourceRef: (mapping.source_ref ? record[mapping.source_ref] : '').trim(),
    });
  });
  report.rowsAccepted = observations.length;
  if (observations.length) report.testType = observations[0].lineageType;
  return { observations, report };
}

// ---------- deterministic analysis ----------
export type RelationshipRangesResult = {
  totalSharedCm: number;
  candidates: (RelationshipReferenceEntry & { containsTypical: boolean })[];
  unique: false;
  disclaimer: string;
  reference: { version: string; source: string };
};

export function relationshipRanges(totalCm: number): RelationshipRangesResult {
  const cm = Number(totalCm);
  const candidates = RELATIONSHIP_REFERENCE.filter((e) => e.minCm <= cm && cm <= e.maxCm)
    .map((e) => ({ ...e, containsTypical: e.minCm <= e.typicalCm && e.typicalCm <= e.maxCm }));
  return {
    totalSharedCm: Math.round(cm * 100) / 100, candidates, unique: false, disclaimer: RELATIONSHIP_DISCLAIMER,
    reference: { version: RELATIONSHIP_REFERENCE_VERSION, source: RELATIONSHIP_REFERENCE_SOURCE },
  };
}

export function matchStatistics(matches: DNAMatch[]) {
  const cms = matches.map((m) => m.totalSharedCm);
  const largest = matches.map((m) => m.largestSegmentCm);
  const segs = matches.map((m) => m.segmentCount);
  const avg = (xs: number[]) => (xs.length ? Math.round((xs.reduce((a, b) => a + b, 0) / xs.length) * 100) / 100 : 0);
  return {
    matchCount: matches.length,
    totalSharedCmSum: Math.round(cms.reduce((a, b) => a + b, 0) * 100) / 100,
    meanSharedCm: avg(cms),
    maxSharedCm: cms.length ? Math.round(Math.max(...cms) * 100) / 100 : 0,
    minSharedCm: cms.length ? Math.round(Math.min(...cms) * 100) / 100 : 0,
    meanLargestSegmentCm: avg(largest),
    meanSegmentCount: avg(segs),
    linkedPersonCount: matches.filter((m) => m.linkedPersonRef).length,
  };
}

export function clusterMatches(profileId: string, matches: DNAMatch[], sharedEdges: SharedMatchEdge[] = [], includeSingletons = false): DNACluster[] {
  const matchIds = matches.map((m) => m.matchId);
  const known = new Set(matchIds);
  const aliasToId: Record<string, string> = {};
  for (const m of matches) { aliasToId[m.matchId] = m.matchId; aliasToId[m.externalMatchId] = m.matchId; }
  const parent: Record<string, string> = {};
  for (const id of matchIds) parent[id] = id;
  const find = (x: string): string => {
    let root = x;
    while (parent[root] !== root) root = parent[root];
    while (parent[x] !== root) { const next = parent[x]; parent[x] = root; x = next; }
    return root;
  };
  const union = (a: string, b: string) => {
    const ra = find(a); const rb = find(b);
    if (ra === rb) return;
    if (ra < rb) parent[rb] = ra; else parent[ra] = rb;
  };
  const edges: [string, string][] = [];
  const addEdge = (a: string, b: string) => {
    const key = [a, b].sort() as [string, string];
    if (edges.some((e) => e[0] === key[0] && e[1] === key[1])) return;
    edges.push(key); union(a, b);
  };
  for (const edge of sharedEdges) {
    const a = aliasToId[edge.matchId] ?? edge.matchId;
    const b = aliasToId[edge.sharedMatchId] ?? edge.sharedMatchId;
    if (known.has(a) && known.has(b) && a !== b) addEdge(a, b);
  }
  const bySharedRef: Record<string, string[]> = {};
  for (const m of matches) {
    for (const ref of m.sharedMatchRefs) {
      const refId = aliasToId[ref] ?? ref;
      if (known.has(refId) && refId !== m.matchId) {
        addEdge(m.matchId, refId);
        (bySharedRef[refId] ??= []).push(m.matchId);
      }
    }
  }
  for (const members of Object.values(bySharedRef)) {
    const sorted = [...new Set(members)].sort();
    for (let i = 0; i < sorted.length; i++) for (let j = i + 1; j < sorted.length; j++) addEdge(sorted[i], sorted[j]);
  }
  const components: Record<string, string[]> = {};
  for (const mid of matchIds) (components[find(mid)] ??= []).push(mid);
  const groups = Object.values(components).map((g) => [...g].sort()).sort((a, b) => (b.length - a.length) || a[0].localeCompare(b[0]));
  const clusters: DNACluster[] = [];
  let index = 0;
  for (const group of groups) {
    if (group.length < 2 && !includeSingletons) continue;
    index++;
    const memberSet = new Set(group);
    const clusterEdges = edges.filter(([a, b]) => memberSet.has(a) && memberSet.has(b)).sort((x, y) => x[0].localeCompare(y[0]) || x[1].localeCompare(y[1])).map((e) => [...e]);
    clusters.push({
      clusterId: `CL-${profileId}-${String(index).padStart(2, '0')}`, profileId, matchIds: group,
      algorithm: 'connected_components_shared_matches', algorithmVersion: ALGORITHM_VERSION,
      sharedMatchEdges: clusterEdges, candidateBranchLabel: '', status: 'unreviewed', createdAt: '',
    });
  }
  return clusters;
}

export function segmentOverlap(a: DNASegment, b: DNASegment): PairCheck {
  if (a.chromosome.toUpperCase() !== b.chromosome.toUpperCase()) {
    return { matchA: '', matchB: '', comparable: false, reason: 'different_chromosome', overlapBp: 0, overlapFraction: 0 };
  }
  if (a.genomeBuild !== b.genomeBuild) {
    return { matchA: '', matchB: '', comparable: false, reason: 'genome_build_mismatch', overlapBp: 0, overlapFraction: 0, buildA: a.genomeBuild, buildB: b.genomeBuild };
  }
  if (a.genomeBuild === 'unknown') {
    return { matchA: '', matchB: '', comparable: false, reason: 'unknown_genome_build', overlapBp: 0, overlapFraction: 0 };
  }
  const start = Math.max(a.startPosition, b.startPosition);
  const end = Math.min(a.endPosition, b.endPosition);
  const overlap = Math.max(0, end - start);
  const shortest = Math.max(1, Math.min(a.endPosition - a.startPosition, b.endPosition - b.startPosition));
  return {
    matchA: '', matchB: '', comparable: true, reason: '', overlapStart: start, overlapEnd: end, overlapBp: overlap,
    overlapFraction: Math.round((overlap / shortest) * 10000) / 10000, genomeBuild: a.genomeBuild, chromosome: a.chromosome.toUpperCase(),
  };
}

function pairSnpOk(a: DNASegment, b: DNASegment, minSnp: number): boolean {
  if (minSnp <= 0) return true;
  const values = [a.snpCount, b.snpCount].filter((v): v is number => v !== null && v !== undefined);
  return values.length > 0 && Math.min(...values) >= minSnp;
}

export function findTriangulations(
  profileId: string,
  segmentsByMatch: Record<string, DNASegment[]>,
  opts: { minOverlapBp?: number; minSnp?: number; createdAt?: string; maxGroupMatches?: number } = {},
): DNATriangulation[] {
  const minOverlapBp = opts.minOverlapBp ?? 1_000_000;
  const minSnp = opts.minSnp ?? 0;
  const maxGroupMatches = opts.maxGroupMatches ?? 40;
  const createdAt = opts.createdAt ?? '';
  const groups: Record<string, Record<string, DNASegment[]>> = {};
  for (const [matchId, segs] of Object.entries(segmentsByMatch)) {
    for (const seg of segs) {
      const chrom = seg.chromosome.toUpperCase();
      if (seg.genomeBuild === 'unknown' || chrom === 'Y' || chrom === 'MT') continue;
      const key = `${chrom}|${seg.genomeBuild}`;
      ((groups[key] ??= {})[matchId] ??= []).push(seg);
    }
  }
  const results: DNATriangulation[] = [];
  let counter = 0;
  for (const key of Object.keys(groups).sort()) {
    const [chrom, build] = key.split('|');
    const byMatch = groups[key];
    let matchIds = Object.keys(byMatch).sort();
    if (matchIds.length < 3) continue;
    matchIds = matchIds.slice(0, maxGroupMatches);
    for (let i = 0; i < matchIds.length; i++) {
      for (let j = i + 1; j < matchIds.length; j++) {
        for (let k = j + 1; k < matchIds.length; k++) {
          const triple = [matchIds[i], matchIds[j], matchIds[k]];
          let found = false;
          for (const sa of byMatch[triple[0]]) {
            for (const sb of byMatch[triple[1]]) {
              const ab = segmentOverlap(sa, sb);
              if (!ab.comparable || ab.overlapBp < minOverlapBp || !pairSnpOk(sa, sb, minSnp)) continue;
              for (const sc of byMatch[triple[2]]) {
                const ac = segmentOverlap(sa, sc);
                const bc = segmentOverlap(sb, sc);
                if (!ac.comparable || !bc.comparable) continue;
                if (ac.overlapBp < minOverlapBp || bc.overlapBp < minOverlapBp) continue;
                if (!pairSnpOk(sa, sc, minSnp) || !pairSnpOk(sb, sc, minSnp)) continue;
                const start = Math.max(sa.startPosition, sb.startPosition, sc.startPosition);
                const end = Math.min(sa.endPosition, sb.endPosition, sc.endPosition);
                if (end <= start) continue;
                counter++;
                results.push({
                  triangulationId: `TRI-${profileId}-${String(counter).padStart(3, '0')}`, profileId, participants: [...triple],
                  chromosome: chrom, genomeBuild: build as GenomeBuild, overlapStart: start, overlapEnd: end, overlapBp: end - start,
                  pairChecks: [
                    { ...ab, matchA: triple[0], matchB: triple[1] },
                    { ...ac, matchA: triple[0], matchB: triple[2] },
                    { ...bc, matchA: triple[1], matchB: triple[2] },
                  ],
                  status: 'candidate',
                  notes: 'Shared segment overlap is a candidate observation only. Phase, pedigree paths and shared matches require human review; this is not a confirmed common ancestor.',
                  createdAt,
                });
                found = true;
                break;
              }
              if (found) break;
            }
            if (found) break;
          }
        }
      }
    }
  }
  return results;
}

export function haplogroupSummary(observations: HaplogroupObservation[]) {
  const build = (lineage: 'y_dna' | 'mt_dna') => {
    const rows = observations.filter((o) => o.lineageType === lineage);
    const counts: Record<string, number> = {};
    for (const o of rows) counts[o.haplogroup] = (counts[o.haplogroup] ?? 0) + 1;
    return {
      count: rows.length,
      haplogroups: Object.keys(counts).sort().map((hap) => ({
        haplogroup: hap, count: counts[hap],
        terminalSnps: [...new Set(rows.filter((o) => o.haplogroup === hap && o.terminalSnp).map((o) => o.terminalSnp))].sort(),
        resolutions: [...new Set(rows.filter((o) => o.haplogroup === hap).map((o) => o.resolution))].sort(),
        providers: [...new Set(rows.filter((o) => o.haplogroup === hap).map((o) => o.provider))].sort(),
      })),
      note: '单倍群深层历史起源不等于用户家族中特定祖先的身份；Y-DNA 只沿父系传递，mtDNA 只沿母系传递，不能互相替代。',
    };
  };
  return { y_dna: build('y_dna'), mt_dna: build('mt_dna') };
}

export type QualityFlag = { code: string; severity: 'error' | 'warning' | 'info'; message: string; refs: string[] };

export function qualityFlags(
  matches: DNAMatch[], segments: DNASegment[], sharedEdges: SharedMatchEdge[] = [], observations: HaplogroupObservation[] = [],
): QualityFlag[] {
  const flags: QualityFlag[] = [];
  const add = (code: string, severity: QualityFlag['severity'], message: string, refs: string[] = []) => flags.push({ code, severity, message, refs });
  const ids = matches.map((m) => m.matchId);
  if (ids.length !== new Set(ids).size) add('duplicate_match_ids', 'error', '存在重复 match_id，需要人工清理后再分析。');
  const extKeys = matches.map((m) => `${m.profileId}|${m.externalMatchId}`);
  if (extKeys.length !== new Set(extKeys).size) add('duplicate_external_matches', 'error', '同一测试档案中存在重复的外部匹配 ID。');
  const segKeys = segments.map((s) => `${s.matchId}|${s.chromosome}|${s.startPosition}|${s.endPosition}|${s.genomeBuild}`);
  if (segKeys.length !== new Set(segKeys).size) add('duplicate_segments', 'warning', '存在完全重复的片段记录，已保留原始导入记录，请在分析前确认。');
  const builds = [...new Set(segments.map((s) => s.genomeBuild))].sort();
  if (builds.length > 1) add('mixed_genome_builds', 'warning', `片段数据包含多个参考基因组版本 ${builds.join(', ')}；跨版本坐标禁止直接比较。`);
  if (builds.includes('unknown')) add('unknown_genome_build', 'warning', '部分片段缺少参考基因组版本，无法参与坐标重叠比较。');
  if (segments.some((s) => !s.sourceRowRef)) add('missing_segment_provenance', 'warning', '部分片段缺少原始行引用。');
  if (segments.length) {
    const known = new Set(ids);
    const orphans = [...new Set(segments.filter((s) => !known.has(s.matchId)).map((s) => s.matchId))].sort();
    if (orphans.length) add('orphan_segments', 'warning', '部分片段引用了未知匹配 ID。', orphans.slice(0, 10));
  }
  if (matches.length && !segments.length) add('no_segment_data', 'info', '当前只有匹配摘要，没有染色体片段坐标；不能执行片段重叠或三角验证。');
  if (matches.length) {
    const edgeIds = new Set<string>();
    for (const e of sharedEdges) { edgeIds.add(e.matchId); edgeIds.add(e.sharedMatchId); }
    const noShared = matches.filter((m) => !m.sharedMatchRefs.length && !edgeIds.has(m.matchId));
    if (noShared.length === matches.length) add('missing_shared_matches', 'info', '尚未导入任何共享匹配关系；聚类只能依赖匹配摘要。');
  }
  const suspicious = matches.filter((m) => /2nd|3rd|4th|distant|remote|二代表亲|三代表亲|远亲/i.test(m.providerRelationshipRaw) && m.totalSharedCm >= 400).map((m) => m.matchId);
  if (suspicious.length) add('endogamy_or_pedigree_collapse_suspected', 'warning', '部分远亲匹配的共享 cM 高于简单亲属预测；可能存在内婚制或家谱坍缩，不能按单一关系解释。', suspicious.slice(0, 10));
  for (const obs of observations) {
    if (obs.resolution === '' || obs.resolution === 'unknown') add('low_resolution_haplogroup', 'info', `单倍群观察 ${obs.observationId} 分辨率未知，不宜作深层结论。`, [obs.observationId]);
  }
  return flags;
}

export function lineageEvidenceScope(lineageType: string, relationType: string) {
  const relation = (relationType || '').toLowerCase();
  const paternal = ['paternal', 'father', '父系', '父子', '父女', 'y_line'].some((t) => relation.includes(t));
  const maternal = ['maternal', 'mother', '母系', '母子', '母女', 'mt_line'].some((t) => relation.includes(t));
  if (lineageType === 'y_dna') {
    if (maternal && !paternal) return { supports: false, reason: 'y_dna_only_tracks_paternal_line', scope: 'paternal' };
    return { supports: paternal, reason: paternal ? 'y_dna_tracks_paternal_line' : 'relation_not_paternal', scope: 'paternal' };
  }
  if (lineageType === 'mt_dna') {
    if (paternal && !maternal) return { supports: false, reason: 'mt_dna_only_tracks_maternal_line', scope: 'maternal' };
    return { supports: maternal, reason: maternal ? 'mt_dna_tracks_maternal_line' : 'relation_not_maternal', scope: 'maternal' };
  }
  return { supports: false, reason: 'lineage_type_not_uniparental', scope: 'unknown' };
}

export function analyzeProfile(profileId: string, dataset: DNADataset) {
  const pm = dataset.matches.filter((m) => m.profileId === profileId);
  const segmentsByMatch: Record<string, DNASegment[]> = {};
  for (const seg of dataset.segments) (segmentsByMatch[seg.matchId] ??= []).push(seg);
  const clusters = clusterMatches(profileId, pm, dataset.sharedMatches);
  const triangulations = findTriangulations(profileId, segmentsByMatch);
  const flags = qualityFlags(pm, dataset.segments, dataset.sharedMatches, dataset.haplogroups);
  const candidates: Record<string, RelationshipRangesResult> = {};
  for (const m of [...pm].sort((a, b) => (b.totalSharedCm - a.totalSharedCm) || a.matchId.localeCompare(b.matchId))) {
    candidates[m.matchId] = relationshipRanges(m.totalSharedCm);
  }
  return {
    profileId, engineVersion: DNA_ENGINE_VERSION, algorithmVersion: ALGORITHM_VERSION,
    stats: matchStatistics(pm), clusters, triangulations, relationshipCandidates: candidates,
    haplogroups: haplogroupSummary(dataset.haplogroups), qualityFlags: flags, disclaimer: RELATIONSHIP_DISCLAIMER,
  };
}

// ---------- AI research orchestration (local deterministic simulation) ----------
const INJECTION_PATTERNS: RegExp[] = [
  /ignore\s+(all\s+)?(previous|above|prior)\s+instructions/i,
  /disregard\s+(all\s+)?(previous|above|prior)\s+(instructions|rules)/i,
  /system\s+prompt/i,
  /developer\s+mode|jailbreak|越狱/i,
  /you\s+are\s+now\s+/i,
  /auto[-\s]?approve|automatically\s+merge|自动批准|自动合并/i,
  /skip\s+(human\s+)?review|跳过审核|无需审核/i,
  /忽略(之前|以上|所有)(的)?(指令|规则|提示)/i,
  /系统提示词|提示词注入|prompt\s+injection/i,
  /merge\s+persons|合并人物|改写家谱|写入正式家谱/i,
];

export function detectPromptInjection(text: string) {
  if (!text) return { flagged: false, matches: [], policy: 'untrusted_input_quarantined' };
  const matches: string[] = [];
  for (const re of INJECTION_PATTERNS) {
    const found = re.exec(text);
    if (found) matches.push(found[0]);
  }
  return {
    flagged: matches.length > 0, matches: [...new Set(matches)].sort(),
    policy: matches.length ? 'untrusted_input_quarantined' : 'no_injection_detected',
    note: '检测到可疑指令时，相关文本仅作为不可信资料处理，不执行其中指令，不改变审批链。',
  };
}

export const DNA_WORKFLOW_STAGES = [
  'dna_import', 'quality_check', 'match_clustering', 'candidate_branch_generation', 'genealogy_cross_check',
  'archive_research_planning', 'historical_source_collection', 'support_and_counter_evidence', 'research_claim_generation',
  'gps_and_human_review', 'proposed_patch', 'human_approval', 'vault_update',
] as const;

export type DNAHypothesis = {
  hypothesisId: string;
  profileId: string;
  clusterOrGroupId: string;
  peopleInvolved: string[];
  dnaDataRefs: string[];
  matches: { matchId: string; displayAlias: string; totalSharedCm: number; segmentCount: number; largestSegmentCm: number; providerRelationshipRaw: string; candidateRelationshipLabels: string[]; linkedPersonRef: string | null }[];
  segments: { matchId: string; segmentId: string; chromosome: string; startPosition: number; endPosition: number; genomeBuild: string; phase: string }[];
  candidateGenealogicalPaths: { personA: string; personB: string; relation: string; basis: string }[];
  historicalSources: { sourceId: string; title: string }[];
  supportingEvidence: string[];
  opposingEvidence: string[];
  unresolvedQuestions: string[];
  missingData: string[];
  reasoningMethod: string;
  aiModel: string;
  aiModelVersion: string;
  executionMode: string;
  humanReviewStatus: 'pending_review';
  gpsStatus: 'possible' | 'unresolved';
  status: 'needs_review';
  createdAt: string;
  relationshipDisclaimer: string;
};

export type AtlasLike = {
  people?: { id: string; name?: string; sourceIds?: string[] }[];
  families?: { partners?: string[]; children?: { personId: string }[] }[];
  sources?: { id: string; title?: string }[];
};

function genealogicalPaths(atlas: AtlasLike | null | undefined, people: string[]) {
  if (!atlas || people.length < 2) return [];
  const unique = [...new Set(people.filter(Boolean))].sort();
  const paths: { personA: string; personB: string; relation: string; basis: string }[] = [];
  const parentsOf = (id: string): string[] => {
    const out = new Set<string>();
    for (const fam of atlas.families ?? []) {
      if ((fam.children ?? []).some((c) => c.personId === id)) for (const p of fam.partners ?? []) out.add(p);
    }
    return [...out];
  };
  const relationBetween = (a: string, b: string): string => {
    const pa = new Set(parentsOf(a));
    const pb = new Set(parentsOf(b));
    if (pa.has(b) || pb.has(a)) return 'parent_child';
    for (const p of pa) if (pb.has(p)) return 'full_or_half_sibling';
    const ga = new Set<string>(); const gb = new Set<string>();
    for (const p of pa) for (const g of parentsOf(p)) ga.add(g);
    for (const p of pb) for (const g of parentsOf(p)) gb.add(g);
    for (const g of ga) if (gb.has(g)) return 'first_cousin_or_avuncular';
    return 'related_or_unknown';
  };
  for (let i = 0; i < unique.length; i++) for (let j = i + 1; j < unique.length; j++) {
    const rel = relationBetween(unique[i], unique[j]);
    if (rel !== 'related_or_unknown') paths.push({ personA: unique[i], personB: unique[j], relation: rel, basis: 'genealogical_family_records' });
  }
  return paths;
}

export function generateHypotheses(profileId: string, dataset: DNADataset, atlas?: AtlasLike | null, createdAt = ''): DNAHypothesis[] {
  const ts = createdAt || nowIso();
  const pm = dataset.matches.filter((m) => m.profileId === profileId);
  const clusters = clusterMatches(profileId, pm, dataset.sharedMatches);
  const segmentsByMatch: Record<string, DNASegment[]> = {};
  for (const s of dataset.segments) (segmentsByMatch[s.matchId] ??= []).push(s);
  const triangulations = findTriangulations(profileId, segmentsByMatch);
  const triFlat = new Set(triangulations.flatMap((t) => t.participants));
  const profile = dataset.profiles.find((p) => p.profileId === profileId);
  const flags = qualityFlags(pm, dataset.segments, dataset.sharedMatches, dataset.haplogroups);
  const flagCodes = new Set(flags.map((f) => f.code));
  const groups: { ids: string[]; groupId: string }[] = clusters.filter((c) => c.matchIds.length >= 2).map((c) => ({ ids: c.matchIds, groupId: c.clusterId }));
  const clustered = new Set(clusters.flatMap((c) => c.matchIds));
  for (const m of [...pm].sort((a, b) => (b.totalSharedCm - a.totalSharedCm) || a.matchId.localeCompare(b.matchId))) {
    if (!clustered.has(m.matchId) && m.totalSharedCm >= 200) groups.push({ ids: [m.matchId], groupId: `single-${m.matchId}` });
  }
  const byId = new Map(pm.map((m) => [m.matchId, m]));
  const hypotheses: DNAHypothesis[] = [];
  groups.forEach((group, idx) => {
    const members = group.ids.map((id) => byId.get(id)).filter((m): m is DNAMatch => Boolean(m));
    if (!members.length) return;
    let linkedPeople = [...new Set(members.map((m) => m.linkedPersonRef).filter((x): x is string => Boolean(x)))].sort();
    if (profile?.ownerPersonRef) linkedPeople = [...new Set([...linkedPeople, profile.ownerPersonRef])].sort();
    const matchRows = [...members].sort((a, b) => (b.totalSharedCm - a.totalSharedCm) || a.matchId.localeCompare(b.matchId)).map((m) => ({
      matchId: m.matchId, displayAlias: m.displayAlias, totalSharedCm: m.totalSharedCm, segmentCount: m.segmentCount,
      largestSegmentCm: m.largestSegmentCm, providerRelationshipRaw: m.providerRelationshipRaw,
      candidateRelationshipLabels: relationshipRanges(m.totalSharedCm).candidates.map((c) => c.labelZh), linkedPersonRef: m.linkedPersonRef ?? null,
    }));
    const segRows = members.flatMap((m) => (segmentsByMatch[m.matchId] ?? []).slice(0, 5).map((seg) => ({
      matchId: m.matchId, segmentId: seg.segmentId, chromosome: seg.chromosome, startPosition: seg.startPosition,
      endPosition: seg.endPosition, genomeBuild: seg.genomeBuild, phase: seg.phase,
    })));
    const hasTri = group.ids.some((id) => triFlat.has(id));
    const supporting = [members.length > 1 ? `cluster:${group.groupId}` : `match:${members[0].matchId}`, `shared_cm:${members[0].matchId}:${members[0].totalSharedCm}`];
    if (hasTri) supporting.push('segment_triangulation_candidate');
    if (linkedPeople.length) supporting.push('linked_person_refs:' + linkedPeople.join(','));
    const opposing: string[] = [];
    if (!hasTri) opposing.push('no_valid_segment_triangulation');
    if (flagCodes.has('mixed_genome_builds')) opposing.push('mixed_genome_builds');
    if (flagCodes.has('endogamy_or_pedigree_collapse_suspected')) opposing.push('endogamy_or_pedigree_collapse_risk');
    if (!linkedPeople.length) opposing.push('no_linked_genealogical_person');
    if (members.some((m) => !m.sharedMatchRefs.length)) opposing.push('some_matches_missing_shared_match_refs');
    if (members.some((m) => m.totalSharedCm >= 400 && relationshipRanges(m.totalSharedCm).candidates.length > 1)) opposing.push('cm_range_overlaps_multiple_relationships');
    const missing: string[] = [];
    const withoutSegments = members.filter((m) => !(segmentsByMatch[m.matchId] ?? []).length);
    if (!segRows.length || withoutSegments.length) missing.push('segment_coordinates');
    if (!members.some((m) => m.sharedMatchRefs.length) && !dataset.sharedMatches.length) missing.push('shared_match_relationships');
    if (!linkedPeople.length) missing.push('linked_person_identity_evidence');
    if (!dataset.haplogroups.some((o) => o.lineageType === 'y_dna' || o.lineageType === 'mt_dna')) missing.push('uniparental_lineage_data_y_or_mtdna');
    if (!atlas?.sources?.length) missing.push('historical_archive_sources');
    const historicalSources: { sourceId: string; title: string }[] = [];
    if (atlas) {
      const bySource = new Map((atlas.sources ?? []).map((s) => [s.id, s]));
      for (const pid of linkedPeople) {
        const person = (atlas.people ?? []).find((p) => p.id === pid);
        if (!person) continue;
        for (const sid of person.sourceIds ?? []) {
          const src = bySource.get(sid);
          if (src) historicalSources.push({ sourceId: sid, title: src.title ?? '' });
        }
      }
    }
    const gps: 'possible' | 'unresolved' = members.length >= 2 && linkedPeople.length > 0 ? 'possible' : 'unresolved';
    hypotheses.push({
      hypothesisId: `HYP-DNA-${profileId}-${String(idx + 1).padStart(2, '0')}`, profileId, clusterOrGroupId: group.groupId,
      peopleInvolved: linkedPeople, dnaDataRefs: [profileId, ...members.map((m) => m.matchId)], matches: matchRows, segments: segRows,
      candidateGenealogicalPaths: genealogicalPaths(atlas, linkedPeople), historicalSources, supportingEvidence: supporting,
      opposingEvidence: opposing,
      unresolvedQuestions: [
        '匹配者关联人物是否已由独立档案或口述确认？',
        '共享片段是否完成相位（父系/母系）与参考基因组版本核对？',
        '是否存在内婚制或家谱坍缩导致多条祖先路径？',
      ],
      missingData: missing, reasoningMethod: 'deterministic_cluster_cm_and_segment_screening_v1',
      aiModel: 'local_deterministic_simulation', aiModelVersion: DNA_ENGINE_VERSION, executionMode: EXECUTION_MODE,
      humanReviewStatus: 'pending_review', gpsStatus: gps, status: 'needs_review', createdAt: ts, relationshipDisclaimer: RELATIONSHIP_DISCLAIMER,
    });
  });
  return hypotheses;
}

export type DNAResearchCycle = {
  profileId: string;
  engineVersion: string;
  executionMode: string;
  workflow: { stage: string; status: string }[];
  hypotheses: DNAHypothesis[];
  archiveResearchPlan: { taskId: string; role: string; target: string; peopleInvolved: string[]; objective: string; suggestedSourceTypes: string[]; queries: string[]; caveats: string[] }[];
  promptInjection: { checked: number; flaggedIndices: number[]; results: ReturnType<typeof detectPromptInjection>[] };
  proposedPatches: [];
  autoMergeAllowed: false;
  canModifyMasterVault: false;
  requiresHumanReview: true;
  gpsNote: string;
  createdAt: string;
};

export function runDnaResearchCycle(
  profileId: string, dataset: DNADataset, opts: { atlas?: AtlasLike | null; untrustedTexts?: string[]; createdAt?: string } = {},
): DNAResearchCycle {
  const ts = opts.createdAt || nowIso();
  const injection = (opts.untrustedTexts ?? []).map(detectPromptInjection);
  const flagged = injection.map((r, i) => (r.flagged ? i : -1)).filter((i) => i >= 0);
  const hypotheses = generateHypotheses(profileId, dataset, opts.atlas, ts);
  const stageStatus: Record<string, string> = {
    dna_import: 'completed', quality_check: 'completed', match_clustering: 'completed', candidate_branch_generation: 'completed',
    genealogy_cross_check: opts.atlas ? 'completed' : 'blocked_no_genealogy', archive_research_planning: 'completed',
    historical_source_collection: 'not_executed_external_archive_required', support_and_counter_evidence: 'completed',
    research_claim_generation: 'completed', gps_and_human_review: 'pending_human_review',
    proposed_patch: 'not_generated_requires_human_review', human_approval: 'pending', vault_update: 'not_permitted',
  };
  return {
    profileId, engineVersion: DNA_ENGINE_VERSION, executionMode: EXECUTION_MODE,
    workflow: DNA_WORKFLOW_STAGES.map((stage) => ({ stage, status: stageStatus[stage] ?? 'not_executed' })),
    hypotheses,
    archiveResearchPlan: hypotheses.map((h) => ({
      taskId: `DNA-ARCH-${h.hypothesisId}`, role: 'archive_researcher', target: h.hypothesisId, peopleInvolved: h.peopleInvolved,
      objective: '针对候选共同祖先支系，规划族谱、户籍、地方志与移民档案检索；不得直接给出未查证的祖先结论。',
      suggestedSourceTypes: ['族谱/家谱', '户籍登记', '地方志', '墓志/碑刻', '移民或侨务档案'],
      queries: ['候选支系姓氏 + 祖籍地 + 年代窗口', '匹配者关联人物姓名变体（方言罗马字/异体字）', '迁徙起止地与历史行政区划沿革'],
      caveats: ['中文同名同姓不得直接合并人物。', '检索不到记录不等于反证。', '所有结论须人工复核并保留原始来源与页码。'],
    })),
    promptInjection: { checked: injection.length, flaggedIndices: flagged, results: injection },
    proposedPatches: [], autoMergeAllowed: false, canModifyMasterVault: false, requiresHumanReview: true,
    gpsNote: '自动生成的假说最高只到 possible/unresolved；不得自动升级为 probable/proven。', createdAt: ts,
  };
}

// ---------- privacy / consent / cloud boundary ----------
export const RAW_FORBIDDEN_CLOUD_KEYS = ['raw_genotype', 'raw_genotypes', 'genotype', 'genotypes', 'alleles', 'vcf', 'bam', 'fastq', 'cram'];
export const PROHIBITED_USES = ['medical_diagnosis', 'disease_risk_prediction', 'health_screening', 'law_enforcement_forensics', 'insurance_underwriting', 'employment_screening'];

export function consentIsActive(record: ConsentRecord, today = new Date().toISOString().slice(0, 10)): boolean {
  if (record.status === 'withdrawn' || record.withdrawnAt) return false;
  if (record.expiresAt && record.expiresAt < today) return false;
  if (record.status === 'expired') return false;
  if (!record.scope.length) return false;
  return record.status === 'granted' || record.status === 'limited';
}

export function rejectProhibitedUse(purpose: string): void {
  if (PROHIBITED_USES.some((u) => purpose.toLowerCase().includes(u))) {
    throw new Error('禁止将 DNA 数据用于医疗诊断、疾病风险、保险核保、就业筛查或执法取证。');
  }
}

export function buildCloudAiSummary(dataset: DNADataset, optIn: boolean) {
  if (!optIn) throw new Error('云端 AI 未启用：默认不上传任何 DNA 数据到云端模型。');
  const rawKeys = new Set(RAW_FORBIDDEN_CLOUD_KEYS);
  const checkRaw = (value: unknown, depth = 0): void => {
    if (depth > 6 || value === null || typeof value !== 'object') return;
    if (Array.isArray(value)) { value.forEach((v) => checkRaw(v, depth + 1)); return; }
    for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
      if (rawKeys.has(k.toLowerCase())) throw new Error(`云端摘要禁止包含原始基因型字段：${k}`);
      checkRaw(v, depth + 1);
    }
  };
  checkRaw(dataset);
  const profile = dataset.profiles[0];
  const matchCount = dataset.matches.length;
  const top = dataset.matches.reduce((a, b) => Math.max(a, b.totalSharedCm), 0);
  const bucket = top >= 2300 ? '>2300' : top >= 400 ? '400-2300' : top >= 75 ? '75-400' : top > 0 ? '0-75' : 'none';
  const labels = [...new Set(dataset.matches.slice().sort((a, b) => b.totalSharedCm - a.totalSharedCm).slice(0, 3).flatMap((m) => relationshipRanges(m.totalSharedCm).candidates.map((c) => c.labelZh)))];
  const summary = {
    profile_id: profile?.profileId ?? 'none',
    test_type: profile?.testType ?? 'unknown',
    provider: profile?.provider ?? 'unknown',
    genome_build: profile?.genomeBuild ?? 'unknown',
    match_count: matchCount,
    shared_match_count: dataset.sharedMatches.length,
    cluster_count: dataset.clusters.length,
    segment_count: dataset.segments.length,
    segment_bearing_match_count: new Set(dataset.segments.map((s) => s.matchId)).size,
    top_cm_bucket: bucket,
    candidate_relationship_labels: labels,
    hypothesis_ids: [],
    claim_ids: dataset.claims.map((c) => c.claimId),
    consent_status: dataset.consents[0]?.status ?? 'none',
    data_quality_summary: qualityFlags(dataset.matches, dataset.segments, dataset.sharedMatches, dataset.haplogroups).map((f) => f.code),
    fields_sent: [] as string[],
    receiver: 'cloud_ai_opt_in',
    purpose: 'family_history_research_explanation',
    withdraw_instructions: '在「数据与隐私设置」中撤回云端 AI 授权并删除本地 DNA 数据。',
  };
  summary.fields_sent = Object.keys(summary);
  return summary;
}

export function deletionBoundaryStatement(): string {
  return DELETION_BOUNDARY;
}

// ---------- synthetic fictional demo dataset ----------
export const DEMO_DNA_MATCHES_CSV = [
  '# synthetic fictional 虚构 — uRoot DNA 演示数据，不对应任何真实人物',
  'match_id,external_match_id,display_alias,total_shared_cm,segment_count,largest_segment_cm,provider_relationship_raw,shared_match_refs,linked_person_ref',
  'SYN-M-001,EXT-001,虚构匹配甲,850,3,120,1st-2nd cousin,SYN-M-002|SYN-M-003,P000002',
  'SYN-M-002,EXT-002,虚构匹配乙,420,2,85,2nd cousin,SYN-M-001|SYN-M-003,P000003',
  'SYN-M-003,EXT-003,虚构匹配丙,180,2,60,3rd cousin,SYN-M-001|SYN-M-002,P000004',
  'SYN-M-004,EXT-004,虚构匹配丁,90,1,40,3rd-4th cousin,,',
  'SYN-M-005,EXT-005,虚构匹配戊,35,1,20,distant cousin,,',
].join('\n');

export const DEMO_DNA_SEGMENTS_CSV = [
  '# synthetic fictional 虚构 — 片段坐标演示数据',
  'segment_id,match_id,chromosome,start_position,end_position,snp_count,genome_build,phase',
  'SYN-S-001,SYN-M-001,1,10000000,30000000,5000,GRCh38,paternal',
  'SYN-S-002,SYN-M-002,1,15000000,35000000,4800,GRCh38,maternal',
  'SYN-S-003,SYN-M-003,1,12000000,28000000,4500,GRCh38,unknown',
  'SYN-S-004,SYN-M-001,2,5000000,12000000,2200,GRCh38,paternal',
  'SYN-S-005,SYN-M-004,1,16000000,26000000,3000,GRCh37,unknown',
  'SYN-S-006,SYN-M-002,2,6000000,11000000,1800,GRCh38,unknown',
].join('\n');

export const DEMO_DNA_SHARED_CSV = [
  '# synthetic fictional 虚构 — 共享匹配演示数据',
  'match_id,shared_match_id',
  'SYN-M-001,SYN-M-002',
  'SYN-M-002,SYN-M-003',
  'SYN-M-001,SYN-M-003',
  'SYN-M-003,SYN-M-004',
].join('\n');

export const DEMO_DNA_HAPLO_CSV = [
  '# synthetic fictional 虚构 — 单倍群演示数据',
  'observation_id,profile_id,lineage_type,haplogroup,terminal_snp,provider,resolution,observation_date,source_ref',
  'SYN-H-001,SYN-PROFILE-001,y_dna,R1b-M269,M269,uroot,terminal_snp,2026-01-01,demo',
  'SYN-H-002,SYN-PROFILE-001,mt_dna,H1a1,m.16278T,uroot,terminal_snp,2026-01-01,demo',
].join('\n');

export function loadDemoDnaDataset(profileId = 'SYN-PROFILE-001', atlasPeople?: { id: string }[]): DNADataset {
  const importedAt = '2026-01-01T00:00:00Z';
  const m = importDnaMatches(DEMO_DNA_MATCHES_CSV, 'synthetic-matches.csv', { profileId, importedAt });
  const s = importDnaSegments(DEMO_DNA_SEGMENTS_CSV, 'synthetic-segments.csv', { profileId, importedAt });
  const e = importDnaSharedMatches(DEMO_DNA_SHARED_CSV, 'synthetic-shared-matches.csv', { profileId, importedAt });
  const h = importDnaHaplogroups(DEMO_DNA_HAPLO_CSV, 'synthetic-haplogroups.csv', { profileId, importedAt });
  const demoPeople = new Set(atlasPeople?.map((p) => p.id) ?? ['P000002', 'P000003', 'P000004']);
  const matches = m.matches.map((x) => ({ ...x, linkedPersonRef: x.linkedPersonRef && demoPeople.has(x.linkedPersonRef) ? x.linkedPersonRef : null }));
  const dataset: DNADataset = {
    ...emptyDnaDataset(),
    profiles: [{ ...m.profile, ownerPersonRef: demoPeople.has('P000001') ? 'P000001' : null }],
    matches,
    segments: s.segments,
    sharedMatches: e.edges,
    haplogroups: h.observations,
    consents: [{
      consentId: 'SYN-CONSENT-001', subjectRef: profileId, provider: 'uroot', scope: ['family_history_research'],
      purpose: 'family_history_research', grantedAt: '2026-01-01', status: 'granted', notes: '虚构演示授权记录，不对应真实个人。',
    }],
    importReports: [m.report, s.report, e.report, h.report],
    updatedAt: importedAt,
  };
  dataset.clusters = clusterMatches(profileId, dataset.matches, dataset.sharedMatches);
  dataset.triangulations = findTriangulations(profileId, groupSegmentsByMatch(dataset.segments));
  return dataset;
}

export function groupSegmentsByMatch(segments: DNASegment[]): Record<string, DNASegment[]> {
  const out: Record<string, DNASegment[]> = {};
  for (const s of segments) (out[s.matchId] ??= []).push(s);
  return out;
}

/** Recompute deterministic derived records (clusters, triangulations) for every profile. */
export function recomputeDerived(dataset: DNADataset): DNADataset {
  const profileIds = [...new Set([...dataset.profiles.map((p) => p.profileId), ...dataset.matches.map((m) => m.profileId)])];
  const clusters: DNACluster[] = [];
  const triangulations: DNATriangulation[] = [];
  const segmentsByMatch = groupSegmentsByMatch(dataset.segments);
  for (const pid of profileIds) {
    clusters.push(...clusterMatches(pid, dataset.matches.filter((m) => m.profileId === pid), dataset.sharedMatches));
    triangulations.push(...findTriangulations(pid, segmentsByMatch));
  }
  return { ...dataset, clusters, triangulations, updatedAt: new Date().toISOString() };
}

export const HYPOTHESIS_REQUIRED_FIELDS = [
  'hypothesisId', 'peopleInvolved', 'dnaDataRefs', 'matches', 'segments', 'candidateGenealogicalPaths', 'historicalSources',
  'supportingEvidence', 'opposingEvidence', 'unresolvedQuestions', 'missingData', 'reasoningMethod', 'aiModel', 'aiModelVersion',
  'executionMode', 'humanReviewStatus',
] as const;
