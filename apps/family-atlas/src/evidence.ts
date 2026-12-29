// Unified evidence network linking genealogical records, archive sources and
// DNA observations.  Tracks stay separate: DNA supports biological research
// claims only and never overwrites genealogical/social relationships.
import { eventYear, type AtlasData, type Person } from './gedcom';
import {
  analyzeProfile,
  relationshipRanges,
  type DNADataset,
  type DNAHypothesis,
  type DNAMatch,
  type DNAClaim,
  type QualityFlag,
} from './dna';

export type EvidenceTrack = 'genealogical' | 'archive' | 'genetic' | 'ai_hypothesis' | 'claim' | 'conflict';

export type EvidenceNode = {
  id: string;
  type: 'Person' | 'ArchiveSource' | 'Place' | 'HistoricalEvent' | 'DNAProfile' | 'DNAMatch' | 'DNASegment'
    | 'DNACluster' | 'DNATriangulation' | 'HaplogroupObservation' | 'ResearchClaim' | 'Conflict';
  label: string;
  track: EvidenceTrack;
  meta: Record<string, string | number | boolean | null>;
};

export type EvidenceEdge = {
  id: string;
  source: string;
  target: string;
  type: string;
  label: string;
  track: EvidenceTrack;
  lineStyle: string;
  evidenceRefs: string[];
};

export type EvidenceConflict = {
  id: string;
  code: string;
  severity: 'info' | 'warning' | 'error';
  title: string;
  detail: string;
  refs: string[];
};

export type EvidenceNetwork = {
  nodes: EvidenceNode[];
  edges: EvidenceEdge[];
  conflicts: EvidenceConflict[];
  generatedAt: string;
};

const RELATION_STYLES: Record<string, string> = {
  biological: 'solid',
  adopted: 'dashed',
  foster: 'dotted',
  step: 'dashdot',
  jisi: 'double',
  lineage_designated: 'double',
  unknown: 'dotted',
  spouse: 'thin_solid',
};

function personById(atlas: AtlasData, id: string | null | undefined): Person | undefined {
  if (!id) return undefined;
  return atlas.people.find((p) => p.id === id || p.xref === id);
}

function parentsOf(atlas: AtlasData, personId: string): string[] {
  const out = new Set<string>();
  for (const family of atlas.families) {
    if (family.children.some((c) => c.personId === personId)) {
      for (const partner of family.partners) out.add(partner);
    }
  }
  return [...out];
}

function relationBetween(atlas: AtlasData, a: string, b: string): string {
  const pa = new Set(parentsOf(atlas, a));
  const pb = new Set(parentsOf(atlas, b));
  if (pa.has(b) || pb.has(a)) return 'parent_child';
  for (const p of pa) if (pb.has(p)) return 'full_or_half_sibling';
  const ga = new Set<string>();
  const gb = new Set<string>();
  for (const p of pa) for (const g of parentsOf(atlas, p)) ga.add(g);
  for (const p of pb) for (const g of parentsOf(atlas, p)) gb.add(g);
  for (const g of ga) if (gb.has(g)) return 'first_cousin_or_avuncular';
  return 'related_or_unknown';
}

function relationExpectedRange(relation: string): { label: string; min: number; max: number } | null {
  if (relation === 'parent_child') return { label: '父母-子女', min: 3330, max: 3720 };
  if (relation === 'full_or_half_sibling') return { label: '同胞', min: 1150, max: 3400 };
  if (relation === 'first_cousin_or_avuncular') return { label: '一代表亲/叔侄', min: 400, max: 2300 };
  return null;
}

