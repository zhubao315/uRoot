# uRoot 品牌标志迁移报告：U 型根脉 → 定制花体 R（0.0.6）

> 交付范围：只替换品牌 Logo 系统。**不重命名 uRoot、不改产品定位、不改 GEDCOM / Vault 数据模型 / AI Research Engine / IndexedDB / PWA 数据存储兼容逻辑**；功能性家族树图标、关系节点与研究流程插画不属于品牌 Logo，保持独立。
> 唯一品牌源：`brand/assets/logo/`（R 字形家族）。同步链路：`scripts/sync-brand.py` → `docs/assets/brand/`、`apps/family-atlas/public/`、PWA PNG。

## 1. 新旧 Logo 变更对照

| 维度 | 旧版（0.0.4–0.0.5） | 新版（0.0.6） |
|---|---|---|
| 核心符号 | U 型根脉：U 形主根脉 + 内部三叉根脉 + 5 个连接节点 | 原创定制花体大写 **R**（取自 Root）：斜主干 + 书法字碗 + 舒展长尾 |
| 绘制方式 | 描边路径（`stroke`）+ 圆点节点 | 填充路径（`fill`），纯手绘 Bézier，不依赖字体 |
| 品牌语义 | 从共同根源分出的世系与证据连接 | 根脉（Root）的首字母，传承感 + 现代科技品牌简洁度 |
| 小尺寸适配 | 单一字形，小尺寸易糊 | **同一字形家族双光学版本**：完整花体 R（≥64px）与小尺寸简化 R（加粗笔画、更大字腔、去细线，16–48px / favicon / App 图标） |
| 色彩 | 深海军蓝主形 + 档案蓝节点 + 传承绿节点 | 单色系为主：Deep Navy `#14243B` / Archive Blue `#3474B8` / 反白 `#FFFFFF`（不改视觉标准色） |
| 字体依赖 | 无 | 无（路径绘制） |
| 识别签名 | `M16 14 V36`（U 主脉）、`M32 52 V34`（内部分叉） | 完整 R `M17.5 18 C17.5 12.5`；简化 R `M17 10 L27 10 L24 54 L15 54 Z` |

旧 U 型路径 `M16 14 V36` / `M32 52 V34` 在全仓库用户界面、品牌 SVG、PWA 资源、Manifest 中 **0 命中**（仅 0.0.4 历史审计文档按历史保留）。

## 2. 品牌资产清单（唯一源 `brand/assets/logo/`）

### 2.1 SVG 源（15 个）

| 文件 | 用途 | 大小 | SHA-256（前 12） |
|---|---|---|---|
| `logo-symbol.svg` | 完整花体 R 图形标（主标志、报告、书籍） | 997 B | `51924c8d478f` |
| `logo-symbol-small.svg` | 小尺寸简化 R（favicon / App 图标派生源） | 604 B | `970af2f49979` |
| `logo-symbol-white.svg` | 白色反色完整 R | 883 B | `6ef59df41854` |
| `logo-symbol-blue.svg` | 档案蓝完整 R | 880 B | `1f0ef720ce5a` |
| `logo-symbol-small-white.svg` | 白色反色简化 R（小尺寸 PNG 源） | 490 B | `399cd5ca1521` |
| `logo-symbol-small-blue.svg` | 档案蓝简化 R（小尺寸 PNG 源） | 491 B | `a48643b5ad4e` |
| `logo-horizontal.svg` | 横版：网站顶部、产品导航、README 品牌图 | 1254 B | `3ba6f912c988` |
| `logo-stacked.svg` | 竖版：宣传物料、启动界面 | 1326 B | `02c7a2056186` |
| `logo-white.svg` | 纯白反色横版（深色背景） | 1254 B | `f72ef413e723` |
| `logo-dark.svg` | 单色深海军蓝横版（文件、印刷） | 1254 B | `a9f75897dba7` |
| `logo-blue.svg` | 档案蓝单色横版 | 1254 B | `91854b924a53` |
| `favicon.svg` | 浏览器图标（深蓝圆角方 + 白色简化 R） | 522 B | `f569f3e318e2` |
| `app-icon.svg` | PWA / App 图标矢量源（圆角方 + 白色简化 R） | 532 B | `4bc1fd56a2ed` |
| `app-icon-maskable.svg` | Maskable / Apple Touch 图标源（满版底 + 白色简化 R） | 544 B | `887e29263328` |
| `logo-preview.svg` | 品牌资产预览板（同步至 `docs/assets/brand/` 及 `.png`） | 11438 B | `37ca0148dcba` |

