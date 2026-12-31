<p align="center"><img src="brand/assets/logo/logo-horizontal.svg" alt="uRoot · Global Genealogy & Genetic Research Platform" width="280"></p>

# uRoot · Global Genealogy & Genetic Research Platform

> Every family clue, traceable. Evidence · Heritage · Connection.

> A Chinese-first, internationally compatible, local-first, Obsidian-native, AI-assisted genealogy toolkit for researching Chinese family roots across mainland China, Hong Kong, Macau, Taiwan, and global Chinese communities. **No invented ancestors. No merging people by romanized name alone. No AI output treated as verified fact.**

Chinese primary documentation: [README.md](README.md) · Getting started: [START_HERE.md](START_HERE.md) · Specs: [spec/00_product_vision.md](spec/00_product_vision.md)

> **Landing page**: <https://zhubao315.github.io/uRoot/> · **uRoot Workbench PWA**: <https://zhubao315.github.io/uRoot/atlas/> (compatibility path retained) · **Open Research Data Hub**: <https://zhubao315.github.io/uRoot/research-center.html> · sources in `docs/` and `apps/family-atlas/`. Audit & roadmap: `docs/roadmap/`.
>
> **1.0 public content centers**: [Surnames](https://zhubao315.github.io/uRoot/surnames.html) · [Clans](https://zhubao315.github.io/uRoot/clans.html) · [Jiapu catalogs](https://zhubao315.github.io/uRoot/jiapu.html) · [Y-DNA tree](https://zhubao315.github.io/uRoot/ytree.html) · [Migration & historical places](https://zhubao315.github.io/uRoot/migration.html) · [Ancestry services](https://zhubao315.github.io/uRoot/services.html)

## What is in this kit

- **45 archive guides**: 24 original international guides preserved byte-for-byte, plus 21 new Chinese/diaspora guides (6 mainland China, Hong Kong, Macau, Taiwan, a diaspora overview, and 11 regional guides).
- **A Markdown/YAML vault model**: 14 entity types, stable IDs, raw values kept separate from normalized values, three evidence tiers, six research statuses, explicit non-biological relationship types.
- **21 numbered prompts, 21 review cards, and 4 copy-ready user templates** covering research start, ancestral origin, jiapu reading, name variants, historical places, calendar conversion, migration, evidence, citation, archive requests, oral history, overseas reverse tracing, surname/tanghao/zibei, OCR review, same-name disambiguation, privacy, GEDCOM export, gaps, and archival maintenance.
- **Runnable tooling**: JSON Schema, calendar/name/place helpers, review-first OCR pipeline, GEDCOM 7.0.18 and 5.5.1 export and validation, privacy audit, and repo/vault/archive/prompt validators.
- **uRoot Workbench (optional local visual module)**: `apps/family-atlas` (PWA published to `/atlas/`; 0.0.3 adds touch gestures & zoom) — read-only local GEDCOM / uRoot Vault / ZIP import with family tree, person profile, source, timeline, migration and family-story views. Data is never uploaded or saved automatically; no map geocoding; IndexedDB copies are strictly opt-in and can be encrypted with Web Crypto AES-GCM + PBKDF2 or exported as versioned `.uroot` encrypted backups with multi-workspace (see `apps/family-atlas/README.md`).
- **Reproducible acceptance material**: three fully fictional cases (mainland clan, Singapore overseas family, mainland–Hong Kong–Taiwan cross-border family) and synthetic fixture vaults.
- **Honest limits**: new archive guides are `desk_checked` with `last_verified: null`. They were not tested archive-by-archive with online requests, logins, fees, or reproductions.

## uRoot 1.0 · Ancestry Knowledge Platform (1.0.0)

Version 1.0 delivers 13 independently committed prompt groups (Prompt 00–12; see [docs/roadmap/1.0-ancestry-platform/](docs/roadmap/1.0-ancestry-platform/) and the [acceptance matrix](docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md)), extending the toolkit into a browsable, searchable, verifiable public ancestry knowledge layer. All public entities are research leads only and follow three conceptual boundaries — **same surname ≠ same clan; a clan claim ≠ proven blood relation; a verified historical fact ≠ a proven lineage** — plus per-domain scientific caveats. Nothing is auto-written into the Vault, no people are merged, and no details are fabricated.

**Public content centers (static GitHub Pages)**

- [Surnames](https://zhubao315.github.io/uRoot/surnames.html): 20 common surnames with 60 origin claims (`SURN-*` / `CLAIM-*`), keeping easily confused surnames (e.g. 许 / 徐) separate.
- [Clans & branches](https://zhubao315.github.io/uRoot/clans.html): 10 clan cultural labels and 10 branches (`CLAN-*`); hall names and prefectures are cultural labels, not blood-relation conclusions; `living_person_excluded=true`.
- [Jiapu catalogs](https://zhubao315.github.io/uRoot/jiapu.html): catalog-level records for 10 genealogies plus editions and volumes (`JIC-*` / `JIE-*` / `JIV-*`); call numbers marked "待核" (to verify); no genealogy page images published without verified rights.
- [Y-DNA tree](https://zhubao315.github.io/uRoot/ytree.html): 16 population-genetics backbone nodes and 16 branches (`YT-*`); defining markers link to ISOGG and are never mirrored; no personal DNA results.
- [Migration & historical places](https://zhubao315.github.io/uRoot/migration.html): 10 direction-only migration clues (`MIG-*`) and 23 historical place names (`HPL-*`); no fabricated ship names, ports or coordinates.
- [Ancestry services](https://zhubao315.github.io/uRoot/services.html): 3 service offerings, 5 consultation stages (`SRV-*` / `CST-*`) and one `EvidenceFragment` service contract; no over-promising (never guarantees finding ancestors), no sensitive data collection (ID numbers, home addresses), submissions private by default.

**Workbench & research center**

- The Workbench adds a read-only "Surnames & Clans" view (`apps/family-atlas/src/ancestry-catalog.ts` / `ancestry-catalog-view.tsx`) linking surnames, clans and jiapu catalogs via `SURN-*` anchors; external items can only be confirmed as session references — never auto-written to the Vault and never merged.
- The [Research Center](https://zhubao315.github.io/uRoot/research-center.html) adds `#readiness` and `#compliance`: per-source ingestion readiness gates for all 29 sources (6 classes: `keyless_open_candidate` 5 / `rights_review_required` 14 / `username_required` 1 / `api_key_required` 2 / `institution_login_required` 1 / `link_only_no_ingest` 6) and a 6-step compliant ingestion checklist. **No real ingestion is claimed**: `real_external_dataset_records` stays 0.
- SEO & content discovery: `scripts/seo-build` deterministically generates schema.org JSON-LD (9 pages), `sitemap.xml` (16 URLs) and `robots.txt` from real pages and indexes; `SearchAction` points to the `research-center.html?q=` deep link, with 12 suggestions derived from the real index and 6 content-domain entries.

**Data assets & quality gate**

- `schema/ancestry/` adds 13 draft 2020-12 / 1.0 JSON Schemas (the existing 18 schemas are untouched); `data/ancestry/` holds 117 public entities across 10 types.
- Static index `indexed_items = 323` (including 91 new 1.0 public entities and 6 synthetic structural fixtures), all recomputed from real files.
- `scripts/quality-gate` writes `docs/data/quality-gate.json`, verifying 13 schemas, required fields of 117 entities, three conceptual boundaries (91 entities), per-type safety guards and reference integrity; the CI chain now has 14 validators (`.github/workflows/validate.yml`).

## Global Genealogy AI Research Engine (0.0.1; 0.0.3 adds GEDCOM fidelity audit & evidence ledger)

Version `0.0.1` adds a six-layer, model-agnostic research engine: 8 role definitions (`agents/roles/`), GPS five-level evidence ratings with source-independence union-find, Research Cases with 7 regenerable CSV audit views, checkpoint/resume, human-approved Proposed Patches with backups and revert, Red Team independent refutation (exact 9 fields), Chinese document intelligence, and offline self-contained Family Heritage HTML/Markdown/PDF reports.

- Entry points: `scripts/research`, `scripts/validate-research`, `scripts/generate-research-reports`.
- Specs: [spec/agentic-research-architecture.md](spec/agentic-research-architecture.md), [spec/gps-evidence-framework.md](spec/gps-evidence-framework.md), [spec/agent-evaluation-framework.md](spec/agent-evaluation-framework.md), [spec/family-report-generation.md](spec/family-report-generation.md); notices: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Honesty note: local execution is a deterministic rule simulation (`local_deterministic_simulation`), never disguised as real online archive lookup or external multi-agent inference; AI never writes the master vault without human approval.

## DNA Genetic Research (since 0.0.7)

Version 1.0.0 integrates genealogy, DNA, archives and AI analysis as four linked but strictly distinct evidence tracks. DNA supports **biological kinship research propositions only**; it never overrides or auto-rewrites genealogical, legal, adoption, step or lineage-designated relationships. Raw genotype files (VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED) are forbidden from the vault and public Pages.

- `scripts/dna-research`: imports only user-authorized CSV/TSV summary exports; deterministic cM screening ranges, shared-match clustering, same-chromosome same-genome-build segment overlap, ≥3-person triangulation candidates, 12 quality flags and lineage evidence scope.
- `scripts/validate-dna`: validates 9 `schema/dna/*.schema.json`, 4 required documents, fixture smoke imports, store round-trip and 12 fully fictional DNA Evals.
- **Workbench**: nine DNA sub-views plus a unified evidence network linking genealogical and genetic nodes; conflicts are surfaced as research questions, never auto-merged.
- **Privacy**: DNA local storage requires an encryption passphrase (AES-256-GCM + PBKDF2, 310,000 iterations); cloud AI is off by default and opt-in only sends de-identified aggregate summaries; medical/insurance/law-enforcement uses are prohibited. See [spec/dna-privacy-and-consent.md](spec/dna-privacy-and-consent.md).
- **Honest boundary**: local runs are labelled `local_deterministic_simulation`; hypotheses top out at `possible`/`unresolved`; no automatic vault writes, person merges or parentage confirmation. Real AI provider gateway, external online archive lookup and large-scale benchmarks remain unverified.

## Open Research Data Hub (since 0.1.0; 1.0.0 adds operations status & readiness gates)

Version 0.1.0 focuses on four classes of sourced, rights-documented, traceable public research assets rather than adding more feature menus: genealogy & historical persons, DNA & population-genetics literature, migration & historical geography, and primary documents & evidence fragments.

- **Registry & license governance**: `data/registry/` (29 sources, A–I license tiers, offline update policy), `data/catalog/datasets.yml` (Dataset Manifests), `data/manifests/` (SHA-256 & dataset lock). Every file in `data/public/` must be backed by a `public_allowed` manifest. The repo MIT code license does **not** cover third-party data; unknown license means index-only, no download/mirror/publish.
- **14 topic indexes**: `data/catalog/topics/` (6 Chinese genealogy CG01–CG06, 8 migration MG01–MG08, plus `index.json`); `literature/` with 14 unified topics T01–T14, 12 collections C01–C12, DOI-verified bibliography cards and Obsidian Markdown+YAML export.
- **5 governance CLIs**: `data-registry-validate`, `data-audit`, `data-fetch`, `data-update`, `data-report` — offline by default, no bulk remote fetching in CI, API keys read from environment variables only.
- **Page-level traceability & two data corrections**: 16-field `EvidenceFragment`; DNA match clusters are labelled "shared matching relationship group" (not "identified common ancestor"), and the Shared cM version is corrected to `uroot-internal-screening-envelope-v1` with upstream Shared cM Project v4.0 (2020-03) provenance and no fabricated probabilities.
- **Research Library (Prompt 08, 0.1.0)**: the [Research Center](https://zhubao315.github.io/uRoot/research-center.html) offers browser-local global search, advanced filters, category browsing and a unified resource detail drawer over a static index; match basis is transparent (zh-Hans/Hant folding / pinyin candidates / ambiguous multi-surname warnings / historical place aliases) and statistics are recomputed from real files (`real_external_dataset_records: 0`). The Workbench exposes public-source lookups in global search, the archive center, person profiles and the evidence center; external items are candidates only and are never auto-written into the formal Vault.
- **Static index generator**: `scripts/site-index-build` (`--check` mode) builds `docs/data/research-index.json` and `docs/data/research-stats.json` in CI; no backend database or server API key, and keyed external APIs only via a secure local service or user-authorized connector.
- **Specs & audits**: [spec/open-research-data-hub.md](spec/open-research-data-hub.md), [spec/document-intelligence-pipeline.md](spec/document-intelligence-pipeline.md), [docs/roadmap/0.0.8-data-expansion/](docs/roadmap/0.0.8-data-expansion/) (9 docs) and [docs/roadmap/0.1.0-public-research-data/](docs/roadmap/0.1.0-public-research-data/). Online archive lookup, real OCR/HTR models and evaluation sets, and real AI gateways remain `Planned` / unverified.

## Repository map

```text
apps/family-atlas/ uRoot Workbench PWA (built into Pages /atlas/)
archives/       24 original international guides (never rewritten) + 21 new guides + README.md
data/           era-year tables, dialect romanization tables, historical place hints; data/ancestry/ 1.0 public entities (117); data/registry/ source registry
docs/           static site: landing page, Research Center, 1.0 content centers, sitemap/robots and static JSON indexes
examples/       three complete fictional acceptance cases (A mainland clan / B Singapore / C cross-border)
fixtures/       minimal-vault, demo-vault, golden-runs, OCR sample pages, acceptance README
guides/         beginner guides and case tutorials
checklists/     first week, adding an ancestor, interviews, scans/OCR, archive requests, sharing, AI review
prompts/        21 numbered prompts + README + user-templates/
review-cards/   21 review cards + README
reference/      13 references on naming, dialect romanization, places, calendars, OCR, migration, evidence, privacy, archives, data model, GEDCOM, citations, AI limits
schema/         uRoot-frontmatter.schema.json; schema/ancestry/ 13 1.0 public entity schemas
scripts/        validators, 1.0 data builders (build_*), static index / SEO / quality gate, GEDCOM, OCR, quality report
spec/           product/architecture/validation specs 00–07 + acceptance report
vault-template/ copyable Obsidian research vault template
workflows/      10 end-to-end workflows
```

## Quick start

```bash
cp -r vault-template ~/Documents/my-roots
cd ~/Documents/my-roots
# open the copy in Obsidian (or any Markdown editor), then follow START_HERE.md
scripts/validate-vault ~/Documents/my-roots
```

Export GEDCOM (living and unknown-status people are excluded by default):

```bash
scripts/gedcom_export ~/Documents/my-roots --version 7.0.18 -o family-private.ged
scripts/gedcom_export ~/Documents/my-roots --version 5.5.1 -o family-55.ged
scripts/gedcom_validate family-private.ged --completeness-vault ~/Documents/my-roots
```

Minimum Python **3.10** (CI uses 3.14). Install dependencies with `python -m pip install -r requirements.txt` (`pyyaml`, `pytest`, `pillow`); you can also clone and run `scripts/*` directly without installing a package.

Validate this repository:

```bash
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
scripts/validate-research
scripts/validate-dna
scripts/data-registry-validate
scripts/data-audit
scripts/source-operations-report --check
scripts/data-center-readiness --check
scripts/site-index-build --check
scripts/seo-build --check
scripts/quality-gate --check
python3 -m pytest -q scripts/tests
scripts/quality-report --output quality-report.md
```

The 14 validators and `pytest` run in CI (`.github/workflows/validate.yml`); the `apps/family-atlas` Workbench additionally runs `tsc --noEmit`, 51 `tsx --test` cases and `vite build`.

`quality-report.md` is a generated artifact (gitignored), regenerated by CI on release; its 2 `living_status unknown` warnings are expected (excluded from shareable GEDCOM by default), not errors. The optional `lunardate` package is imported lazily and only needed for exact lunar calendar conversion for 1900 and later. Missing it produces a clear limitation message, never a guessed date.

## Core design rules

- **Raw values first.** Dates keep `raw`, `calendar`, `precision`, optional era fields, and an optional `gregorian` object. Missing parts stay missing.
- **Evidence tiers** are `strong_signal`, `moderate_signal`, `speculative`. **Statuses** are `lead`, `transcribed`, `reviewed`, `corroborated`, `verified`, `rejected`. `verified` requires `strong_signal`; speculative claims cannot be marked corroborated or verified.
- **Relationships are not biological by default.** `adopted`, `step`, `foster`, `jisi` (ritual heir), `lineage_designated`, and `unknown` are explicit and require explanatory notes; GEDCOM export preserves the distinction.
- **Name matching never auto-merges.** `scripts/name_match` always returns `auto_merge_allowed: false` and `can_merge_people: false`; romanized-only matches top out at `moderate_candidate`.
- **Privacy by default.** Living or unknown-status people cannot be `public`; sensitive records must be `private`; default GEDCOM export excludes them.
- **AI is an assistant.** Every prompt output is a draft; humans must verify against original sources and record the review in the research log.

## Archive coverage

- **International (24 original guides)**: 14 Europe, 8 Americas, 2 Oceania/transnational.
- **Mainland China (6)**: comprehensive archives, jiapu collections, gazetteers, household/civil/notarial records, clans/ancestral halls/overseas-Chinese associations, epigraphy/tombstones.
- **Hong Kong, Macau, Taiwan (3)**: government archives, libraries, registries, newspaper and community collections; Taiwan includes Japanese-era household registration.
- **Diaspora (12)**: overview, Singapore, Malaysia, Indonesia, Thailand, Philippines, Vietnam–Cambodia, United States, Canada, Australia, Europe, Latin America–Caribbean.

> **Verification statement**: all 21 new guides use `verification_status: desk_checked` and `last_verified: null`. Several official sites could not be reached during environment checks (DNS failure, HTTP 403, timeouts); each guide records those probe results in `## 最近核验`. Fees, accounts, reproduction permissions, open years, and local holdings must be confirmed with each institution.

## Provenance and license

Contribution rules are in [CONTRIBUTING.md](CONTRIBUTING.md). The MIT [LICENSE](LICENSE) is preserved unchanged. All people, clans, archives, institutions, and events under `fixtures/` and `examples/` are explicitly fictional.

**Honest limits (1.0)**: 1.0 public entities (surname origins, clan cultural labels, jiapu catalog entries, Y-DNA tree, migration clues, historical places, ancestry services) are offline `desk_checked` research leads only; `real_external_dataset_records` is honestly 0; no guarantee of finding ancestors, and no blood-relation, legal or professional historical conclusion.