export function buildEvidenceNetwork(atlas: AtlasData, dna: DNADataset): EvidenceNetwork {
  const nodes: EvidenceNode[] = [];
  const edges: EvidenceEdge[] = [];
  const conflicts: EvidenceConflict[] = [];
  let edgeSeq = 0;
  const addEdge = (e: Omit<EvidenceEdge, 'id'>) => {
    edgeSeq += 1;
    edges.push({ ...e, id: `E${String(edgeSeq).padStart(4, '0')}` });
  };

  for (const p of atlas.people) {
    nodes.push({
      id: `person:${p.id}`, type: 'Person', label: p.name, track: 'genealogical',
      meta: { id: p.id, livingStatus: p.livingStatus, sourceCount: p.sourceIds.length },
    });
  }
  for (const s of atlas.sources) {
    nodes.push({ id: `source:${s.id}`, type: 'ArchiveSource', label: s.title, track: 'archive', meta: { id: s.id, note: s.note } });
  }
  for (const place of atlas.places ?? []) {
    nodes.push({ id: `place:${place.id}`, type: 'Place', label: place.title, track: 'archive', meta: { id: place.id, hierarchy: place.hierarchy.join(' · ') } });
  }
  for (const mig of atlas.migrations ?? []) {
    nodes.push({
      id: `event:${mig.id}`, type: 'HistoricalEvent', label: mig.title, track: 'archive',
      meta: { id: mig.id, date: mig.date, from: mig.fromPlace, to: mig.toPlace },
    });
  }

  // Genealogical edges from families.
  for (const family of atlas.families) {
    for (let i = 0; i < family.partners.length; i++) {
      for (let j = i + 1; j < family.partners.length; j++) {
        if (!personById(atlas, family.partners[i]) || !personById(atlas, family.partners[j])) continue;
        addEdge({
          source: `person:${family.partners[i]}`, target: `person:${family.partners[j]}`, type: 'genealogical_relationship',
          label: family.relationshipType || '配偶', track: 'genealogical', lineStyle: RELATION_STYLES.spouse, evidenceRefs: family.sourceIds,
        });
      }
    }
    for (const child of family.children) {
      if (!personById(atlas, child.personId)) continue;
      for (const partner of family.partners) {
        if (!personById(atlas, partner)) continue;
        addEdge({
          source: `person:${partner}`, target: `person:${child.personId}`, type: 'genealogical_relationship',
          label: child.relation || '亲子', track: 'genealogical',
          lineStyle: RELATION_STYLES[child.relation] ?? RELATION_STYLES.unknown, evidenceRefs: child.sourceIds.length ? child.sourceIds : family.sourceIds,
        });
      }
    }
  }

  // Archive support edges.
  for (const p of atlas.people) {
    for (const sid of new Set(p.sourceIds)) {
      if (!atlas.sources.some((s) => s.id === sid)) continue;
      addEdge({ source: `person:${p.id}`, target: `source:${sid}`, type: 'archive_support', label: '来源引用', track: 'archive', lineStyle: 'solid', evidenceRefs: [sid] });
    }
    for (const parentage of p.parentages) {
      for (const sid of new Set(parentage.sourceIds)) {
        if (!atlas.sources.some((s) => s.id === sid)) continue;
        addEdge({ source: `person:${p.id}`, target: `source:${sid}`, type: 'archive_support', label: `关系来源：${parentage.relation}`, track: 'archive', lineStyle: 'solid', evidenceRefs: [sid] });
      }
    }
  }
  for (const mig of atlas.migrations ?? []) {
    for (const pid of mig.personIds) {
      if (!personById(atlas, pid)) continue;
      addEdge({ source: `person:${pid}`, target: `event:${mig.id}`, type: 'person_migration', label: '迁徙记录', track: 'archive', lineStyle: 'solid', evidenceRefs: mig.sourceIds });
    }
    for (const sid of mig.sourceIds) {
      if (!atlas.sources.some((s) => s.id === sid)) continue;
      addEdge({ source: `event:${mig.id}`, target: `source:${sid}`, type: 'archive_support', label: '迁徙来源', track: 'archive', lineStyle: 'solid', evidenceRefs: [sid] });
    }
  }

  // Genetic track nodes.
  const matchIds = new Set<string>();
  for (const profile of dna.profiles) {
    nodes.push({
      id: `dna_profile:${profile.profileId}`, type: 'DNAProfile', label: `DNA 档案 ${profile.pseudonymousKitId}`, track: 'genetic',
      meta: { profileId: profile.profileId, provider: profile.provider, testType: profile.testType, genomeBuild: profile.genomeBuild },
    });
    if (profile.ownerPersonRef && personById(atlas, profile.ownerPersonRef)) {
      addEdge({ source: `dna_profile:${profile.profileId}`, target: `person:${profile.ownerPersonRef}`, type: 'dna_profile_owner', label: '档案归属（待确认）', track: 'genetic', lineStyle: 'dashed', evidenceRefs: [] });
    }
  }
  for (const m of dna.matches) {
    matchIds.add(m.matchId);
    nodes.push({
      id: `dna_match:${m.matchId}`, type: 'DNAMatch', label: `${m.displayAlias || m.externalMatchId}（${m.totalSharedCm} cM）`, track: 'genetic',
      meta: { matchId: m.matchId, totalSharedCm: m.totalSharedCm, segmentCount: m.segmentCount, providerRelationshipRaw: m.providerRelationshipRaw },
    });
    addEdge({ source: `dna_profile:${m.profileId}`, target: `dna_match:${m.matchId}`, type: 'profile_match', label: '匹配摘要', track: 'genetic', lineStyle: 'solid', evidenceRefs: [m.matchId] });
    if (m.linkedPersonRef && personById(atlas, m.linkedPersonRef)) {
      addEdge({ source: `dna_match:${m.matchId}`, target: `person:${m.linkedPersonRef}`, type: 'candidate_biological_relationship', label: '候选生物学亲缘（待核验）', track: 'genetic', lineStyle: 'dashed', evidenceRefs: [m.matchId] });
    }
  }
  for (const seg of dna.segments) {
    nodes.push({
      id: `dna_segment:${seg.segmentId}`, type: 'DNASegment', label: `${seg.chromosome}:${seg.startPosition.toLocaleString()}-${seg.endPosition.toLocaleString()}`, track: 'genetic',
      meta: { segmentId: seg.segmentId, matchId: seg.matchId, chromosome: seg.chromosome, start: seg.startPosition, end: seg.endPosition, genomeBuild: seg.genomeBuild },
    });
    if (matchIds.has(seg.matchId)) {
      addEdge({ source: `dna_match:${seg.matchId}`, target: `dna_segment:${seg.segmentId}`, type: 'shared_segment', label: '共享片段', track: 'genetic', lineStyle: 'solid', evidenceRefs: [seg.segmentId] });
    }
  }
  for (const cluster of dna.clusters) {
    nodes.push({
      id: `dna_cluster:${cluster.clusterId}`, type: 'DNACluster', label: `匹配聚类 ${cluster.clusterId}（${cluster.matchIds.length} 人）`, track: 'genetic',
      meta: { clusterId: cluster.clusterId, memberCount: cluster.matchIds.length, algorithm: cluster.algorithm },
    });
    for (const mid of cluster.matchIds) {
      if (matchIds.has(mid)) addEdge({ source: `dna_cluster:${cluster.clusterId}`, target: `dna_match:${mid}`, type: 'shared_match_cluster', label: '共享匹配聚类（≠三角验证）', track: 'genetic', lineStyle: 'dotted', evidenceRefs: [cluster.clusterId] });
    }
  }
  for (const tri of dna.triangulations) {
    nodes.push({
      id: `dna_triangulation:${tri.triangulationId}`, type: 'DNATriangulation', label: `三角验证候选 ${tri.triangulationId}`, track: 'genetic',
      meta: { triangulationId: tri.triangulationId, chromosome: tri.chromosome, genomeBuild: tri.genomeBuild, overlapBp: tri.overlapBp, status: tri.status },
    });
    for (const mid of tri.participants) {
      if (matchIds.has(mid)) addEdge({ source: `dna_triangulation:${tri.triangulationId}`, target: `dna_match:${mid}`, type: 'triangulation_observation', label: '三角验证候选参与者', track: 'genetic', lineStyle: 'dashed', evidenceRefs: [tri.triangulationId] });
    }
  }
  for (const obs of dna.haplogroups) {
    nodes.push({
      id: `haplogroup:${obs.observationId}`, type: 'HaplogroupObservation', label: `${obs.lineageType === 'y_dna' ? 'Y-DNA' : 'mtDNA'} ${obs.haplogroup}`, track: 'genetic',
      meta: { observationId: obs.observationId, lineageType: obs.lineageType, haplogroup: obs.haplogroup, resolution: obs.resolution },
    });
    addEdge({
      source: `dna_profile:${obs.profileId}`, target: `haplogroup:${obs.observationId}`,
      type: obs.lineageType === 'y_dna' ? 'y_dna_lineage_match' : 'mt_dna_lineage_match',
      label: obs.lineageType === 'y_dna' ? 'Y-DNA 父系单倍群' : 'mtDNA 母系单倍群', track: 'genetic', lineStyle: 'solid', evidenceRefs: [obs.observationId],
    });
  }
  for (const claim of dna.claims) {
    nodes.push({
      id: `claim:${claim.claimId}`, type: 'ResearchClaim', label: claim.hypothesis || claim.claimId, track: 'claim',
      meta: { claimId: claim.claimId, claimType: claim.claimType, gpsStatus: claim.gpsStatus, status: claim.status },
    });
    for (const ref of claim.subjectRefs) {
      const target = ref.startsWith('person:') ? ref : `person:${ref}`;
      if (nodes.some((n) => n.id === target)) {
        addEdge({ source: `claim:${claim.claimId}`, target, type: 'claim_subject', label: '命题主体', track: 'claim', lineStyle: 'dotted', evidenceRefs: claim.supportingEvidence });
      }
    }
  }

  const base = { nodes, edges, conflicts, generatedAt: new Date().toISOString() };
  const detected = detectConflicts(atlas, dna);
  conflicts.push(...detected);
  for (const c of detected) {
    nodes.push({
      id: `conflict:${c.id}`, type: 'Conflict', label: c.title, track: 'conflict',
      meta: { code: c.code, severity: c.severity, detail: c.detail },
    });
    for (const ref of c.refs) {
      const candidates = [`person:${ref}`, `dna_match:${ref}`, `dna_cluster:${ref}`, `source:${ref}`, `dna_profile:${ref}`];
      const target = candidates.find((id) => nodes.some((n) => n.id === id));
      if (target) addEdge({ source: `conflict:${c.id}`, target, type: 'conflict_flag', label: c.code, track: 'conflict', lineStyle: 'dashed', evidenceRefs: c.refs });
    }
  }
  return base;
}