### 2.2 多尺寸 PNG（`brand/assets/logo/png/`，resvg-py 栅格化）

| 文件 | 尺寸 | 源 SVG | 大小 | SHA-256（前 12） |
|---|---|---|---|---|
| `symbol-navy-16.png` | 16×16 | `logo-symbol-small.svg` | 387 B | `4e82bf5f70aa` |
| `symbol-navy-24.png` | 24×24 | `logo-symbol-small.svg` | 476 B | `2808cb7d7559` |
| `symbol-navy-32.png` | 32×32 | `logo-symbol-small.svg` | 551 B | `45515bf26590` |
| `symbol-navy-48.png` | 48×48 | `logo-symbol-small.svg` | 792 B | `83a0d1338364` |
| `symbol-navy-64.png` | 64×64 | `logo-symbol.svg` | 1555 B | `3d7898495e9e` |
| `symbol-navy-128.png` | 128×128 | `logo-symbol.svg` | 3022 B | `1511e41efe97` |
| `symbol-navy-192.png` | 192×192 | `logo-symbol.svg` | 4562 B | `7640da39da32` |
| `symbol-navy-512.png` | 512×512 | `logo-symbol.svg` | 12733 B | `57f6e072f89a` |
| `symbol-white-32.png` | 32×32 | `logo-symbol-small-white.svg` | 555 B | `3c8b9019ee41` |
| `symbol-white-64.png` | 64×64 | `logo-symbol-small-white.svg` | 940 B | `5b1f7551dca6` |
| `symbol-blue-32.png` | 32×32 | `logo-symbol-small-blue.svg` | 571 B | `5c8efcf86662` |
| `symbol-blue-64.png` | 64×64 | `logo-symbol-small-blue.svg` | 958 B | `3c4d04a9cb93` |

### 2.3 同步副本与社交图

| 位置 | 来源 |
|---|---|
| `docs/assets/brand/`（15 个 SVG + `logo-preview.png`） | `brand/assets/logo/` 逐字节同步 + `logo-preview.svg` 栅格化 |
| `docs/assets/brand/og-image.svg`、`apps/family-atlas/public/og-image.svg` | `brand/assets/social/og-image.svg`（R 版重绘） |
| `apps/family-atlas/public/favicon.svg` | `brand/assets/logo/favicon.svg` |

## 3. 使用位置替换清单

