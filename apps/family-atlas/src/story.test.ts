import assert from 'node:assert/strict';
import { test } from 'node:test';
import { parseGedcom, type AtlasData } from './gedcom.ts';
import { buildFamilyStory } from './story.ts';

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
0 @P000002@ INDI
1 NAME /Lin/Unsourced
0 TRLR`;

test('family story separates sourced facts from unverified entries', () => {
  const atlas: AtlasData = parseGedcom(fixture, 'synthetic.ged');
  const story = buildFamilyStory(atlas);
  assert.ok(story.facts.length >= 1);
  assert.ok(story.unverified.length >= 1);
  assert.ok(story.facts.every((p) => p.sourceIds.length > 0));
  assert.ok(story.unverified.every((p) => p.sourceIds.length === 0));
  assert.match(story.notice, /人工核对/);
});