function flagsFromDna(dna: DNADataset): QualityFlag[] {
  if (!dna.profiles.length && !dna.matches.length) return [];
  const pid = dna.profiles[0]?.profileId ?? dna.matches[0]?.profileId ?? '';
  if (!pid) return [];
  const analysis = analyzeProfile(pid, dna);
  return analysis.qualityFlags;
}

export function detectConflicts(atlas: AtlasData, dna: DNADataset): EvidenceConflict[] {
  const conflicts: EvidenceConflict[] = [];
  const seen = new Set<string>();
  const push = (c: EvidenceConflict) => {
    if (seen.has(c.id)) return;
    seen.add(c.id);
    conflicts.push(c);
  };

  // 1. DNA linked person missing from genealogy.
  for (const m of dna.matches) {
    if (!m.linkedPersonRef) continue;
    if (!personById(atlas, m.linkedPersonRef)) {
      push({
        id: `CONF-DNA-UNLINKED-${m.matchId}`, code: 'CONF-DNA-UNLINKED', severity: 'warning',
        title: `DNA 匹配 ${m.displayAlias || m.matchId} 关联人物不在家谱中`,
        detail: `关联人物 ${m.linkedPersonRef} 未在当前家谱数据中找到；需补充人物或修正关联，不得自动创建人物。`,
        refs: [m.matchId],
      });
    }
  }

  // 2. DNA cM range vs documented genealogical relation.
  const profile = dna.profiles[0];
  const owner = profile?.ownerPersonRef ?? null;
  if (owner && personById(atlas, owner)) {
    for (const m of dna.matches) {
      if (!m.linkedPersonRef || !personById(atlas, m.linkedPersonRef)) continue;
      const relation = relationBetween(atlas, owner, m.linkedPersonRef);
      const expected = relationExpectedRange(relation);
      if (!expected) continue;
      const ranges = relationshipRanges(m.totalSharedCm);
      const compatible = ranges.candidates.some((c) => {
        if (relation === 'parent_child') return c.relationship === 'parent_child';
        if (relation === 'full_or_half_sibling') return c.relationship === 'full_sibling' || c.relationship === 'half_sibling';
        return ['first_cousin', 'first_cousin_once_removed', 'avuncular', 'half_first_cousin', 'grandparent'].includes(c.relationship);
      });
      if (!compatible) {
        push({
          id: `CONF-DNA-GENE-${m.matchId}`, code: 'CONF-DNA-GENE', severity: 'warning',
          title: `DNA 共享 ${m.totalSharedCm} cM 与家谱记录关系（${expected.label}）不一致`,
          detail: `家谱记录 ${owner} 与 ${m.linkedPersonRef} 为${expected.label}，粗略筛查区间为 ${expected.min}–${expected.max} cM，而当前匹配为 ${m.totalSharedCm} cM。需核对关联人物、检测覆盖率、内婚制或家谱坍缩；不得据此自动改写家谱关系。`,
          refs: [m.matchId, owner, m.linkedPersonRef],
        });
      }
    }
  }

  // 3. Cluster >=3 without triangulation candidate.
  for (const cluster of dna.clusters) {
    if (cluster.matchIds.length < 3) continue;
    const tri = dna.triangulations.some((t) => t.participants.filter((p) => cluster.matchIds.includes(p)).length >= 2);
    if (!tri) {
      push({
        id: `CONF-CLUSTER-NOTRI-${cluster.clusterId}`, code: 'CONF-CLUSTER-NOTRI', severity: 'info',
        title: `匹配聚类 ${cluster.clusterId} 尚无片段三角验证`,
        detail: '共享匹配聚类只是连通分量，不等于片段三角验证；需同染色体同参考基因组版本的 ≥3 人真实片段重叠。',
        refs: [cluster.clusterId],
      });
    }
  }

  // 4. DNA data quality flags.
  for (const flag of flagsFromDna(dna)) {
    if (flag.code === 'missing_shared_matches' || flag.code === 'no_segment_data' || flag.code === 'low_resolution_haplogroup') continue;
    push({
      id: `CONF-QA-${flag.code}`, code: `CONF-QA-${flag.code}`, severity: flag.severity === 'error' ? 'error' : flag.severity === 'warning' ? 'warning' : 'info',
      title: `DNA 数据质量提示：${flag.code}`, detail: flag.message, refs: flag.refs,
    });
  }

  // 5. Chronology conflicts for parent-child records.
  const births = new Map<string, { year: number; date: string }>();
  for (const p of atlas.people) {
    const birth = p.events.find((e) => e.type === 'birth');
    if (!birth) continue;
    const y = eventYear(birth.date);
    if (y !== null) births.set(p.id, { year: y, date: birth.date });
  }
  for (const family of atlas.families) {
    for (const child of family.children) {
      const cb = births.get(child.personId);
      if (!cb) continue;
      for (const partner of family.partners) {
        const pb = births.get(partner);
        if (!pb) continue;
        const gap = cb.year - pb.year;
        if (gap < 12 || gap > 90) {
          push({
            id: `CONF-AGE-${partner}-${child.personId}`, code: 'CONF-AGE', severity: gap < 0 ? 'error' : 'warning',
            title: `年代冲突：${personById(atlas, partner)?.name ?? partner} 与 ${personById(atlas, child.personId)?.name ?? child.personId} 生育年龄 ${gap} 年`,
            detail: `父母出生 ${pb.date}，子女出生 ${cb.date}；请核对日期原文或关系记录。`,
            refs: [partner, child.personId],
          });
        }
      }
    }
  }

  // 6. Duplicate archive source titles.
  const byTitle = new Map<string, string[]>();
  for (const s of atlas.sources) {
    const key = s.title.trim().toLowerCase();
    if (!key) continue;
    (byTitle.get(key) ?? byTitle.set(key, []).get(key)!).push(s.id);
  }
  for (const [title, ids] of byTitle) {
    if (ids.length > 1) {
      push({
        id: `CONF-SRC-DUP-${ids.join('-')}`, code: 'CONF-SRC-DUP', severity: 'info',
        title: `疑似重复来源：${title}`, detail: `来源记录 ${ids.join('、')} 标题相同，请确认是否为同一条来源或存在独立来源。`, refs: ids,
      });
    }
  }

  // 7. Migrations without sources.
  for (const mig of atlas.migrations ?? []) {
    if (!mig.sourceIds.length) {
      push({
        id: `CONF-MIG-NOSRC-${mig.id}`, code: 'CONF-MIG-NOSRC', severity: 'info',
        title: `迁徙记录 ${mig.id} 未附来源`, detail: '迁徙路线没有来源引用时只能作为待考线索。', refs: [mig.id],
      });
    }
  }

  return conflicts;
}

