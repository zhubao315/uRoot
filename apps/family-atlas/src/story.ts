// Family Story generator — strictly derived from imported, source-backed data.
// Never invents facts, never merges people, and separates "史实" (sourced) from
// "家族传说 / 待考" (unverified). Output is a draft for human review, never a
// write to the master vault.

import type { AtlasData, Person } from './gedcom';

export type StoryParagraph = {
  kind: 'fact' | 'unverified' | 'migration';
  title: string;
  body: string;
  sourceIds: string[];
};

export type FamilyStory = {
  generatedAt: string;
  sourceFile: string;
  facts: StoryParagraph[];
  unverified: StoryParagraph[];
  notice: string;
};

function personLabel(person: Person): string {
  return person.name || person.id;
}

/** Build a source-attributed family memory draft. */
export function buildFamilyStory(atlas: AtlasData): FamilyStory {
  const facts: StoryParagraph[] = [];
  const unverified: StoryParagraph[] = [];

  const sourced = atlas.people.filter((person) => person.sourceIds.length > 0);
  const unsourced = atlas.people.filter((person) => person.sourceIds.length === 0);

  for (const person of sourced.slice(0, 12)) {
    const birth = person.events.find((e) => e.type === 'birth');
    const death = person.events.find((e) => e.type === 'death');
    const parts: string[] = [];
    if (birth) parts.push(`出生：${birth.date || '日期未载'}${birth.place ? `，${birth.place}` : ''}`);
    if (death) parts.push(`逝世：${death.date || '日期未载'}${death.place ? `，${death.place}` : ''}`);
    facts.push({
      kind: 'fact',
      title: `${personLabel(person)}（${person.id}）`,
      body: parts.length ? parts.join('；') : '导入文件附有来源，但未记载生卒事件。',
      sourceIds: [...new Set(person.sourceIds)],
    });
  }

  for (const migration of atlas.migrations ?? []) {
    if (!migration.sourceIds.length) {
      unverified.push({
        kind: 'migration',
        title: `迁徙线索 · ${migration.title}`,
        body: `${migration.fromPlace || '出发地未载'} → ${migration.toPlace || '目的地未载'}（${migration.date || '年代未载'}）。未附来源，仅作待考线索。`,
        sourceIds: [],
      });
      continue;
    }
    facts.push({
      kind: 'migration',
      title: `迁徙记录 · ${migration.title}`,
      body: `${migration.fromPlace || '出发地未载'} → ${migration.toPlace || '目的地未载'}（${migration.date || '年代未载'}）。`,
      sourceIds: migration.sourceIds,
    });
  }

  if (unsourced.length) {
    unverified.push({
      kind: 'unverified',
      title: '未附来源的人物（待考 / 家族传说）',
      body: `${unsourced.slice(0, 10).map(personLabel).join('、')}${unsourced.length > 10 ? ` 等 ${unsourced.length} 人` : ''}在导入文件中未附来源；此处仅列出人物名称，不作为已证史实，也不得由 AI 润色为确定事实。`,
      sourceIds: [],
    });
  }

  return {
    generatedAt: new Date().toISOString(),
    sourceFile: atlas.fileName,
    facts,
    unverified,
    notice: '本页仅为基于已导入数据的草稿视图，严格区分「史实（附来源）」与「待考 / 家族传说（未附来源）」。任何内容须经人工核对原始来源后，方可按 Proposed Patch 流程进入正式研究库；AI 不直接写入正式 Vault。',
  };
}
