import React, { useEffect, useMemo, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import demoGedcom from './demo.ged?raw';
import {
  emptyAtlas,
  eventYear,
  familyRelationLabel,
  parseGedcom,
  parseGedcomBytes,
  type AtlasData,
  type EvidenceSource,
  type Family,
  type Person,
  type PersonEvent,
} from './gedcom';
import { loadWorkspace } from './local-store';
import { parseVaultMarkdown, readMarkdownHead, readVaultDirectory, type VaultDirectoryHandle, type VaultMarkdownInput } from './vault-import';
import { exportVaultZip, previewVaultZip, type VaultZipPreview } from './vault-zip';
import { exportEncryptedBackup, importEncryptedBackup, listWorkspaces, saveWorkspace as saveWorkspaceV2, getWorkspace, deleteWorkspace as deleteWorkspaceV2, deleteLegacyWorkspace, type WorkspaceMeta } from './workspaces';
import { buildFamilyStory } from './story';
import { Icon, type IconName } from './icons';
import { emptyDnaDataset, loadDemoDnaDataset, qualityFlags as dnaQualityFlags, type DNADataset } from './dna';
import { getDnaStoreMeta, deleteDnaLocal, type DnaStoreMeta } from './dna-store';
import { detectConflicts, searchAll } from './evidence';
import { OverviewView } from './overview';
import { DnaView, type DnaSubView } from './dna-view';
import { EvidenceView } from './evidence-view';
import { SettingsView } from './settings-view';
import { PublicResearchSection, PublicResearchModal } from './public-research-view';
import { AncestryCatalogView } from './ancestry-catalog-view';
import { loadPublicIndex, queryPublicIndex, type PublicIndex, type PublicIndexItem } from './public-research';
import './tokens.css';
import {
  GESTURE_LIMITS,
  classifyTap,
  panViewport,
  pinchCenter,
  pinchDistance,
  pinchFactor,
  resetViewport,
  zoomViewport,
  type Viewport,
} from './gestures';
import './styles.css';
import './modules.css';

type View = 'overview' | 'workspaces' | 'tree' | 'ancestry' | 'dna' | 'sources' | 'evidence' | 'timeline' | 'story' | 'settings';

const views: { id: View; label: string; icon: IconName; ready: boolean }[] = [
  { id: 'overview', label: '研究总览', icon: 'home', ready: true },
  { id: 'workspaces', label: '研究项目', icon: 'layers', ready: true },
  { id: 'tree', label: '家族图谱', icon: 'tree', ready: true },
  { id: 'ancestry', label: '姓氏与宗族', icon: 'book', ready: true },
  { id: 'dna', label: 'DNA 亲缘研究', icon: 'dna', ready: true },
  { id: 'sources', label: '历史档案中心', icon: 'archive', ready: true },
  { id: 'evidence', label: '证据核验中心', icon: 'evidence', ready: true },
  { id: 'timeline', label: '时间线与迁徙地图', icon: 'clock', ready: true },
  { id: 'story', label: '家族研究报告', icon: 'report', ready: true },
  { id: 'settings', label: '数据与隐私设置', icon: 'settings', ready: true },
];

const BOTTOM_NAV: View[] = ['overview', 'tree', 'dna', 'evidence', 'settings'];

function personRef(id: string, people: Person[]) {
  return people.find((person) => person.id === id || person.xref === id);
}

function familyRef(id: string, families: Family[]) {
  return families.find((family) => family.id === id || family.xref === id);
}

function sourceFor(id: string, sources: EvidenceSource[]) {
  return sources.find((source) => source.id === id || source.id === `GEDCOM:${id}`);
}

function sourceIdsForEvent(event: PersonEvent) {
  return [...new Set(event.sourceIds)];
}

function sourceCountLabel(count: number) {
  return count === 1 ? '1 条来源' : `${count} 条来源`;
}

function privacyLabel(status: Person['livingStatus']) {
  if (status === 'deceased') return '已故记录';
  return status === 'living' ? '在世记录' : '生存状态未知';
}

function researchStatusLabel(status?: string) {
  const labels: Record<string, string> = {
    lead: '线索',
    transcribed: '已转录',
    reviewed: '已复核',
    corroborated: '多来源印证',
    verified: '已验证',
    rejected: '已否定',
  };
  return status ? `${labels[status] ?? status} · 原文件状态` : '';
}

function evidenceTierLabel(tier?: string) {
  const labels: Record<string, string> = { strong_signal: '强信号', moderate_signal: '中信号', speculative: '推测' };
  return tier ? `${labels[tier] ?? tier} · 原文件层级` : '';
}

function compactRelationLabel(relation: string) {
  const labels: Record<string, string> = {
    biological: '生物学标记',
    adopted: '收养标记',
    foster: '寄养标记',
    jisi: '嗣亲标记',
    lineage_designated: '承祧标记',
    step: '继亲标记',
    unknown: '关系未详',
  };
  return labels[relation] ?? `${relation}（原文件）`;
}

function storageMessage(state: 'checking' | 'empty' | 'saved' | 'unavailable', matchesCurrent: boolean) {
  if (state === 'checking') return '正在检查此浏览器中是否有已保存副本。';
  if (state === 'saved' && matchesCurrent) return '你已选择将当前资料保存在此浏览器；副本未加密，不会同步到其他设备。';
  if (state === 'saved') return '当前资料只在此标签页内存中；浏览器里还保留着另一份先前保存的副本。';
  if (state === 'unavailable') return '当前资料只在此标签页内存中；此浏览器的本地保存不可用。';
  return '当前资料只在此标签页内存中；刷新或关闭页面即清除。你可以选择保存到此浏览器。';
}

function App() {
  const [atlas, setAtlas] = useState<AtlasData>(() => emptyAtlas());
  const [dna, setDna] = useState<DNADataset>(() => emptyDnaDataset());
  const [dnaMeta, setDnaMeta] = useState<DnaStoreMeta | null>(null);
  const [cloudOptIn, setCloudOptIn] = useState(false);
  const [dnaSubView, setDnaSubView] = useState<DnaSubView>('overview');
  const [view, setView] = useState<View>('overview');
  const [selectedId, setSelectedId] = useState('');
  const [query, setQuery] = useState('');
  const [globalQuery, setGlobalQuery] = useState('');
  const [publicIndex, setPublicIndex] = useState<PublicIndex | null>(null);
  const [publicSeed, setPublicSeed] = useState<string | null>(null);
  const [publicRefs, setPublicRefs] = useState<PublicIndexItem[]>([]);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [online, setOnline] = useState(navigator.onLine);
  const [offlineStatus, setOfflineStatus] = useState<'preparing' | 'ready' | 'unavailable'>('preparing');
  const [storageState, setStorageState] = useState<'checking' | 'empty' | 'saved' | 'unavailable'>('checking');
  const [currentMatchesSaved, setCurrentMatchesSaved] = useState(false);
  const [saveConsent, setSaveConsent] = useState(false);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [pendingVaultFiles, setPendingVaultFiles] = useState<VaultMarkdownInput[]>([]);
  const [zipPreview, setZipPreview] = useState<VaultZipPreview | null>(null);
  const [workspaces, setWorkspaces] = useState<WorkspaceMeta[]>([]);
  const [backupPassword, setBackupPassword] = useState('');
  const [theme, setTheme] = useState<'light' | 'dark' | 'system'>(() => {
    try { return (localStorage.getItem('uroot-theme') as 'light' | 'dark' | 'system') || 'system'; } catch { return 'system'; }
  });
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [swUpdate, setSwUpdate] = useState(false);
  const [installPrompt, setInstallPrompt] = useState<Event | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);
  const vaultFileInput = useRef<HTMLInputElement>(null);
  const zipInput = useRef<HTMLInputElement>(null);
  const backupInput = useRef<HTMLInputElement>(null);
  const saveDialog = useRef<HTMLDialogElement>(null);
  const deleteDialog = useRef<HTMLDialogElement>(null);
  const userChangedWorkspace = useRef(false);

  useEffect(() => {
    const onlineHandler = () => setOnline(true);
    const offlineHandler = () => setOnline(false);
    window.addEventListener('online', onlineHandler);
    window.addEventListener('offline', offlineHandler);
    return () => {
      window.removeEventListener('online', onlineHandler);
      window.removeEventListener('offline', offlineHandler);
    };
  }, []);

  useEffect(() => {
    let active = true;
    loadWorkspace().then((stored) => {
      if (!active) return;
      if (stored) {
        setStorageState('saved');
        if (userChangedWorkspace.current) {
          setCurrentMatchesSaved(false);
          return;
        }
        setAtlas(stored.atlas);
        setSelectedId(stored.atlas.people[0]?.id ?? '');
        setCurrentMatchesSaved(true);
        setNotice(`已从此浏览器恢复 ${stored.atlas.fileName}。这是你先前选择保存的本地副本；请注意它未加密。`);
      } else {
        setStorageState('empty');
      }
    }).catch((cause: unknown) => {
      if (!active) return;
      // A v2 multi-workspace database already exists: legacy v1 reader reports VersionError,
      // which simply means there is no legacy copy to restore (v2 workspaces are listed separately).
      if (cause instanceof Error && /version/i.test(cause.message) && /less than/i.test(cause.message)) {
        setStorageState('empty');
        return;
      }
      setStorageState('unavailable');
      setNotice(cause instanceof Error ? `未能读取本地保存空间；仍可临时浏览。${cause.message}` : '未能读取本地保存空间；仍可临时浏览。');
    });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    const apply = () => {
      const dark = theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
      root.dataset.theme = dark ? 'dark' : 'light';
    };
    apply();
    try { localStorage.setItem('uroot-theme', theme); } catch { /* storage unavailable */ }
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    media.addEventListener('change', apply);
    return () => media.removeEventListener('change', apply);
  }, [theme]);

  useEffect(() => {
    if (!('serviceWorker' in navigator)) {
      setOfflineStatus('unavailable');
      return;
    }
    const swUrl = new URL('sw.js', document.baseURI);
    const scope = new URL('./', document.baseURI).pathname;
    navigator.serviceWorker.register(swUrl, { scope })
      .then((registration) => {
        navigator.serviceWorker.addEventListener('message', (event) => {
          if (event.data?.type === 'SW_ACTIVATED') setSwUpdate(false);
        });
        registration.addEventListener('updatefound', () => {
          const installing = registration.installing;
          installing?.addEventListener('statechange', () => {
            if (installing.state === 'installed' && navigator.serviceWorker.controller) setSwUpdate(true);
          });
        });
        return navigator.serviceWorker.ready;
      })
      .then(() => setOfflineStatus('ready'))
      .catch(() => setOfflineStatus('unavailable'));
    const onPrompt = (event: Event) => { event.preventDefault(); setInstallPrompt(event); };
    window.addEventListener('beforeinstallprompt', onPrompt);
    return () => window.removeEventListener('beforeinstallprompt', onPrompt);
  }, []);

  useEffect(() => {
    listWorkspaces().then(setWorkspaces).catch(() => setWorkspaces([]));
    getDnaStoreMeta().then(setDnaMeta).catch(() => setDnaMeta(null));
  }, []);

  const refreshWorkspaces = () => { listWorkspaces().then(setWorkspaces).catch(() => setWorkspaces([])); };
  const refreshDnaMeta = () => { getDnaStoreMeta().then(setDnaMeta).catch(() => setDnaMeta(null)); };
  const notify = (message: string, isError = false) => { if (isError) setError(message); else { setError(''); setNotice(message); } };
  const navigate = (target: string) => {
    const allowed: View[] = ['overview', 'workspaces', 'tree', 'dna', 'sources', 'evidence', 'timeline', 'story', 'settings'];
    const resolved = target === 'report' ? 'story' : target === 'map' ? 'timeline' : target;
    const next = allowed.includes(resolved as View) ? (resolved as View) : 'overview';
    setView(next);
    setError('');
    setMobileNavOpen(false);
  };
  const openDnaSub = (sub: string) => {
    setDnaSubView(sub as DnaSubView);
    navigate('dna');
  };

  const conflicts = useMemo(() => detectConflicts(atlas, dna), [atlas, dna]);
  const qualityFlags = useMemo(() => (dna.profiles.length ? dnaQualityFlags(dna.matches, dna.segments, dna.sharedMatches, dna.haplogroups) : []), [dna]);
  const globalResults = useMemo(() => searchAll(atlas, dna, conflicts, globalQuery), [atlas, dna, conflicts, globalQuery]);
  const publicGlobalResults = useMemo(
    () => (publicIndex && globalQuery.trim() ? queryPublicIndex(publicIndex, globalQuery, { limit: 4 }) : []),
    [publicIndex, globalQuery],
  );
  useEffect(() => {
    let alive = true;
    loadPublicIndex().then(({ index }) => { if (alive) setPublicIndex(index); }).catch(() => undefined);
    return () => { alive = false; };
  }, []);
  const openPublicResearch = (seed: string) => setPublicSeed(seed);
  const confirmPublicReference = (item: PublicIndexItem) => {
    setPublicRefs((prev) => (prev.some((x) => `${x.category}:${x.id}` === `${item.category}:${item.id}`) ? prev : [...prev, item]));
    setNotice(`已将「${item.title}」记录为当前研究参考；不会自动写入正式 Vault 或生成亲属关系。`);
  };
  const hasAnyData = atlas.people.length > 0 || atlas.families.length > 0 || atlas.sources.length > 0 || dna.profiles.length > 0 || dna.matches.length > 0;
  const hasDnaData = dna.profiles.length > 0 || dna.matches.length > 0;

  const selected = atlas.people.find((person) => person.id === selectedId) ?? atlas.people[0];
  const filteredPeople = useMemo(() => atlas.people
    .filter((person) => `${person.name} ${person.rawName} ${person.xref}`.toLocaleLowerCase().includes(query.trim().toLocaleLowerCase()))
    .toSorted((a, b) => a.name.localeCompare(b.name, 'zh-Hans')),
  [atlas.people, query]);

  const handleImport = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = '';
    if (!file) return;
    setError('');
    if (file.size > 20 * 1024 * 1024) {
      setError('文件超过 20 MB。为避免浏览器内存压力，当前版本暂不导入更大的 GEDCOM。');
      return;
    }
    userChangedWorkspace.current = true;
    try {
      const imported = parseGedcomBytes(await file.arrayBuffer(), file.name);
      setAtlas(imported);
      setCurrentMatchesSaved(false);
      setPendingVaultFiles([]);
      setSelectedId(imported.people[0]?.id ?? '');
      setView('tree');
      setQuery('');
      setNotice(`已在本地载入 ${file.name}。共识别 ${imported.people.length} 位人物、${imported.families.length} 个家庭、${imported.sources.length} 条来源；未上传、未保存。`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '无法读取这个 GEDCOM 文件。');
    }
  };

  const applyImportedVault = (imported: AtlasData, importedFileName: string, retainStagedFiles = false) => {
    setAtlas({ ...imported, fileName: importedFileName });
    setCurrentMatchesSaved(false);
    setSelectedId(imported.people[0]?.id ?? '');
    setView('tree');
    setQuery('');
    setError('');
    if (!retainStagedFiles) setPendingVaultFiles([]);
    setNotice(`已在本地读取 ${importedFileName}：${imported.people.length} 位人物、${imported.families.length} 个家庭、${imported.sources.length} 条来源、${imported.migrations?.length ?? 0} 条迁徙记录。只读 frontmatter，未上传或修改原 Vault。`);
  };

  const openVaultPicker = async () => {
    setError('');
    const pickerWindow = window as Window & { showDirectoryPicker?: (options?: { mode: 'read' }) => Promise<VaultDirectoryHandle> };
    if (!pickerWindow.showDirectoryPicker) {
      vaultFileInput.current?.click();
      return;
    }
    try {
      const directory = await pickerWindow.showDirectoryPicker.call(window, { mode: 'read' });
      userChangedWorkspace.current = true;
      const { files, directoryName } = await readVaultDirectory(directory);
      const imported = parseVaultMarkdown(files, directoryName);
      applyImportedVault(imported, directoryName);
    } catch (cause) {
      if (cause instanceof DOMException && cause.name === 'AbortError') return;
      setError(cause instanceof Error ? cause.message : '无法读取这个 Vault 文件夹。');
    }
  };

  const handleVaultFileInput = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(event.currentTarget.files ?? []);
    event.currentTarget.value = '';
    if (!selectedFiles.length) return;
    if (selectedFiles.length + pendingVaultFiles.length > 10_000) {
      setError('Markdown 文件总数超过 10,000 个限制。');
      return;
    }
    const supportedFiles = selectedFiles.filter((file) => /^(?:P\d{6}|FAM\d{6}|SRC\d{4}|PLACE\d{4}|MIG\d{4}|EVT\d{4})-.+\.md$/i.test(file.name)
      || /^uRoot-vault\.ya?ml$/i.test(file.name));
    if (!supportedFiles.length) {
      setError('所选批次中没有带 uRoot 实体 ID 的 Markdown 文件或 uRoot-vault.yml。');
      return;
    }
    const pendingBytes = pendingVaultFiles.reduce((sum, input) => sum + new TextEncoder().encode(input.text).byteLength, 0);
    const nextBytes = supportedFiles.reduce((sum, file) => sum + Math.min(file.size, 256 * 1024), 0);
    if (pendingBytes + nextBytes > 24 * 1024 * 1024) {
      setError('Vault frontmatter 超过 24 MB 限制；请缩小选择范围后分批导入。');
      return;
    }
    userChangedWorkspace.current = true;
    setError('');
    try {
      const additions: VaultMarkdownInput[] = [];
      for (const file of supportedFiles) {
        const relativePath = (file as File & { webkitRelativePath?: string }).webkitRelativePath;
        additions.push(await readMarkdownHead(file, relativePath || file.name));
      }
      const combined = new Map(pendingVaultFiles.map((input) => [input.path, input]));
      for (const input of additions) combined.set(input.path, input);
      const allInputs = [...combined.values()];
      const imported = parseVaultMarkdown(allInputs, `选取的 Vault Markdown（${allInputs.length} 个文件）`, { allowPartial: true });
      setPendingVaultFiles(allInputs);
      if (imported.missingRequired?.length) {
        setNotice(`已暂存 ${allInputs.length} 个文件；还需要${imported.missingRequired.join('、')}记录。可继续选择其他文件夹中的实体 Markdown。`);
        return;
      }
      applyImportedVault(imported, `本地 Vault（${allInputs.length} 个文件）`, true);
      setPendingVaultFiles(allInputs);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '无法解析所选 Vault Markdown 文件。');
    }
  };

  const loadDemo = () => {
    userChangedWorkspace.current = true;
    const demo = parseGedcom(demoGedcom, 'synthetic-demo.ged');
    setAtlas(demo);
    setDna(loadDemoDnaDataset('SYN-PROFILE-001', demo.people));
    setCurrentMatchesSaved(false);
    setPendingVaultFiles([]);
    setSelectedId('P000003');
    setView('overview');
    setQuery('');
    setError('');
    setNotice('纯虚构演示数据已载入（含家谱与 DNA 合成样例）。人物、关系、匹配与来源均为合成内容，不对应真实家庭或档案。');
  };

  const clearLocalDna = async () => {
    if (!window.confirm('确定删除此浏览器中由 uRoot 保存的 DNA 加密副本与当前页面的 DNA 研究数据？此操作不会影响检测平台或已导出的外部文件。')) return;
    try {
      await deleteDnaLocal();
      setDna(emptyDnaDataset());
      refreshDnaMeta();
      setNotice('已删除本浏览器的 DNA 加密副本与当前页面 DNA 数据；删除边界见数据与隐私设置。');
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '删除 DNA 本地副本失败。');
    }
  };

  const handleZipImport = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = '';
    if (!file) return;
    setError('');
    try {
      const preview = await previewVaultZip(await file.arrayBuffer(), file.name);
      setZipPreview(preview);
      if (preview.error) {
        setError(preview.error);
        return;
      }
      setNotice(`ZIP 预览：${preview.zip.fileCount} 个文本文件、${(preview.zip.totalBytes / 1024).toFixed(1)} KB；识别 ${preview.atlas?.people.length ?? 0} 位人物、${preview.atlas?.families.length ?? 0} 个家庭。确认后应用到当前视图。`);
    } catch (cause) {
      setError(cause instanceof Error ? `ZIP 导入被拒绝：${cause.message}` : '无法读取 ZIP 文件。');
    }
  };

  const applyZipPreview = () => {
    if (!zipPreview?.atlas) return;
    userChangedWorkspace.current = true;
    setAtlas(zipPreview.atlas);
    setCurrentMatchesSaved(false);
    setPendingVaultFiles(zipPreview.markdownInputs);
    setSelectedId(zipPreview.atlas.people[0]?.id ?? '');
    setView('tree');
    setQuery('');
    setZipPreview(null);
    setError('');
    setNotice(`已从 ZIP 载入 ${zipPreview.fileName}；原始路径与文件内容已保留，可完整导出恢复。`);
  };

  const handleExportVaultZip = () => {
    try {
      const bytes = exportVaultZip(pendingVaultFiles, atlas, atlas.fileName);
      const url = URL.createObjectURL(new Blob([bytes as BlobPart], { type: 'application/zip' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `${atlas.fileName.replace(/\.[^.]+$/, '') || 'uroot-vault'}-vault.zip`;
      a.click();
      URL.revokeObjectURL(url);
      setNotice(`已导出 ZIP（${bytes.length} 字节，含 ${pendingVaultFiles.length || 1} 个文件）；保留原始目录结构与内容。`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '导出 ZIP 失败。');
    }
  };

  const handleExportEncryptedBackup = async () => {
    if (!backupPassword) { setError('请先输入加密备份口令。'); return; }
    try {
      const text = await exportEncryptedBackup(atlas, backupPassword);
      const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `${atlas.fileName.replace(/\.[^.]+$/, '') || 'uroot'}.uroot`;
      a.click();
      URL.revokeObjectURL(url);
      setBackupPassword('');
      setNotice('已导出 .uroot 加密备份（AES-GCM + PBKDF2，含完整性校验）；请妥善保管口令，遗忘无法恢复。');
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '加密备份导出失败。');
    }
  };

  const handleImportEncryptedBackup = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = '';
    if (!file) return;
    if (!backupPassword) { setError('请先输入备份解锁口令再选择 .uroot 文件。'); return; }
    try {
      const restored = await importEncryptedBackup(await file.text(), backupPassword, true);
      userChangedWorkspace.current = true;
      setAtlas(restored);
      setCurrentMatchesSaved(false);
      setPendingVaultFiles([]);
      setSelectedId(restored.people[0]?.id ?? '');
      setView('tree');
      setBackupPassword('');
      setNotice(`已验证并恢复加密备份 ${file.name}；作为独立研究项目保存。`);
      refreshWorkspaces();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '加密备份恢复失败。');
    }
  };

  const handleOpenWorkspace = async (meta: WorkspaceMeta) => {
    setError('');
    const password = meta.encrypted ? window.prompt('该研究项目已加密，请输入解锁口令：') : undefined;
    if (meta.encrypted && !password) return;
    try {
      const loaded = await getWorkspace(meta.workspace_id, password ?? undefined);
      if (!loaded) { setError('未能找到该研究项目。'); return; }
      userChangedWorkspace.current = true;
      setAtlas(loaded.atlas);
      setCurrentMatchesSaved(true);
      setStorageState('saved');
      setPendingVaultFiles([]);
      setSelectedId(loaded.atlas.people[0]?.id ?? '');
      setView('tree');
      setNotice(`已打开研究项目「${meta.name}」（${meta.encrypted ? '已解密' : '未加密'}）。`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '打开研究项目失败。');
    }
  };

  const handleDeleteWorkspace = async (meta: WorkspaceMeta) => {
    if (!window.confirm(`确定删除研究项目「${meta.name}」的本地副本？此操作不会修改你的原始文件。`)) return;
    try {
      await deleteWorkspaceV2(meta.workspace_id);
      refreshWorkspaces();
      setNotice(`已删除研究项目「${meta.name}」的本地副本。`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : '删除研究项目失败。');
    }
  };

  const openSaveDialog = () => {
    setSaveConsent(false);
    if (saveDialog.current && !saveDialog.current.open) saveDialog.current.showModal();
  };

  const openDeleteDialog = () => {
    if (deleteDialog.current && !deleteDialog.current.open) deleteDialog.current.showModal();
  };

  const saveCurrentWorkspace = async () => {
    if (!saveConsent || saving) return;
    setSaving(true);
    userChangedWorkspace.current = true;
    try {
      const encryptPassword = backupPassword || undefined;
      await saveWorkspaceV2(atlas, { name: atlas.fileName, password: encryptPassword });
      setStorageState('saved');
      setCurrentMatchesSaved(true);
      setError('');
      setNotice(encryptPassword
        ? `已将 ${atlas.fileName} 作为加密研究项目保存（AES-GCM）；请牢记口令。`
        : `已将 ${atlas.fileName} 保存到此浏览器为新研究项目。未加密副本不会上传或同步。`);
      setBackupPassword('');
      refreshWorkspaces();
      saveDialog.current?.close('saved');
    } catch (cause) {
      setError(cause instanceof Error ? `本地保存失败：${cause.message}` : '本地保存失败；当前标签页中的资料仍可继续浏览。');
      saveDialog.current?.close('error');
    } finally {
      setSaving(false);
    }
  };

  const removeSavedWorkspace = async () => {
    if (deleting) return;
    setDeleting(true);
    userChangedWorkspace.current = true;
    try {
      await deleteLegacyWorkspace();
      setStorageState('empty');
      setCurrentMatchesSaved(false);
      setError('');
      setNotice('已删除旧版保存副本；当前页面内存中的资料仍保留到你刷新或关闭页面。');
      deleteDialog.current?.close('deleted');
    } catch (cause) {
      setError(cause instanceof Error ? `删除保存副本失败：${cause.message}` : '删除保存副本失败。');
      deleteDialog.current?.close('error');
    } finally {
      setDeleting(false);
    }
  };

  const resetSaveDialog = () => {
    if (saveDialog.current) saveDialog.current.returnValue = '';
    setSaveConsent(false);
  };

  const resetDeleteDialog = () => {
    if (deleteDialog.current) deleteDialog.current.returnValue = '';
  };

  const filteredSourceCount = atlas.sources.length;

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">跳到主要内容</a>
      <aside className={`sidebar ${mobileNavOpen ? 'is-open' : ''}`} aria-label="uRoot 研究工作台">
        <a className="brand" href="../index.html" aria-label="返回 uRoot 主站首页">
          <img className="brand-mark" src="./logo-symbol-white.svg" alt="uRoot 标志" width="30" height="30"/>
          <span className="brand-copy"><strong>uRoot</strong><small>GLOBAL GENEALOGY &amp; GENETIC RESEARCH</small></span>
        </a>
        <div className="workspace-label">研究工作区 <span>LOCAL</span></div>
        <nav className="side-nav" aria-label="uRoot 研究工作台导航">
          {views.map((item) => (
            <button
              className={`nav-item ${view === item.id ? 'is-active' : ''} ${!item.ready ? 'is-planned' : ''}`}
              key={item.id}
              type="button"
              aria-current={view === item.id ? 'page' : undefined}
              onClick={() => navigate(item.id)}
            >
              <Icon name={item.icon} />
              <span>{item.label}</span>
              {item.id === 'tree' && atlas.people.length > 0 && <span className="nav-count">{atlas.people.length}</span>}
              {item.id === 'dna' && hasDnaData && <span className="nav-count">{dna.matches.length}</span>}
              {item.id === 'evidence' && conflicts.length > 0 && <span className="nav-count nav-count-warn">{conflicts.length}</span>}
              {item.id === 'workspaces' && workspaces.length > 0 && <span className="nav-count">{workspaces.length}</span>}
              {!item.ready && <span className="soon-dot" aria-label="规划中" />}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <nav className="site-links" aria-label="uRoot 站点导航">
            <a href="../index.html">主站首页 ↗</a>
            <a href="../research-center.html">公开资源中心 ↗</a>
            <a href="https://github.com/zhubao315/uRoot" target="_blank" rel="noopener">GitHub ↗</a>
          </nav>
          <div className="vault-card">
            <div className="vault-icon"><Icon name="shield" size={16} /></div>
            <div><strong>本地优先</strong><p>导入资料不会离开此设备；可选 AES-GCM 加密备份。</p></div>
          </div>
          <div className="sidebar-foot"><span className={`status-dot ${online ? 'is-online' : ''}`} />{online ? '当前在线' : '离线浏览'}<span className="foot-divider">·</span>{offlineStatus === 'ready' ? '缓存已就绪' : offlineStatus === 'preparing' ? '正在准备缓存' : '离线缓存不可用'}</div>
        </div>
      </aside>
      {mobileNavOpen && <button className="nav-backdrop" type="button" aria-label="关闭导航" onClick={() => setMobileNavOpen(false)} />}

      <div className="main-column">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button mobile-menu-button" type="button" aria-label={mobileNavOpen ? '关闭导航' : '打开导航'} onClick={() => setMobileNavOpen((v) => !v)}><Icon name={mobileNavOpen ? 'close' : 'menu'} /></button>
            <div className="breadcrumb"><span>uRoot</span><Icon name="chevron" size={14} /><strong>{views.find((item) => item.id === view)?.label ?? '研究工作台'}</strong></div>
          </div>
          <div className="topbar-search">
            <Icon name="search" size={15} />
            <label className="visually-hidden" htmlFor="global-search">全局搜索人物、DNA 匹配、档案、来源、证据与地名</label>
            <input id="global-search" type="search" placeholder="全局搜索：人物 / DNA 匹配 / 档案 / 证据 / 地名" value={globalQuery} onChange={(e) => setGlobalQuery(e.currentTarget.value)} />
            {globalQuery.trim() && (
              <div className="global-search-results" role="listbox" aria-label="全局搜索结果">
                {globalResults.length ? globalResults.map((r) => (
                  <button className="global-search-item" type="button" key={r.id} role="option" aria-selected={false} onClick={() => {
                    if (r.view === 'tree' && r.id.startsWith('person:')) setSelectedId(r.id.slice(7));
                    if (r.subview) setDnaSubView(r.subview as DnaSubView);
                    navigate(r.view);
                    setGlobalQuery('');
                  }}>
                    <span className="global-search-group">{r.group}</span>
                    <strong>{r.title}</strong>
                    <small>{r.detail}</small>
                  </button>
                )) : <div className="global-search-empty">当前私人研究空间没有匹配结果；可尝试姓名、ID、来源标题或冲突代码。</div>}
                {publicGlobalResults.map((r) => (
                  <button className="global-search-item" type="button" key={`public:${r.item.category}:${r.item.id}`} role="option" aria-selected={false} onClick={() => {
                    openPublicResearch(r.item.title);
                    setGlobalQuery('');
                  }}>
                    <span className="global-search-group">公开资料</span>
                    <strong>{r.item.title}</strong>
                    <small>{[r.item.source_id, r.item.authorization_status].filter(Boolean).join(' · ')}</small>
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="topbar-actions">
            <span className="local-pill"><span className={`status-dot ${online ? 'is-online' : ''}`} />{online ? '本地研究空间' : '离线研究空间'}</span>
            <button className="avatar-button" type="button" aria-label={theme === 'dark' ? '切换到亮色模式' : '切换到暗色模式'} onClick={() => setTheme((t) => t === 'dark' ? 'light' : 'dark')}><Icon name={theme === 'dark' ? 'sun' : 'moon'} size={16} /></button>
          </div>
        </header>

        <main id="main-content" className="main-content">
          <section className="page-intro" aria-labelledby="page-title">
            <div>
              <div className="eyebrow"><span className="eyebrow-rule" />UROOT WORKBENCH <span className="eyebrow-divider">/</span> <span>全球家族谱系与基因溯源研究</span></div>
              <h1 id="page-title">让每一条家族线索，<em>都有迹可循。</em></h1>
              <p>以证据为起点，关联家谱、DNA、档案与 AI 分析四条轨道；未知保留为未知，判断始终可以回到原始依据。</p>
            </div>
            <div className="intro-actions">
              <button className="button button-primary" type="button" onClick={() => fileInput.current?.click()}>
                <Icon name="upload" size={17} />导入 GEDCOM
              </button>
              <input ref={fileInput} className="visually-hidden" type="file" tabIndex={-1} accept=".ged,.gedcom,.txt,text/plain,application/octet-stream" onChange={handleImport} aria-label="选择 GEDCOM 文件" />
              <button className="button button-secondary" type="button" aria-describedby="vault-import-help" onClick={openVaultPicker}><Icon name="book" size={16} />{pendingVaultFiles.length ? `继续添加 (${pendingVaultFiles.length})` : '导入 Vault'}</button>
              <input ref={vaultFileInput} className="visually-hidden" type="file" tabIndex={-1} multiple accept=".md,.yml,.yaml,text/markdown,text/yaml" onChange={handleVaultFileInput} aria-label="选择 Vault Markdown 与元数据文件" />
              <button className="button button-secondary" type="button" onClick={() => { setDnaSubView('overview'); navigate('dna'); }}><Icon name="dna" size={16} />导入 DNA 匹配</button>
              <button className="button button-secondary" type="button" onClick={() => zipInput.current?.click()}><Icon name="upload" size={16} />导入 ZIP</button>
              <input ref={zipInput} className="visually-hidden" type="file" tabIndex={-1} accept=".zip,application/zip" onChange={handleZipImport} aria-label="选择 uRoot Vault ZIP 文件" />
              <button className="button button-secondary" type="button" onClick={handleExportVaultZip}><Icon name="download" size={16} />导出 ZIP</button>
              <button className="button button-secondary" type="button" onClick={loadDemo}>载入纯虚构演示</button>
              {pendingVaultFiles.length > 0 && <button className="text-button clear-vault-staging" type="button" onClick={() => { setPendingVaultFiles([]); setNotice('已清除分批导入暂存文件；当前浏览资料未改变。'); }}>清空 Vault 暂存</button>}
              <span className="import-help" id="vault-import-help">移动端不依赖文件夹选择器：可用 ZIP 或分批选择实体 .md 文件；ZIP 保留原始目录与内容。</span>
            </div>
          </section>

          {(swUpdate || installPrompt) && (
            <div className="pwa-banner" role="status">
              <span><Icon name="shield" size={16} />{swUpdate ? '应用有新版本可用' : '可安装到主屏幕，支持离线研究'}</span>
              {swUpdate ? <button className="text-button" type="button" onClick={() => { setSwUpdate(false); navigator.serviceWorker.controller?.postMessage({ type: 'SKIP_WAITING' }); }}>立即更新</button>
                : <button className="text-button" type="button" onClick={async () => { const prompt = installPrompt as Event & { prompt?: () => Promise<void> }; await prompt?.prompt?.(); setInstallPrompt(null); }}>安装应用</button>}
              <button className="text-button" type="button" onClick={() => { setSwUpdate(false); setInstallPrompt(null); }}>稍后</button>
            </div>
          )}

          {zipPreview && (
            <div className="zip-preview-banner" role="status">
              <div><strong>ZIP 导入预览</strong><span>{zipPreview.markdownInputs.length} 个文本文件 · {(zipPreview.zip.totalBytes / 1024).toFixed(1)} KB · 识别 {zipPreview.atlas?.people.length ?? 0} 位人物 / {zipPreview.atlas?.families.length ?? 0} 个家庭{zipPreview.skippedBinary ? ` · 跳过 ${zipPreview.skippedBinary} 个非文本/附件` : ''}</span></div>
              <div className="zip-preview-actions"><button className="button button-primary" type="button" disabled={!zipPreview.atlas} onClick={applyZipPreview}>应用到当前视图</button><button className="button button-secondary" type="button" onClick={() => setZipPreview(null)}>取消</button></div>
            </div>
          )}

          <div className="privacy-banner" role="note">
            <Icon name="shield" size={17} />
            <span><strong>隐私提醒</strong>　{storageMessage(storageState, currentMatchesSaved)} 本版本不上传，也不执行公开分享。</span>
            <span className="privacy-status">{offlineStatus === 'ready' ? '离线应用已就绪' : offlineStatus === 'preparing' ? '离线缓存准备中' : '离线功能不可用'}</span>
          </div>

          {(notice || error) && (
            <div className={`live-message ${error ? 'message-error' : ''}`} role={error ? 'alert' : 'status'} aria-live={error ? 'assertive' : 'polite'}>
              <span className="message-symbol">{error ? '!' : '✓'}</span><span>{error || notice}</span>
              <button type="button" className="message-close" aria-label="关闭提示" onClick={() => { setError(''); setNotice(''); }}>×</button>
            </div>
          )}

          {atlas.warnings.length > 0 && (
            <details className="warning-details">
              <summary><span className="warning-icon">!</span>导入检查：{atlas.warnings.length} 条提示 <span className="summary-hint">打开查看</span></summary>
              <ul>{atlas.warnings.map((warning, index) => <li key={`${index}-${warning}`}>{warning}</li>)}</ul>
            </details>
          )}

          {view !== 'overview' && hasAnyData && (
            <section className="metrics" aria-label="当前资料概览">
              <Metric icon="person" label="人物" value={atlas.people.length} detail="本地记录" />
              <Metric icon="tree" label="家庭关系" value={atlas.families.length} detail="保留原始类型" />
              <Metric icon="archive" label="来源记录" value={filteredSourceCount} detail="可回溯引用" />
              <Metric icon="dna" label="DNA 匹配" value={dna.matches.length} detail="仅生物学亲缘" />
            </section>
          )}

          {(view === 'tree' || view === 'ancestry' || view === 'timeline' || view === 'sources' || view === 'story' || view === 'workspaces') && (
            <div className="workbench-heading">
              <div><span className="section-kicker">YOUR FAMILY RESEARCH</span><h2>{views.find((item) => item.id === view)?.label ?? '研究工作台'}</h2></div>
              <div className="workbench-tools">
                <span className="file-label"><span className="file-type">{atlas.importKind === 'vault' ? 'VAULT' : 'GED'}</span>{atlas.fileName}</span>
                <button className="icon-button" type="button" onClick={() => fileInput.current?.click()} aria-label="更换 GEDCOM 文件"><Icon name="upload" /></button>
                <div className="storage-actions">
                  <span className={`storage-state storage-${storageState}`}><span className="storage-state-dot" />{storageState === 'checking' ? '检查本地保存' : storageState === 'saved' ? currentMatchesSaved ? '当前副本已保存' : '存在较早保存副本' : storageState === 'unavailable' ? '本地保存不可用' : '仅当前页面'}</span>
                  <button className="storage-save-button" type="button" disabled={storageState === 'checking' || storageState === 'unavailable'} onClick={openSaveDialog}>{storageState === 'saved' ? '另存研究项目' : '保存到此浏览器'}</button>
                  {storageState === 'saved' && <button className="storage-delete-button" type="button" onClick={openDeleteDialog}>删除旧副本</button>}
                </div>
              </div>
            </div>
          )}

          {view === 'overview' && (
            <OverviewView
              atlas={atlas}
              dna={dna}
              workspaceCount={workspaces.length}
              conflictsCount={conflicts.length}
              qualityFlags={qualityFlags}
              onNavigate={navigate}
              onImportGedcom={() => fileInput.current?.click()}
              onImportVault={openVaultPicker}
              onOpenDnaImport={() => { setDnaSubView('overview'); navigate('dna'); }}
              onLoadDemo={loadDemo}
              onCreateProject={openSaveDialog}
              onOpenDnaSub={openDnaSub}
            />
          )}

          {view === 'dna' && (
            <DnaView
              atlas={atlas}
              dna={dna}
              onChange={setDna}
              notify={notify}
              subView={dnaSubView}
              onSubView={setDnaSubView}
              cloudOptIn={cloudOptIn}
              onOpenSettings={() => navigate('settings')}
            />
          )}

          {view === 'ancestry' && <AncestryCatalogView index={publicIndex} onConfirmReference={confirmPublicReference} />}

          {view === 'evidence' && <EvidenceView atlas={atlas} dna={dna} onNavigate={navigate} notify={notify} onOpenPublicResearch={openPublicResearch} />}

          {view === 'settings' && (
            <SettingsView
              dna={dna}
              dnaMeta={dnaMeta}
              cloudOptIn={cloudOptIn}
              onCloudOptIn={setCloudOptIn}
              onClearDna={clearLocalDna}
              onOpenWorkspaces={() => navigate('workspaces')}
              onOpenSaveDialog={openSaveDialog}
            />
          )}

          {view === 'tree' && selected && (
            <div className="tree-layout">
              <section className="tree-panel panel" aria-labelledby="tree-heading">
                <div className="panel-heading tree-panel-heading">
                  <div><h3 id="tree-heading">世系视图</h3><p>关系仅按导入文件展示；点击人物查看其档案与来源。</p></div>
                  <div className="tree-heading-tools">
                    <div className="person-search"><Icon name="search" size={16} /><label className="visually-hidden" htmlFor="person-search">搜索人物</label><input id="person-search" type="search" list="person-options" placeholder="搜索姓名或 ID" value={query} onChange={(event) => {
                      const value = event.currentTarget.value;
                      setQuery(value);
                      const match = atlas.people.find((person) => person.name.toLocaleLowerCase() === value.trim().toLocaleLowerCase() || person.xref.toLocaleLowerCase() === value.trim().toLocaleLowerCase() || person.id.toLocaleLowerCase() === value.trim().toLocaleLowerCase());
                      if (match) setSelectedId(match.id);
                    }} /><datalist id="person-options">{filteredPeople.map((person) => <option key={person.id} value={person.name}>{person.id}</option>)}</datalist></div>
                    <div className="tree-legend"><span><i className="legend-node" />人物</span><span><i className="legend-line" />文件记录的关系</span></div>
                  </div>
                </div>
                <FamilyTree atlas={atlas} selected={selected} onSelect={setSelectedId} />
                <div className="tree-footnote"><span className="footnote-mark">i</span>树形关系来自 GEDCOM 的 FAM / FAMC 记录，不据姓名推断或合并人物。</div>
              </section>
              <aside className="profile-panel panel" aria-labelledby="profile-heading">
                <PersonProfile atlas={atlas} person={selected} onSelectSource={() => setView('sources')} onOpenPublicResearch={openPublicResearch} />
              </aside>
            </div>
          )}

          {view === 'timeline' && (
            <div className="timeline-and-map">
              <TimelineView atlas={atlas} onSelectPerson={(id) => { setSelectedId(id); navigate('tree'); }} />
              <MapView atlas={atlas} />
            </div>
          )}
          {view === 'sources' && (
            <div className="evidence-stack">
              {publicRefs.length > 0 && (
                <section className="panel" aria-labelledby="pr-refs-title">
                  <div className="panel-heading"><div><h3 id="pr-refs-title">已确认的公开研究参考</h3><p>由你主动加入的候选参考清单，仅存于当前会话，不写入正式 Vault。</p></div><span className="timeline-count">{publicRefs.length} 条</span></div>
                  <div className="pr-stats">{publicRefs.map((r) => <span key={`${r.category}:${r.id}`}><b>{r.title}</b>（{r.source_id || r.authorization_status}）</span>)}</div>
                </section>
              )}
              <PublicResearchSection onConfirmReference={confirmPublicReference} />
              <SourcesView atlas={atlas} onSelectPerson={(id) => { setSelectedId(id); navigate('tree'); }} />
            </div>
          )}
          {view === 'story' && <StoryView atlas={atlas} onSelectPerson={(id) => { setSelectedId(id); navigate('tree'); }} />}
          {view === 'workspaces' && (
            <WorkspacesView
              workspaces={workspaces}
              password={backupPassword}
              onPassword={setBackupPassword}
              onExportEncrypted={handleExportEncryptedBackup}
              onImportEncrypted={() => backupInput.current?.click()}
              onOpen={handleOpenWorkspace}
              onDelete={handleDeleteWorkspace}
            />
          )}
          <input ref={backupInput} className="visually-hidden" type="file" tabIndex={-1} accept=".uroot,.json,application/json" onChange={handleImportEncryptedBackup} aria-label="选择 .uroot 加密备份文件" />

          <dialog ref={saveDialog} className="privacy-dialog" aria-labelledby="save-dialog-title" aria-describedby="save-dialog-description" onClose={resetSaveDialog}>
            <div className="dialog-eyebrow"><Icon name="shield" size={16} />LOCAL STORAGE · OPTIONAL</div>
            <h1 id="save-dialog-title">保存到此浏览器</h1>
            <p id="save-dialog-description">uRoot 研究工作台会将{atlas.importKind === 'vault' ? '解析后的 Vault 视图' : '解析后的资料和完整原始 GEDCOM 文本'}作为独立研究项目保存在此浏览器 IndexedDB 中。{atlas.importKind === 'vault' && '原 Vault 文件保持不变；本地副本只包含工作台视图数据。'}资料不会上传或同步到其他设备。可设置口令启用 AES-GCM 本地加密。</p>
            <div className="dialog-warning"><strong>加密说明：</strong>留空则保存为未加密副本，同设备其他使用者可访问；填写口令则使用 Web Crypto AES-GCM + PBKDF2 加密（密钥不明文保存，遗忘无法恢复）。浏览器可能因站点数据清理而丢失副本，建议另导出 .uroot 加密备份。</div>
            <label className="password-field">加密口令（可选）<input type="password" autoComplete="new-password" placeholder="留空则不加密" value={backupPassword} onChange={(event) => setBackupPassword(event.currentTarget.value)} /></label>
            <label className="save-consent"><input type="checkbox" checked={saveConsent} onChange={(event) => setSaveConsent(event.currentTarget.checked)} /><span>我理解此副本保存在本设备的浏览器中{backupPassword ? '，并将使用我设置的口令加密' : '，未加密'}，并希望继续。</span></label>
            <div className="dialog-actions">
              <form method="dialog"><button className="button button-secondary" type="submit" value="cancel" autoFocus>暂不保存</button></form>
              <button className="button button-primary" type="button" disabled={!saveConsent || saving} onClick={saveCurrentWorkspace}>{saving ? '正在保存…' : '确认保存到此浏览器'}</button>
            </div>
          </dialog>

          <dialog ref={deleteDialog} className="privacy-dialog" aria-labelledby="delete-dialog-title" aria-describedby="delete-dialog-description" onClose={resetDeleteDialog}>
            <div className="dialog-eyebrow dialog-eyebrow-danger"><Icon name="shield" size={16} />LOCAL DATA CONTROL</div>
            <h1 id="delete-dialog-title">删除已保存副本？</h1>
            <p id="delete-dialog-description">这会从浏览器 IndexedDB 删除保存副本。当前页面内存中的资料不会被删除，仍会保留到你刷新或关闭页面。</p>
            <div className="dialog-actions">
              <form method="dialog"><button className="button button-secondary" type="submit" value="cancel" autoFocus disabled={deleting}>保留副本</button></form>
              <button className="button button-danger" type="button" disabled={deleting} onClick={removeSavedWorkspace}>{deleting ? '正在删除…' : '删除已保存副本'}</button>
            </div>
          </dialog>

          <footer className="app-footer"><span>uRoot · GLOBAL GENEALOGY &amp; GENETIC RESEARCH</span><span>uRoot 研究工作台 <i>1.0.0</i></span></footer>
        </main>
      </div>
      {publicSeed !== null && (
        <PublicResearchModal seedQuery={publicSeed} onClose={() => setPublicSeed(null)} onConfirmReference={confirmPublicReference} />
      )}
      <nav className="bottom-nav" aria-label="移动端快捷导航">
        {BOTTOM_NAV.map((id) => {
          const item = views.find((v) => v.id === id)!;
          return (
            <button className={`bottom-nav-item ${view === id ? 'is-active' : ''}`} key={id} type="button" aria-current={view === id ? 'page' : undefined} onClick={() => navigate(id)}>
              <Icon name={item.icon} size={19} />
              <span>{item.label.replace('研究', '').replace('数据与隐私设置', '设置').replace('亲缘', '')}</span>
            </button>
          );
        })}
      </nav>
    </div>
  );
}

function Metric({ icon, label, value, detail }: { icon: IconName; label: string; value: number; detail: string }) {
  return <div className="metric-card"><div className="metric-icon"><Icon name={icon} size={17} /></div><div><div className="metric-value">{value.toLocaleString('zh-Hans')}</div><div className="metric-label">{label}</div><div className="metric-detail">{detail}</div></div></div>;
}

function FamilyTree({ atlas, selected, onSelect }: { atlas: AtlasData; selected: Person; onSelect: (id: string) => void }) {
  const [viewport, setViewport] = useState<Viewport>(() => resetViewport());
  const touchRef = useRef<{ points: { x: number; y: number }[]; startDistance: number; startMs: number; movedPx: number; lastTapMs: number | null }>({ points: [], startDistance: 0, startMs: 0, movedPx: 0, lastTapMs: null });

  const onTouchStart = (event: React.TouchEvent<HTMLDivElement>) => {
    const pts = Array.from(event.touches).map((t) => ({ x: t.clientX, y: t.clientY }));
    touchRef.current.points = pts;
    touchRef.current.startMs = Date.now();
    touchRef.current.movedPx = 0;
    touchRef.current.startDistance = pts.length >= 2 ? pinchDistance(pts[0], pts[1]) : 0;
  };
  const onTouchMove = (event: React.TouchEvent<HTMLDivElement>) => {
    const pts = Array.from(event.touches).map((t) => ({ x: t.clientX, y: t.clientY }));
    const prev = touchRef.current.points;
    if (pts.length >= 2 && prev.length >= 2) {
      const factor = pinchFactor(touchRef.current.startDistance, pinchDistance(pts[0], pts[1]));
      const center = pinchCenter(pts[0], pts[1]);
      setViewport((v) => zoomViewport(v, factor, center));
    } else if (pts.length === 1 && prev.length === 1) {
      const dx = pts[0].x - prev[0].x;
      const dy = pts[0].y - prev[0].y;
      touchRef.current.movedPx += Math.hypot(dx, dy);
      if (touchRef.current.movedPx > GESTURE_LIMITS.tapSlopPx) {
        setViewport((v) => panViewport(v, dx, dy));
      }
    }
    touchRef.current.points = pts;
  };
  const onTouchEnd = (event: React.TouchEvent<HTMLDivElement>) => {
    const remaining = event.touches.length;
    if (remaining === 0) {
      const kind = classifyTap({
        movedPx: touchRef.current.movedPx,
        durationMs: Date.now() - touchRef.current.startMs,
        nowMs: Date.now(),
        lastTapMs: touchRef.current.lastTapMs,
      });
      if (kind === 'double-tap') setViewport(resetViewport());
      touchRef.current.lastTapMs = kind === 'tap' ? Date.now() : null;
    }
    touchRef.current.points = Array.from(event.touches).map((t) => ({ x: t.clientX, y: t.clientY }));
    touchRef.current.startDistance = remaining >= 2 ? pinchDistance(touchRef.current.points[0], touchRef.current.points[1]) : 0;
  };

  const selectedRef = selected.xref;
  const parentFamilies = selected.parentages.map((parentage) => ({ parentage, family: familyRef(parentage.familyId, atlas.families) }))
    .filter((entry): entry is { parentage: Person['parentages'][number]; family: Family } => Boolean(entry.family));
  const parents = parentFamilies.flatMap(({ parentage, family }) => family.partners
    .map((ref) => ({ person: personRef(ref, atlas.people), family, parentage }))
    .filter((entry): entry is { person: Person; family: Family; parentage: Person['parentages'][number] } => Boolean(entry.person)));
  const unions = atlas.families.filter((family) => family.partners.includes(selectedRef));
  const partners = unions.flatMap((family) => family.partners
    .filter((ref) => ref !== selectedRef)
    .map((ref) => ({ person: personRef(ref, atlas.people), family }))
    .filter((entry): entry is { person: Person; family: Family } => Boolean(entry.person)));
  const children = unions.flatMap((family) => family.children.map((child) => ({ child, family })));

  return (
    <>
    <div className="tree-zoom-controls" role="group" aria-label="世系视图缩放">
      <button type="button" onClick={() => setViewport((v) => zoomViewport(v, 1 / 1.2))} aria-label="缩小世系视图">−</button>
      <span className="tree-zoom-level" aria-live="polite">{Math.round(viewport.scale * 100)}%</span>
      <button type="button" onClick={() => setViewport((v) => zoomViewport(v, 1.2))} aria-label="放大世系视图">+</button>
      <button type="button" onClick={() => setViewport(resetViewport())} aria-label="复位世系视图">复位</button>
    </div>
    <div className="tree-canvas" onTouchStart={onTouchStart} onTouchMove={onTouchMove} onTouchEnd={onTouchEnd} style={{ transform: `translate(${viewport.tx}px, ${viewport.ty}px) scale(${viewport.scale})`, transformOrigin: 'center center' }}>
      <div className="tree-column ancestors">
        <div className="tree-column-label">上一代 <span>{parents.length || '—'}</span></div>
        {parents.length ? parents.map(({ person, family, parentage }) => <PersonNode key={`${family.id}-${person.id}`} person={person} role={`上一代 · ${compactRelationLabel(parentage.relation)}`} sources={parentage.sourceIds.length ? parentage.sourceIds : family.sourceIds} note={parentage.note} onClick={() => onSelect(person.id)} />) : <EmptyNode title={selected.parentages.length ? '父母家庭未解析' : '未见父母记录'} detail="未知信息不会自动补全" />}
      </div>
      <div className="connector-column"><span className="connector-line" /><span className="connector-dot" /></div>
      <div className="tree-column focus-column">
        <div className="tree-column-label">当前人物 <span>已选中</span></div>
        <PersonNode person={selected} role="人物档案" sources={selected.sourceIds} selected onClick={() => undefined} />
        {partners.map(({ person, family }) => <div className="partner-chip" key={`${family.id}-${person.id}`}><span className="partner-link" />伴侣记录：{person.name}<SourceBadges ids={family.sourceIds} sources={atlas.sources} /></div>)}
      </div>
      <div className="connector-column"><span className="connector-line" /><span className="connector-dot" /></div>
      <div className="tree-column descendants">
        <div className="tree-column-label">下一代 <span>{children.length || '—'}</span></div>
        {children.length ? children.map(({ child, family }) => {
          const person = personRef(child.personId, atlas.people);
          if (!person) return <EmptyNode key={child.personId} title={`缺失人物 ${child.personId}`} detail="原文件引用未解析" />;
          return <PersonNode key={`${family.id}-${person.id}`} person={person} role={familyRelationLabel(child.relation)} sources={child.sourceIds.length ? child.sourceIds : family.sourceIds} note={child.note} onClick={() => onSelect(person.id)} />;
        }) : <EmptyNode title="未见子女记录" detail="不代表没有子女" />}
      </div>
    </div>
    </>
  );
}

function PersonNode({ person, role, sources, note, selected = false, onClick }: { person: Person; role: string; sources: string[]; note?: string; selected?: boolean; onClick: () => void }) {
  return (
    <button className={`person-node ${selected ? 'node-selected' : ''}`} type="button" onClick={onClick} aria-current={selected ? 'true' : undefined}>
      <span className="node-topline"><span className={`node-avatar ${person.sex === 'F' ? 'avatar-rose' : ''}`}><Icon name="person" size={18} /></span><span className="node-role">{role}</span><Icon name="chevron" size={14} /></span>
      <strong>{person.name}</strong>
      <span className="node-meta">{person.events.find((event) => event.type === 'birth')?.date || '出生日期未载'}</span>
      <span className={`node-evidence ${sources.length ? '' : 'no-evidence'}`}><span className="evidence-dot" />{sources.length ? sourceCountLabel(sources.length) : '未附来源'}</span>
      {note && <span className="node-note">关系说明已保留</span>}
    </button>
  );
}

function EmptyNode({ title, detail }: { title: string; detail: string }) {
  return <div className="empty-node"><span className="empty-node-icon">—</span><strong>{title}</strong><small>{detail}</small></div>;
}

function PersonProfile({ atlas, person, onSelectSource, onOpenPublicResearch }: { atlas: AtlasData; person: Person; onSelectSource: () => void; onOpenPublicResearch?: (seed: string) => void }) {
  const birth = person.events.find((event) => event.type === 'birth');
  const death = person.events.find((event) => event.type === 'death');
  const lifeSources = [...new Set(person.sourceIds)];
  const relationRows = person.parentages;

  return (
    <>
      <div className="profile-cover"><div className="cover-mark"><Icon name="tree" size={30} /></div><span>PERSON RECORD</span><button type="button" aria-label="个人档案操作尚未开放">•••</button></div>
      <div className="profile-body">
        <span className="profile-avatar"><Icon name="person" size={26} /></span>
        <div className="profile-title-row"><div><h3 id="profile-heading">{person.name}</h3><span className="profile-subtitle">{person.rawName !== person.name ? `原始姓名：${person.rawName}` : '原始姓名记录'}</span>{(person.researchStatus || person.evidenceTier) && <div className="record-statuses">{person.researchStatus && <span>{researchStatusLabel(person.researchStatus)}</span>}{person.evidenceTier && <span>{evidenceTierLabel(person.evidenceTier)}</span>}</div>}</div><span className="id-chip">{person.id}</span></div>
        {person.alternateNames.length > 0 && <div className="variant-list"><span className="field-label">其他姓名</span><span>{person.alternateNames.join(' · ')}</span></div>}
        <div className={`privacy-state ${person.livingStatus === 'deceased' ? 'state-deceased' : ''}`}><Icon name="shield" size={15} />{privacyLabel(person.livingStatus)}<small>{person.livingStatus === 'deceased' ? '来源文件载有逝世记录' : '默认按在世隐私规则处理'}</small></div>
        <div className="profile-section"><div className="profile-section-heading"><h4>生平线索</h4><span>原文展示</span></div>
          <div className="fact-row"><span className="fact-label">出生</span><span>{birth ? <>{birth.date || '日期未载'}{birth.place && <small><Icon name="pin" size={12} />{birth.place}</small>}</> : '未记录'}</span></div>
          <div className="fact-row"><span className="fact-label">逝世</span><span>{death ? <>{death.date || '日期未载'}{death.place && <small><Icon name="pin" size={12} />{death.place}</small>}</> : '未记录'}</span></div>
          <div className="fact-row"><span className="fact-label">性别字段</span><span>{person.sex === 'M' ? '男性' : person.sex === 'F' ? '女性' : person.sex === 'O' ? '其他' : '原文件未标注'}</span></div>
        </div>
        <div className="profile-section"><div className="profile-section-heading"><h4>关系证据</h4><span>{relationRows.length} 条关系记录</span></div>
          {relationRows.length ? relationRows.map((relation, index) => (
            <div className="relation-evidence" key={`${relation.familyId}-${index}`}>
              <div className="relation-heading"><span className="relation-node" />作为子女 · {familyRelationLabel(relation.relation)}</div>
              <div className="relation-id">家庭记录 {relation.familyId}</div>
              {relation.note && <p className="relation-note">{relation.note}</p>}
              <SourceBadges ids={relation.sourceIds} sources={atlas.sources} />
            </div>
          )) : <p className="quiet-copy">未发现可显示的父母/监护家庭记录。</p>}
        </div>
        <div className="profile-section source-section"><div className="profile-section-heading"><h4>关联来源</h4><button className="text-button" type="button" onClick={onSelectSource}>查看全部 <Icon name="chevron" size={13} /></button></div>
          {lifeSources.length ? <div className="source-mini-list">{lifeSources.slice(0, 3).map((id) => {
            const source = sourceFor(id, atlas.sources);
            return <div className="source-mini" key={id}><span className="source-mark">S</span><span><strong>{source?.title ?? id}</strong><small>{id}</small></span></div>;
          })}{lifeSources.length > 3 && <p className="quiet-copy">另有 {lifeSources.length - 3} 条来源</p>}</div> : <p className="quiet-copy">此人物在导入文件中未附来源。关系或人物信息仍待核验。</p>}
          {onOpenPublicResearch && <button className="pr-cross-link" type="button" onClick={() => onOpenPublicResearch(person.name)}><Icon name="external" size={13} />在公开资料中查找候选来源</button>}
        </div>
      </div>
    </>
  );
}

function SourceBadges({ ids, sources }: { ids: string[]; sources: EvidenceSource[] }) {
  if (!ids.length) return <span className="no-citation">未附来源</span>;
  return <div className="citation-chips">{ids.map((id) => <span className="citation-chip" key={id}><span />{sourceFor(id, sources)?.title ?? id}</span>)}</div>;
}

function TimelineView({ atlas, onSelectPerson }: { atlas: AtlasData; onSelectPerson: (id: string) => void }) {
  const events = atlas.people.flatMap((person) => person.events.filter((event) => ['birth', 'death', 'residence', 'other'].includes(event.type)).map((event) => ({ person, event, year: eventYear(event.date) })))
    .concat(atlas.families.filter((family) => family.marriageDate).map((family) => ({
      person: personRef(family.partners[0] ?? '', atlas.people) ?? atlas.people[0],
      event: { type: 'other' as const, label: '婚姻', date: family.marriageDate, place: family.marriagePlace, sourceIds: family.sourceIds },
      year: eventYear(family.marriageDate),
    })).filter((item) => Boolean(item.person)))
    .concat((atlas.migrations ?? []).flatMap((migration) => migration.personIds.flatMap((id) => {
      const person = personRef(id, atlas.people);
      if (!person) return [];
      return [{
        person,
        event: { type: 'other' as const, label: `迁徙 · ${migration.migrationType}`, date: migration.date, place: [migration.fromPlace, migration.toPlace].filter(Boolean).join(' → '), sourceIds: migration.sourceIds },
        year: eventYear(migration.date),
      }];
    })))
    .toSorted((a, b) => (a.year ?? Number.MAX_SAFE_INTEGER) - (b.year ?? Number.MAX_SAFE_INTEGER));

  return (
    <section className="panel timeline-panel" aria-labelledby="timeline-title">
      <div className="panel-heading"><div><h3 id="timeline-title">家族时间线</h3><p>保留文件中的日期原文；无法可靠排序的记录标为“年代未解析”。</p></div><span className="timeline-count">{events.length} 条时间线索</span></div>
      {events.length ? <ol className="timeline-list">{events.map(({ person, event, year }, index) => (
        <li className="timeline-item" key={`${person.id}-${event.label}-${event.date}-${index}`}>
          <div className="timeline-year">{year ?? '—'}<small>{year ? '原文年代' : '未解析'}</small></div>
          <span className="timeline-rail"><i /></span>
          <button className="timeline-card" type="button" onClick={() => onSelectPerson(person.id)}>
            <span className="timeline-card-top"><span className="event-type">{event.label}</span><span className="timeline-raw-date">{event.date || '日期未载'}</span></span>
            <strong>{person.name}</strong>
            <span className="timeline-place">{event.place || '地点未载'}</span>
            <SourceBadges ids={sourceIdsForEvent(event)} sources={atlas.sources} />
          </button>
        </li>
      ))}</ol> : <div className="empty-state"><span className="empty-state-icon"><Icon name="clock" size={24} /></span><h3>还没有时间线索</h3><p>导入含日期记录的 GEDCOM 或 Vault 后，这里会按原文展示生平事件。</p></div>}
    </section>
  );
}

function SourcesView({ atlas, onSelectPerson }: { atlas: AtlasData; onSelectPerson: (id: string) => void }) {
  return (
    <section className="panel sources-panel" aria-labelledby="sources-title">
      <div className="panel-heading"><div><h3 id="sources-title">档案探索</h3><p>查看 GEDCOM 或 Vault 中的来源记录及其链接；来源文本保留导入值，不代表已独立核验。</p></div><span className="timeline-count">{atlas.sources.length} 条来源</span></div>
      {atlas.sources.length ? <div className="source-grid">{atlas.sources.map((source) => {
        const migrations = (atlas.migrations ?? []).filter((migration) => migration.sourceIds.includes(source.id));
        const places = (atlas.places ?? []).filter((place) => place.sourceIds.includes(source.id));
        const people = atlas.people.filter((person) => person.sourceIds.includes(source.id)
          || person.parentages.some((parentage) => parentage.sourceIds.includes(source.id))
          || migrations.some((migration) => migration.personIds.includes(person.id)));
        const families = atlas.families.filter((family) => family.sourceIds.includes(source.id));
        return <article className="source-card" key={source.id}>
          <div className="source-card-top"><span className="source-mark">S</span><span className="source-id">{source.id}</span><span className="source-status">导入记录</span></div>
          <h4>{source.title}</h4>
          {source.note && <p>{source.note}</p>}
          <div className="source-related"><span>关联人物与记录</span><div>{people.slice(0, 4).map((person) => <button type="button" key={person.id} onClick={() => onSelectPerson(person.id)}>{person.name}</button>)}{families.slice(0, 2).map((family) => <span className="family-token" key={family.id}>{family.id}</span>)}{migrations.slice(0, 2).map((migration) => <span className="family-token" key={migration.id}>{migration.id}</span>)}{places.slice(0, 2).map((place) => <span className="family-token" key={place.id}>{place.id}</span>)}{!people.length && !families.length && !migrations.length && !places.length && <small>尚无解析出的关联</small>}</div></div>
        </article>;
      })}</div> : <div className="empty-state"><span className="empty-state-icon"><Icon name="archive" size={24} /></span><h3>文件中没有来源记录</h3><p>没有来源的结论会明确显示为“未附来源”，不会自动补造引用。</p></div>}
    </section>
  );
}

function MapView({ atlas }: { atlas: AtlasData }) {
  const migrations = atlas.migrations ?? [];
  const placeNames = [...new Set([
    ...atlas.people.flatMap((person) => person.events.map((event) => event.place).filter(Boolean)),
    ...atlas.families.map((family) => family.marriagePlace).filter(Boolean),
    ...migrations.flatMap((migration) => [migration.fromPlace, migration.toPlace].filter(Boolean)),
  ])];
  const places = atlas.places ?? [];

  return (
    <section className="panel map-panel" aria-labelledby="map-title">
      <div className="panel-heading"><div><h3 id="map-title">迁徙记录</h3><p>{migrations.length ? `已载入 ${migrations.length} 条 Vault 迁徙记录；按地理证据模型呈现，不绘制无依据坐标。` : '目前没有明确的 Vault 迁徙实体；不会从两处地名之间推断路线。'}</p></div><span className="map-not-ready">未绘制地理节点</span></div>
      <div className="map-empty">
        <div className="map-grid-art" aria-hidden="true"><span className="map-cross cross-one" /><span className="map-cross cross-two" /></div>
        <div className="map-copy"><span className="eyebrow">NO GEOCODING · NO GUESSING</span><h3>地名先留在原文里</h3><p>uRoot 研究工作台不会自动搜索或猜测坐标，也不会把地点直线伪装成历史迁徙路线。地图节点须等到地点、精度、来源和核验状态有明确依据后再绘制。</p><div className="map-place-list"><strong>已读到的地点原文</strong>{placeNames.length ? placeNames.slice(0, 8).map((place) => <span key={place}><Icon name="pin" size={14} />{place}</span>) : <span className="map-empty-place">当前文件未记录地点</span>}</div></div>
      </div>
      {migrations.length > 0 && <div className="route-section"><div className="route-section-heading"><h4>迁徙记录</h4><span>只呈现 Vault 明确记录的路线端点</span></div><div className="route-grid">{migrations.map((migration) => (
        <article className="route-card" key={migration.id}>
          <div className="route-card-top"><span className="source-id">{migration.id}</span><span className="source-status">{migration.migrationType}</span></div>
          <h4>{migration.title}</h4>
          {(migration.researchStatus || migration.evidenceTier) && <div className="record-statuses">{migration.researchStatus && <span>{researchStatusLabel(migration.researchStatus)}</span>}{migration.evidenceTier && <span>{evidenceTierLabel(migration.evidenceTier)}</span>}</div>}
          <div className="route-endpoints"><span>{migration.fromPlace || '出发地未载'}</span><Icon name="chevron" size={14} /><span>{migration.toPlace || '目的地未载'}</span></div>
          <div className="route-meta">{migration.date || '日期未载'}{migration.personIds.length > 0 && ` · ${migration.personIds.map((id) => personRef(id, atlas.people)?.name ?? id).join('、')}`}</div>
          {migration.note && <p>{migration.note}</p>}
          <SourceBadges ids={migration.sourceIds} sources={atlas.sources} />
        </article>
      ))}</div></div>}
      {places.length > 0 && <div className="place-section"><div className="route-section-heading"><h4>历史地点档案</h4><span>现代映射仍按原始核验状态展示</span></div><div className="place-grid">{places.map((place) => <article className="place-card" key={place.id}><span className="source-id">{place.id}</span><h4>{place.title}</h4>{place.hierarchy.length > 0 && <p>{place.hierarchy.join(' · ')}</p>}{place.names.length > 0 && <div className="place-name-list">{place.names.map((name) => <span key={name}>{name}</span>)}</div>}{place.modernMappings.map((mapping, index) => <p className="place-mapping" key={`${place.id}-${index}`}>今地映射：{mapping}</p>)}<SourceBadges ids={place.sourceIds} sources={atlas.sources} /></article>)}</div></div>}
    </section>
  );
}

function StoryView({ atlas, onSelectPerson }: { atlas: AtlasData; onSelectPerson: (id: string) => void }) {
  const story = buildFamilyStory(atlas);
  return (
    <section className="panel story-panel" aria-labelledby="story-title">
      <div className="panel-heading"><div><h3 id="story-title">家族故事 · 数字记忆草稿</h3><p>仅由已导入的人物、关系与来源生成，严格区分史实与待考；不是 AI 创作，也不写入正式库。</p></div><span className="timeline-count">{story.facts.length} 史实 · {story.unverified.length} 待考</span></div>
      <div className="story-notice"><Icon name="shield" size={16} /><span>{story.notice}</span></div>
      <div className="story-section"><h4>史实（附来源）</h4>{story.facts.length ? <div className="story-grid">{story.facts.map((p, i) => <article className="story-card fact-card" key={`f-${i}`}><div className="story-card-top"><span className="story-kind">史实</span><button className="text-button" type="button" onClick={() => { const person = atlas.people.find((x) => p.title.includes(x.id)); if (person) onSelectPerson(person.id); }}>查看人物</button></div><h5>{p.title}</h5><p>{p.body}</p><SourceBadges ids={p.sourceIds} sources={atlas.sources} /></article>)}</div> : <p className="quiet-copy">当前资料中暂无附来源的史实段落。</p>}</div>
      <div className="story-section"><h4>家族传说 / 待考（未附来源）</h4>{story.unverified.length ? <div className="story-grid">{story.unverified.map((p, i) => <article className="story-card unverified-card" key={`u-${i}`}><div className="story-card-top"><span className="story-kind">待考</span></div><h5>{p.title}</h5><p>{p.body}</p></article>)}</div> : <p className="quiet-copy">当前资料中未附来源的人物与迁徙线索均已明确标注；无待考项。</p>}</div>
    </section>
  );
}

function WorkspacesView({ workspaces, password, onPassword, onExportEncrypted, onImportEncrypted, onOpen, onDelete }: {
  workspaces: WorkspaceMeta[];
  password: string;
  onPassword: (value: string) => void;
  onExportEncrypted: () => void;
  onImportEncrypted: () => void;
  onOpen: (meta: WorkspaceMeta) => void;
  onDelete: (meta: WorkspaceMeta) => void;
}) {
  return (
    <section className="panel workspaces-panel" aria-labelledby="ws-title">
      <div className="panel-heading"><div><h3 id="ws-title">研究项目与加密备份</h3><p>每个研究项目相互隔离，含独立 ID、数据版本、加密与备份状态；兼容旧版未加密副本无损迁移。</p></div><span className="timeline-count">{workspaces.length} 个本地项目</span></div>
      <div className="backup-box">
        <div><strong>跨设备加密备份（.uroot）</strong><p>使用 Web Crypto AES-GCM + PBKDF2 加密当前资料，随机 salt 与 IV，含完整性校验；可在 iPhone / Android / PC 之间恢复。口令仅存于内存，遗忘无法恢复。</p></div>
        <label className="password-field">备份口令<input type="password" autoComplete="off" placeholder="输入加密 / 解锁口令" value={password} onChange={(event) => onPassword(event.currentTarget.value)} /></label>
        <div className="backup-actions"><button className="button button-primary" type="button" onClick={onExportEncrypted}><Icon name="lock" size={16} />导出加密备份</button><button className="button button-secondary" type="button" onClick={onImportEncrypted}><Icon name="upload" size={16} />恢复加密备份</button></div>
      </div>
      <div className="workspace-list">
        {workspaces.length ? workspaces.map((meta) => (
          <article className="workspace-card" key={meta.workspace_id}>
            <div className="workspace-card-top"><span className={`workspace-badge ${meta.encrypted ? 'is-encrypted' : ''}`}><Icon name={meta.encrypted ? 'lock' : 'layers'} size={14} />{meta.encrypted ? '已加密' : '未加密'}</span><span className="source-id">{meta.workspace_id}</span></div>
            <h4>{meta.name}</h4>
            <div className="workspace-meta">来源：{meta.import_source} · Schema {meta.schema_version} · 更新于 {meta.last_accessed_at.slice(0, 10)}</div>
            <div className="workspace-actions"><button className="button button-secondary" type="button" onClick={() => onOpen(meta)}>打开项目</button><button className="text-button" type="button" onClick={() => onDelete(meta)}>删除本地副本</button></div>
          </article>
        )) : <div className="empty-state"><span className="empty-state-icon"><Icon name="layers" size={24} /></span><h3>还没有保存的研究项目</h3><p>在「保存到此浏览器」中建立第一个本地项目，或导入 .uroot 加密备份恢复。</p></div>}
      </div>
    </section>
  );
}

function AppRoot() {
  return <App />;
}

createRoot(document.getElementById('root')!).render(<React.StrictMode><AppRoot /></React.StrictMode>);