export function generateEvidenceReport(network: EvidenceNetwork, title = 'uRoot 联合证据研究报告'): string {
  const count = (track: EvidenceTrack) => network.nodes.filter((n) => n.track === track).length;
  const lines: string[] = [];
  lines.push(`# ${title}`, '');
  lines.push('> 执行模式：local_deterministic_simulation（本地确定性汇总；不调用外部模型，不自动写入正式家谱）。', '');
  lines.push('## 1. 证据轨道统计', '');
  lines.push(`- 家谱轨节点：${count('genealogical')}`);
  lines.push(`- 档案轨节点：${count('archive')}`);
  lines.push(`- DNA 遗传轨节点：${count('genetic')}`);
  lines.push(`- 命题轨节点：${count('claim')}`);
  lines.push(`- 冲突/待研究命题：${network.conflicts.length}`);
  lines.push(`- 网络边数：${network.edges.length}`, '');
  lines.push('## 2. 冲突与待研究命题', '');
  if (network.conflicts.length) {
    for (const c of network.conflicts) lines.push(`- **${c.code}**（${c.severity}）${c.title} — ${c.detail}`);
  } else {
    lines.push('- 当前数据未检测到冲突；未检测到不等于已证明。');
  }
  lines.push('', '## 3. 证据边界', '');
  lines.push('- 家谱轨记录社会/法律/收养/继亲/嗣承关系；DNA 轨只支持生物学亲缘研究命题，不能覆盖家谱关系。');
  lines.push('- 共享 cM 不能换算为唯一亲属称谓；内婚制、家谱坍缩与检测覆盖率限制必须提示。');
  lines.push('- 共享匹配聚类不等于片段三角验证；跨参考基因组版本禁止直接比较坐标。');
  lines.push('- 缺失 DNA 匹配不能证明家谱关系不存在；自动假说最高 possible/unresolved。', '');
  return lines.join('\n');
}

