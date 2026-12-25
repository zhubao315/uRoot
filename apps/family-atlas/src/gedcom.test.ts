import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { eventYear, familyRelationLabel, parseGedcom, parseGedcomBytes } from './gedcom.ts';

const fixture = `0 HEAD
1 GEDC
2 VERS 7.0.18
1 CHAR UTF-8
1 NOTE synthetic fixture
0 @SRC0001@ SOUR
1 TITL Synthetic family register
0 @P000001@ INDI
1 NAME /Lin/Xiaoming
1 BIRT
2 DATE ABT 1901
2 PLAC Fictional River Village
2 SOUR @SRC0001@
1 FAMS @FAM000001@
0 @P000002@ INDI
1 NAME /Lin/Yu/
1 FAMC @FAM000001@
2 PEDI OTHER
2 _HRRL jisi
2 NOTE synthetic ritual-heir relation
2 SOUR @SRC0001@
0 @FAM000001@ FAM
1 HUSB @P000001@
1 CHIL @P000002@
1 SOUR @SRC0001@
0 TRLR
`;

test('parses people, family relationships and source links without upgrading certainty', () => {
  const atlas = parseGedcom(fixture, 'synthetic.ged');
  assert.equal(atlas.people.length, 2);
  assert.equal(atlas.families.length, 1);
  assert.equal(atlas.sources.length, 1);
  assert.equal(atlas.people[0].name, 'Lin Xiaoming');
  assert.equal(atlas.people[0].livingStatus, 'unknown');
  assert.equal(atlas.people[1].parentages[0].relation, 'jisi');
  assert.deepEqual(atlas.families[0].children[0].sourceIds, ['SRC0001']);
  assert.equal(atlas.fictional, true);
  assert.match(familyRelationLabel('jisi'), /嗣子/);
  assert.ok(atlas.warnings.some((warning) => warning.includes('生存状态未知')));
});

test('reports missing people and source references rather than inventing records', () => {
  const atlas = parseGedcom(`0 HEAD\n1 CHAR UTF-8\n0 @P000001@ INDI\n1 NAME /Unknown/\n1 SOUR @SRC9999@\n0 @FAM000001@ FAM\n1 HUSB @P999999@\n1 CHIL @P000001@\n0 TRLR`, 'local.ged');
  assert.ok(atlas.warnings.some((warning) => warning.includes('缺失来源 @SRC9999@')));
  assert.ok(atlas.warnings.some((warning) => warning.includes('缺失的人物 @P999999@')));
});

test('rejects files without people and non-UTF-8/ANSEL byte streams', () => {
  assert.throws(() => parseGedcom('0 HEAD\n1 CHAR UTF-8\n0 TRLR'), /没有找到 INDI/);
  const ansel = new TextEncoder().encode('0 HEAD\n1 CHAR ANSEL\n0 TRLR').buffer;
  assert.throws(() => parseGedcomBytes(ansel, 'ansel.ged'), /ANSEL/);
});

test('extracts a year only when the source date contains a supported year', () => {
  assert.equal(eventYear('ABT 1897'), 1897);
  assert.equal(eventYear('12 MAR 1904'), 1904);
  assert.equal(eventYear('未知'), null);
});

test('imports the existing synthetic uRoot GEDCOM golden fixture', () => {
  const goldenPath = new URL('../../../fixtures/golden-runs/golden-gedcom-7.0.18.json', import.meta.url);
  const golden = JSON.parse(readFileSync(goldenPath, 'utf8')) as { content: string };
  const atlas = parseGedcom(golden.content, 'golden-gedcom-7.0.18.ged');
  assert.equal(atlas.people.length, 18);
  assert.equal(atlas.families.length, 7);
  assert.equal(atlas.sources.length, 8);
  assert.ok(atlas.people.some((person) => person.parentages.some((parentage) => parentage.relation === 'jisi')));
  assert.equal(atlas.fictional, true);
});

test('the bundled app demo is synthetic and its family links are reciprocal', () => {
  const demoPath = new URL('./demo.ged', import.meta.url);
  const atlas = parseGedcom(readFileSync(demoPath, 'utf8'), 'demo.ged');
  assert.equal(atlas.people.length, 5);
  assert.equal(atlas.families.length, 2);
  assert.equal(atlas.sources.length, 2);
  assert.equal(atlas.fictional, true);
  assert.ok(!atlas.warnings.some((warning) => warning.includes('不互反')));
});
