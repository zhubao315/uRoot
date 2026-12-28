// Cross-device Vault ZIP exchange: preserves original relative paths & file
// contents (so exports are restorable Vaults, not just parsed Atlas views).
import type { AtlasData } from './gedcom';
import { parseVaultMarkdown, type VaultMarkdownInput } from './vault-import';
import { readZip, safeZipPath, writeZip, type ZipEntry, type ZipImportResult } from './zip';

const TEXT_EXTS = /\.(md|markdown|ya?ml|json|txt|csv)$/i;
const decoder = new TextDecoder('utf-8', { fatal: true });
const encoder = new TextEncoder();

export type VaultZipPreview = {
  fileName: string;
  zip: ZipImportResult;
  atlas: AtlasData | null;
  markdownInputs: VaultMarkdownInput[];
  skippedBinary: number;
  error?: string;
};

/** Inspect a Vault ZIP without applying it; returns a preview report. */
export async function previewVaultZip(buffer: ArrayBuffer, fileName = 'vault.zip'): Promise<VaultZipPreview> {
  const zip = await readZip(buffer);
  const markdownInputs: VaultMarkdownInput[] = [];
  let skippedBinary = 0;
  for (const entry of zip.entries) {
    const path = safeZipPath(entry.path);
    if (!TEXT_EXTS.test(path)) { skippedBinary += 1; continue; }
    try {
      markdownInputs.push({ path, text: decoder.decode(entry.bytes) });
    } catch {
      skippedBinary += 1;
    }
  }
  if (!markdownInputs.length) {
    return { fileName, zip, atlas: null, markdownInputs, skippedBinary, error: 'ZIP 中没有可读取的 UTF-8 Markdown / YAML 文件。' };
  }
  const warnings = [...zip.warnings];
  try {
    const atlas = parseVaultMarkdown(markdownInputs, fileName, { allowPartial: true });
    atlas.warnings = [...atlas.warnings, ...warnings];
    return { fileName, zip, atlas, markdownInputs, skippedBinary };
  } catch (cause) {
    return {
      fileName, zip, atlas: null, markdownInputs, skippedBinary,
      error: cause instanceof Error ? cause.message : '无法解析 ZIP 中的 Vault 文件。',
    };
  }
}

/** Export a restorable Vault ZIP from original text files (preferred) or from a serialized AtlasData. */
export function exportVaultZip(
  originalFiles: VaultMarkdownInput[],
  atlas: AtlasData | null,
  fileName: string,
): Uint8Array {
  const entries: ZipEntry[] = [];
  const seen = new Set<string>();
  for (const file of originalFiles) {
    const path = safeZipPath(file.path);
    if (seen.has(path)) continue;
    seen.add(path);
    entries.push({ path, bytes: encoder.encode(file.text) });
  }
  // If no original files were retained, write an honest, clearly-labeled
  // Atlas-derived snapshot (NOT a full Vault backup).
  if (!entries.length && atlas) {
    entries.push({
      path: '_meta/uroot-atlas-export.json',
      bytes: encoder.encode(JSON.stringify({
        notice: '此文件由 Family Atlas 解析视图导出，非完整 Vault 备份；完整备份请导入原始 Vault ZIP。',
        exported_at: new Date().toISOString(),
        source: fileName,
        atlas,
      }, null, 2)),
    });
  }
  return writeZip(entries);
}