export function generateDnaReport(profileId: string, hypotheses: DNAHypothesis[], atlas: AtlasData, dna: DNADataset): string {
  const network = buildEvidenceNetwork(atlas, dna);
  const lines: string[] = [];
  lines.push(`# DNA 亲缘研究报告 · ${profileId}`, '');
  lines.push('> 执行模式：local_deterministic_simulation；自动假说最高 possible/unresolved；人工复核状态 pending_review。', '');
  lines.push('## 1. DNA 观察（确定性计算）', '');
  const analysis = analyzeProfile(profileId, dna);
  lines.push(`- 匹配数：${analysis.stats.matchCount}；共享片段数：${dna.segments.length}；聚类数：${analysis.clusters.length}；三角验证候选：${analysis.triangulations.length}`);
  lines.push(`- 共享 cM 范围：${analysis.stats.minSharedCm}–${analysis.stats.maxSharedCm}（均值 ${analysis.stats.meanSharedCm}）`);
  lines.push(`- 数据质量提示：${analysis.qualityFlags.length ? analysis.qualityFlags.map((f) => f.code).join('、') : '无'}`);
  lines.push(`- 关系参考版本：${relationshipRanges(0).reference.version}`, '');
  lines.push('## 2. 研究假设（待人工审核）', '');
  if (hypotheses.length) {
    for (const h of hypotheses) {
      lines.push(`### ${h.hypothesisId}（GPS: ${h.gpsStatus} · ${h.humanReviewStatus}）`, '');
      lines.push(`- 涉及人物：${h.peopleInvolved.length ? h.peopleInvolved.join('、') : '未关联'}（家谱轨待核验）`);
      lines.push(`- 匹配：${h.matches.map((m) => `${m.displayAlias || m.matchId} ${m.totalSharedCm} cM`).join('；')}`);
      lines.push(`- 支持证据：${h.supportingEvidence.join('；')}`);
      lines.push(`- 反对/限制证据：${h.opposingEvidence.join('；') || '无'}`);
      lines.push(`- 缺失数据：${h.missingData.join('；') || '无'}`);
      lines.push(`- 待解问题：${h.unresolvedQuestions.join('；')}`, '');
    }
  } else {
    lines.push('- 当前 DNA 数据不足以生成候选假说。', '');
  }
  lines.push('## 3. 冲突与待研究命题', '');
  for (const c of network.conflicts) lines.push(`- **${c.code}** ${c.title}`);
  if (!network.conflicts.length) lines.push('- 未检测到冲突；未检测到不等于已证明。');
  lines.push('', '## 4. 边界声明', '');
  lines.push('- DNA 只能支持生物学亲缘研究命题，不能覆盖或自动改写家谱、法律、收养、继亲、嗣承关系。');
  lines.push('- 本报告不构成医疗、疾病、保险或执法用途建议。');
  lines.push('- 所有假说需人工复核与独立档案来源支持，不自动写入正式家谱。', '');
  return lines.join('\n');
}

