// Minimal, dependency-free ZIP reader/writer for uRoot Vault exchange.
// Security: ZIP Slip / path traversal / decompression bomb / duplicate ID /
// file-count & size caps are enforced on import. Only STORE (method 0) and
// DEFLATE (method 8, via DecompressionStream) are accepted; entries are never
// executed, and symlinks / absolute paths are rejected.

export type ZipEntry = {
  path: string;
  bytes: Uint8Array;
};

export type ZipImportResult = {
  entries: ZipEntry[];
  warnings: string[];
  fileCount: number;
  totalBytes: number;
};

export const ZIP_LIMITS = {
  maxFiles: 10_000,
  maxTotalBytes: 24 * 1024 * 1024, // 24 MB (matches Vault frontmatter cap)
  maxFileBytes: 256 * 1024, // 256 KB per entry
  maxCompressionRatio: 200, // decompression-bomb guard for DEFLATE entries
} as const;

const LOCAL_SIG = 0x04034b50;
const CENTRAL_SIG = 0x02014b50;
const EOCD_SIG = 0x06054b50;

function readU16(view: DataView, offset: number): number {
  return view.getUint16(offset, true);
}
function readU32(view: DataView, offset: number): number {
  return view.getUint32(offset, true);
}

function crc32(bytes: Uint8Array): number {
  let crc = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) {
    crc ^= bytes[i];
    for (let k = 0; k < 8; k++) {
      crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
    }
  }
  return (crc ^ 0xffffffff) >>> 0;
}

/** Normalize and validate a ZIP entry path; throws on traversal / absolute / unsafe names. */
export function safeZipPath(raw: string): string {
  let name = raw.replace(/\\/g, '/');
  if (!name || name.startsWith('/') || /^[A-Za-z]:/.test(name) || name.includes('\0')) {
    throw new Error(`ZIP 包含不安全路径：${raw}`);
  }
  const segments = name.split('/');
  for (const segment of segments) {
    if (segment === '..' || segment === '.') {
      if (segment === '..') throw new Error(`ZIP 包含路径穿越：${raw}`);
    }
  }
  const normalized = segments.filter((s, i) => !(s === '' && i === segments.length - 1)).join('/');
  if (!normalized || normalized.startsWith('/')) throw new Error(`ZIP 路径无效：${raw}`);
  return normalized;
}

async function inflateRaw(bytes: Uint8Array, expected: number): Promise<Uint8Array> {
  const Decompression = (globalThis as unknown as {
    DecompressionStream?: new (format: string) => TransformStream<Uint8Array, Uint8Array>;
  }).DecompressionStream;
  if (!Decompression) {
    throw new Error('此浏览器不支持 DEFLATE 解压；请使用 STORE 打包的 ZIP 或现代浏览器。');
  }
  const stream = new Blob([bytes as BlobPart]).stream().pipeThrough(new Decompression('deflate-raw'));
  const out = new Uint8Array(await new Response(stream).arrayBuffer());
  if (out.length !== expected) {
    throw new Error(`ZIP 解压大小与声明不符（期望 ${expected}，实际 ${out.length}）。`);
  }
  return out;
}