| 使用位置 | 文件 | 替换内容 |
|---|---|---|
| 主站顶部导航 Logo | `docs/index.html`（`.brand-mark`） | 内联完整花体 R 三路径（`fill="var(--ur-primary)"`），viewBox 0 0 64 64 |
| 主站 Favicon | `docs/index.html` → `assets/brand/favicon.svg` | 指向 R 版 favicon |
| 主站 OG / Twitter 图 | `docs/index.html` → `assets/brand/og-image.svg` | 指向 R 版社交图 |
| 主站版本标识 | `docs/index.html`（eyebrow、footer） | 0.0.6 |
| 工作台侧栏 / 移动端导航 Logo | `apps/family-atlas/src/main.tsx`（`.brand-mark`） | 内联简化 R 三路径（`fill="var(--ur-on-dark)"`） |
| 工作台 Favicon | `apps/family-atlas/index.html` → `./favicon.svg` | R 版 favicon（经 `public/favicon.svg` 同步） |
| 工作台 OG 图 | `apps/family-atlas/index.html` → `./og-image.svg` | R 版社交图 |
| PWA Manifest | `apps/family-atlas/public/manifest.webmanifest` | 图标指向 R 版 PNG；`id` / `start_url` / `scope` 保持 `"./"` 不变 |
| App 图标 / Maskable / Apple Touch | `apps/family-atlas/public/icon-*.png`、`apple-touch-icon.png` | resvg 从 `app-icon.svg` / `app-icon-maskable.svg` 栅格化 |
| README 品牌图 | `README.md`、`README_EN.md` | 顶部新增横版 R Logo（`brand/assets/logo/logo-horizontal.svg`） |
| 品牌指南 | `brand/BRAND_GUIDELINES.md` | 重写为 R Lettermark 规范（构成、双光学版本、资产清单、场景、最小尺寸、安全留白、错误用法、同步流程） |
| 视觉资产清单 | `docs/brand/VISUAL_ASSET_INVENTORY.md` | 0.0.6 R 资产清单与同步说明 |
| 设计系统规范 | `docs/brand/DESIGN_SYSTEM_SPEC.md` | 同步链路新增 resvg 栅格化；新增「品牌标志：R Lettermark（0.0.6 起）」 |
| 更新日志 | `CHANGELOG.md` | 新增 `[0.0.6]` 完整条目 |

## 4. SVG / PNG 生成报告

- **SVG 源**：15 个 R 字形资产全部为手绘 Bézier 路径，无 `<image>`、无外链字体、无第三方图标库；`role="img"` + `aria-label` + `<title>` 齐备。
- **PNG 栅格化**：`scripts/sync-brand.py` 统一使用 **resvg-py 0.6.0**（Rust resvg 绑定），不再使用 Pillow 手绘；`resvg_py.svg_to_bytes(svg_string=..., width=..., height=...)` 输出 PNG。
- **失败策略**：缺少 `resvg-py` 时脚本打印 `ERROR: resvg-py is required ... refusing to keep stale icons.` 并 **exit 1**，不静默保留旧图标（已实测验证）。
- **一致性校验**：同步后逐字节校验 `docs/assets/brand/` 副本与 `brand/assets/logo/` 源的 SHA-256；校验 PNG 尺寸与 IHDR；`test_brand_sync.py` 将 PWA PNG 与 SVG 源重新栅格化后逐像素比对。
- **多尺寸导出**：16/24/32/48 使用简化 R，64/128/192/512 使用完整 R；白色与档案蓝各导出 32/64。
- **可重复执行**：同步脚本幂等，连续两次执行输出一致（`test_sync_is_idempotent` 通过）。

## 5. 小尺寸可读性测试

度量口径：不透明度 > 40 的像素占全图像素比例（非空白、非糊块），阈值 0.12–0.62。

| 尺寸 | 源 SVG | 不透明像素占比 | 结论 |
|---|---|---|---|
| 16×16 | `logo-symbol-small.svg` | 0.340 | 通过（清晰可辨，非空白） |
| 24×24 | `logo-symbol-small.svg` | 0.325 | 通过 |
| 32×32 | `logo-symbol-small.svg` | 0.301 | 通过 |
| 48×48 | `logo-symbol-small.svg` | 0.293 | 通过 |
| 64×64 | `logo-symbol.svg` | 0.204 | 通过（完整花体 R 笔画更舒展） |

视觉检查：16/24/32/48/64px 与 `logo-preview.svg`（含横版、竖版、反色、favicon、App 图标、OG、各尺寸排布）经 resvg 渲染逐张人工核对，无糊块、无裁切。

## 6. PWA 图标验证

| 资源 | 尺寸 | 源 SVG | SHA-256（前 12） |
|---|---|---|---|
| `icon-192.png` | 192×192 | `app-icon.svg` | `0af095ecb873` |
| `icon-512.png` | 512×512 | `app-icon.svg` | `7d511c96a552` |
| `icon-maskable-192.png` | 192×192 | `app-icon-maskable.svg` | `736bb7dba023` |
| `icon-maskable-512.png` | 512×512 | `app-icon-maskable.svg` | `a739ae145e6b` |
| `apple-touch-icon.png` | 180×180 | `app-icon-maskable.svg` | `a56a2e193f99` |