export type SearchResult = {
  id: string;
  group: '人物' | 'DNA 匹配' | '档案来源' | '证据/冲突' | '地名' | '研究项目';
  title: string;
  detail: string;
  view: string;
  subview?: string;
};

export function searchAll(atlas: AtlasData, dna: DNADataset, conflicts: EvidenceConflict[], query: string): SearchResult[] {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const results: SearchResult[] = [];
  const hit = (text: string) => text.toLowerCase().includes(q);
  for (const p of atlas.people) {
    if (hit(`${p.name} ${p.rawName} ${p.id} ${p.xref} ${p.alternateNames.join(' ')}`)) {
      results.push({ id: `person:${p.id}`, group: '人物', title: p.name, detail: `${p.id} · ${p.events.find((e) => e.type === 'birth')?.date || '出生日期未载'}`, view: 'tree' });
    }
  }
  for (const m of dna.matches) {
    if (hit(`${m.displayAlias} ${m.matchId} ${m.externalMatchId} ${m.providerRelationshipRaw}`)) {
      results.push({ id: `match:${m.matchId}`, group: 'DNA 匹配', title: m.displayAlias || m.matchId, detail: `${m.totalSharedCm} cM · ${m.segmentCount} 片段 · ${m.matchId}`, view: 'dna', subview: 'matches' });
    }
  }
  for (const s of atlas.sources) {
    if (hit(`${s.title} ${s.note} ${s.id}`)) {
      results.push({ id: `source:${s.id}`, group: '档案来源', title: s.title, detail: `${s.id}${s.note ? ' · ' + s.note : ''}`, view: 'sources' });
    }
  }
  for (const c of conflicts) {
    if (hit(`${c.code} ${c.title} ${c.detail}`)) {
      results.push({ id: `conflict:${c.id}`, group: '证据/冲突', title: c.title, detail: c.code, view: 'evidence' });
    }
  }
  for (const place of atlas.places ?? []) {
    if (hit(`${place.title} ${place.names.join(' ')} ${place.hierarchy.join(' ')}`)) {
      results.push({ id: `place:${place.id}`, group: '地名', title: place.title, detail: place.hierarchy.join(' · ') || place.id, view: 'timeline' });
    }
  }
  for (const mig of atlas.migrations ?? []) {
    if (hit(`${mig.title} ${mig.fromPlace} ${mig.toPlace} ${mig.id}`)) {
      results.push({ id: `mig:${mig.id}`, group: '地名', title: mig.title, detail: `${mig.fromPlace} → ${mig.toPlace}`, view: 'timeline' });
    }
  }
  return results.slice(0, 40);
}

export function findClaimBySubject(dna: DNADataset): DNAClaim[] {
  return dna.claims;
}

export function matchById(dna: DNADataset, id: string): DNAMatch | undefined {
  return dna.matches.find((m) => m.matchId === id);
}