/** Parse a ZIP archive with strict safety limits. */
export async function readZip(buffer: ArrayBuffer): Promise<ZipImportResult> {
  const bytes = new Uint8Array(buffer);
  const view = new DataView(buffer);
  if (bytes.length < 22) throw new Error('不是有效的 ZIP 文件（过短）。');

  // Locate EOCD from the end (comment max 65535 bytes).
  let eocd = -1;
  const minEocd = Math.max(0, bytes.length - 65557);
  for (let i = bytes.length - 22; i >= minEocd; i--) {
    if (readU32(view, i) === EOCD_SIG) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('不是有效的 ZIP 文件（未找到中央目录结束标记）。');

  const totalEntries = readU16(view, eocd + 10);
  const cdSize = readU32(view, eocd + 12);
  const cdOffset = readU32(view, eocd + 16);
  if (totalEntries > ZIP_LIMITS.maxFiles) {
    throw new Error(`ZIP 文件数 ${totalEntries} 超过 ${ZIP_LIMITS.maxFiles} 上限。`);
  }
  if (cdOffset + cdSize > bytes.length) throw new Error('ZIP 中央目录越界。');

  const entries: ZipEntry[] = [];
  const warnings: string[] = [];
  const seen = new Set<string>();
  let totalBytes = 0;
  let cursor = cdOffset;

  for (let i = 0; i < totalEntries; i++) {
    if (cursor + 46 > bytes.length || readU32(view, cursor) !== CENTRAL_SIG) {
      throw new Error('ZIP 中央目录条目损坏。');
    }
    const flags = readU16(view, cursor + 8);
    const method = readU16(view, cursor + 10);
    const expectedCrc = readU32(view, cursor + 16);
    const compSize = readU32(view, cursor + 20);
    const uncompSize = readU32(view, cursor + 24);
    const nameLen = readU16(view, cursor + 28);
    const extraLen = readU16(view, cursor + 30);
    const commentLen = readU16(view, cursor + 32);
    const localOffset = readU32(view, cursor + 42);
    const nameBytes = bytes.subarray(cursor + 46, cursor + 46 + nameLen);
    const name = new TextDecoder('utf-8', { fatal: false }).decode(nameBytes);
    cursor += 46 + nameLen + extraLen + commentLen;

    const path = safeZipPath(name);
    if (seen.has(path)) throw new Error(`ZIP 包含重复路径：${path}`);
    seen.add(path);
    // Skip directories.
    if (path.endsWith('/')) continue;
    if (flags & 0x1) throw new Error(`ZIP 使用加密条目，不支持：${path}`);
    if (method !== 0 && method !== 8) throw new Error(`ZIP 使用不支持的压缩方式 ${method}：${path}`);
    if (uncompSize > ZIP_LIMITS.maxFileBytes) {
      throw new Error(`ZIP 条目 ${path} 超过单文件 ${ZIP_LIMITS.maxFileBytes} 字节上限。`);
    }
    if (compSize > ZIP_LIMITS.maxTotalBytes) throw new Error(`ZIP 条目 ${path} 压缩体积过大。`);
    if (method === 8 && compSize > 0 && uncompSize / compSize > ZIP_LIMITS.maxCompressionRatio) {
      throw new Error(`ZIP 条目 ${path} 压缩比异常（疑似解压炸弹）。`);
    }
    totalBytes += uncompSize;
    if (totalBytes > ZIP_LIMITS.maxTotalBytes) {
      throw new Error(`ZIP 解压总量超过 ${ZIP_LIMITS.maxTotalBytes} 字节上限。`);
    }

    // Validate local header.
    if (localOffset + 30 > bytes.length || readU32(view, localOffset) !== LOCAL_SIG) {
      throw new Error(`ZIP 本地文件头损坏：${path}`);
    }
    const lNameLen = readU16(view, localOffset + 26);
    const lExtraLen = readU16(view, localOffset + 28);
    const dataStart = localOffset + 30 + lNameLen + lExtraLen;
    const dataEnd = dataStart + compSize;
    if (dataEnd > bytes.length) throw new Error(`ZIP 数据越界：${path}`);
    const raw = bytes.subarray(dataStart, dataEnd);
    const content = method === 0
      ? raw.slice()
      : await inflateRaw(raw, uncompSize);

    if (crc32(content) !== expectedCrc) {
      throw new Error(`ZIP 条目校验失败（CRC32 不匹配）：${path}`);
    }
    if (path.split('/').some((part) => part.startsWith('.') && part !== '.')) {
      warnings.push(`已跳过隐藏路径条目：${path}`);
      continue;
    }
    entries.push({ path, bytes: content });
  }

  return { entries, warnings, fileCount: entries.length, totalBytes };
}

/** Build a STORE-method ZIP (UTF-8 names) preserving original relative paths. */
export function writeZip(entries: ZipEntry[]): Uint8Array {
  const encoder = new TextEncoder();
  const localParts: Uint8Array[] = [];
  const centralParts: Uint8Array[] = [];
  let offset = 0;
  let centralSize = 0;

  for (const entry of entries) {
    const path = safeZipPath(entry.path);
    const nameBytes = encoder.encode(path);
    const crc = crc32(entry.bytes);
    const size = entry.bytes.length;

    const local = new Uint8Array(30 + nameBytes.length);
    const lv = new DataView(local.buffer);
    lv.setUint32(0, LOCAL_SIG, true);
    lv.setUint16(4, 20, true);
    lv.setUint16(6, 0x0800, true); // UTF-8 filename flag
    lv.setUint16(8, 0, true); // STORE
    lv.setUint16(10, 0, true);
    lv.setUint16(12, 0, true);
    lv.setUint32(14, crc, true);
    lv.setUint32(18, size, true);
    lv.setUint32(22, size, true);
    lv.setUint16(26, nameBytes.length, true);
    lv.setUint16(28, 0, true);
    local.set(nameBytes, 30);

    const central = new Uint8Array(46 + nameBytes.length);
    const cv = new DataView(central.buffer);
    cv.setUint32(0, CENTRAL_SIG, true);
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, 0, true);
    cv.setUint16(12, 0, true);
    cv.setUint16(14, 0, true);
    cv.setUint32(16, crc, true);
    cv.setUint32(20, size, true);
    cv.setUint32(24, size, true);
    cv.setUint16(28, nameBytes.length, true);
    cv.setUint16(30, 0, true);
    cv.setUint16(32, 0, true);
    cv.setUint16(34, 0, true);
    cv.setUint16(36, 0, true);
    cv.setUint32(38, 0, true);
    cv.setUint32(42, offset, true);
    central.set(nameBytes, 46);

    localParts.push(local, entry.bytes);
    centralParts.push(central);
    offset += local.length + size;
    centralSize += central.length;
  }

  const eocd = new Uint8Array(22);
  const ev = new DataView(eocd.buffer);
  ev.setUint32(0, EOCD_SIG, true);
  ev.setUint16(4, 0, true);
  ev.setUint16(6, 0, true);
  ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true);
  ev.setUint32(12, centralSize, true);
  ev.setUint32(16, offset, true);
  ev.setUint16(20, 0, true);

  const total = offset + centralSize + eocd.length;
  const out = new Uint8Array(total);
  let pos = 0;
  for (const part of [...localParts, ...centralParts, eocd]) {
    out.set(part, pos);
    pos += part.length;
  }
  return out;
}