- 独立 App 图标：圆角方 + 居中白色简化 R，留白满足安全区。
- Maskable 图标：满版底色 + 白色简化 R，主体位于中心安全圆内，兼容 Android 自适应裁切。
- Manifest：`id` / `start_url` / `scope` 保持 `"./"`（已安装 PWA 身份不变）；`name` = `uRoot · 全球寻根研究平台`、`short_name` = `uRoot`；图标为 R 版 PNG + SVG favicon。
- 自动化测试 `test_manifest_and_icons_consistent` 与 `test_pwa_png_matches_svg_source` 通过。

## 7. 自动化测试结果

| 测试项 | 结果 |
|---|---|
| `test_tokens_json_is_single_source` | PASS |
| `test_generated_css_matches_source` | PASS |
| `test_brand_assets_present_and_synced` | PASS |
| `test_logo_assets_are_r_lettermark` | PASS |
| `test_ui_does_not_reference_old_u_mark` | PASS |
| `test_pwa_png_matches_svg_source` | PASS |
| `test_small_size_readability_not_blank_or_blob` | PASS |
| `test_manifest_and_icons_consistent` | PASS |
| `test_sync_is_idempotent` | PASS |
| `test_landing_page_version_and_seo` | PASS |
| `scripts/tests/test_brand_sync.py` 合计 | **10 passed**（无警告） |
| 6 项仓库校验（含 `validate-research version=0.0.6`、privacy、links） | 全部 PASS |
| 工作台 `npm run build`（typecheck + 27 tests + vite build） | PASS |
| 全量 Python pytest | 见 CHANGELOG / CI 结果 |

## 7.5 页面截图（本地无头 Chrome，CDP 设备模拟）

| 截图 | 视口 | 文件 |
|---|---|---|
| 主站桌面 | 1440×1100 | `docs/brand/screenshots/landing-desktop-1440.png` |
| 主站移动端 | 390×844 | `docs/brand/screenshots/landing-mobile-390.png` |
| 工作台桌面 | 1440×1000 | `docs/brand/screenshots/workbench-desktop-1440.png` |
| 工作台移动端 | 390×844 | `docs/brand/screenshots/workbench-mobile-390.png` |

核对结果：主站顶部导航显示完整花体 R + uRoot 横版；移动端主站 390px 视口汉堡菜单与 R 标志正常，无横向溢出；工作台侧栏显示简化 R（白色反色）+ uRoot；移动端工作台顶部导航与抽屉侧栏正常。截图为本地静态站点（`docs/` + `apps/family-atlas/dist` 合并）经无头 Chrome 渲染，非真机设备。

## 8. 剩余问题与诚实边界

1. **真机设备截图回归：待真机验证**。本次已生成桌面（1440px）与移动（390px）无头 Chrome 截图，但未在 iPhone / iPad / Android / PC 真实设备上验收。
2. **GitHub Pages 线上校验**：待本次提交推送并完成 CI 后，再核验线上 `/uRoot/`、`/uRoot/atlas/` 与 `/uRoot/assets/brand/logo-symbol.svg` 等资源为 R 版。
3. **README 图片在 GitHub 的渲染**：GitHub 对 README 内 SVG `<img>` 的支持可能受 CSP 限制，如线上显示异常可改用 PNG 导出（`brand/assets/logo/png/symbol-navy-64.png` 或后续补导出横版 PNG）。
4. **历史文档**：`docs/brand/BRAND_AUDIT.md`、`BRAND_RELEASE_AUDIT.md`、`IMPLEMENTATION_ROADMAP.md` 等 0.0.4 审计文档仍记录 U 型根脉阶段，按历史保留，不作为现行规范。
5. **品牌标志来源**：手工路径设计 + resvg 渲染检查，非外部图像生成模型产物，无第三方字体或图标版权依赖。
