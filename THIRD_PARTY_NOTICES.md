# Third-Party Notices（第三方声明）

## 0. Family Atlas 客户端依赖（0.0.2 / 0.0.3）

- `apps/family-atlas` 运行时使用 React、React DOM、Vite、TypeScript 与 `yaml`（解析 YAML frontmatter），开发/测试使用 `@vitejs/plugin-react`、`tsx`、`fake-indexeddb`、`@types/*`；具体版本与 MIT 许可见 `apps/family-atlas/package.json` 与 `package-lock.json`。
- 0.0.2 新增的 ZIP 读写（`src/zip.ts`）、本地加密（`src/crypto.ts`，基于浏览器原生 Web Crypto AES-GCM + PBKDF2）、多工作区存储（`src/workspaces.ts`）与家族故事（`src/story.ts`）均为**零第三方依赖的独立实现**，未引入新的外部密码学或压缩库。
- 0.0.3 新增的手势状态机（`src/gestures.ts`）为**零第三方依赖的独立实现**，交互设计参考 Strom（AGPL-3.0）的移动端手势理念，但未复制其任何源代码；许可与复用边界见 `docs/roadmap/0.0.3-COMPETITIVE_MATRIX.md`。
- PWA 图标为基于品牌规范的程序化合成 PNG（见 `docs/roadmap/`），不含任何真实个人资料。
- 0.0.3 新增的 `scripts/uRoot/research/interop.py` 与 `evidence_ledger.py` 亦为独立实现，仅借鉴 GEDCOM 保真审计与证据台账的通用方法，未复制任何上游项目代码。
- 0.0.4 品牌视觉资产（U 型根脉标志、`brand/tokens.json`、`docs/assets/*.svg`、`scripts/sync-brand.py` 及图标）均为本项目原创几何矢量与程序化合成 PNG，未复制任何第三方 Logo、字体文件或插画；图标风格遵循通用的 Lucide 线性设计规范（ISC License 风格约定），未引入其代码或图标文件。

## 1. uRoot Research Engine 的独立实现声明

uRoot Global Genealogy AI Research Engine 在方法论设计阶段参考了两个采用 MIT License 的公开家谱研究项目。本仓库 **研究引擎中的实现代码（`scripts/uRoot/research/` 全部模块、`agents/roles/`、`schema/research/`、`evals/research-evals/`）为独立自研编写，未从上述上游项目逐文件复制源代码**。

尽管如此，出于学术与工程伦理透明原则，uRoot 在方法层面吸收了以下两个项目的工作流思想并在此明确致谢、保留其版权声明与 MIT 许可文本。若未来任何贡献者将上游源代码直接复制或实质性翻译移植到本仓库中，必须保留对应文件原有的版权头，并在本文件中登记「直接移植文件路径」。

## 2. 上游项目版权声明

### 2.1 sliday/genealogy-research

- 上游仓库：`sliday/genealogy-research`（GitHub）
- 吸收的方法：文献扫描哈希、接触表、证据裁剪、检索日志与证据级 PDF 构建的研究工作流思想。
- 许可证：MIT License
- 版权行保留：

```text
Copyright (c) 2026 Stas Kulesh
```

### 2.2 mattprusak/autoresearch-genealogy

- 上游仓库：`mattprusak/autoresearch-genealogy`（GitHub）
- 吸收的方法：多角色自治研究循环、任务状态外化、断点恢复与评测驱动迭代的编排思想。
- 许可证：MIT License
- 版权行保留（本仓库根目录 `LICENSE` 同样包含此版权行）：

```text
Copyright (c) 2026 Matt Prusak
```

## 3. MIT License 标准许可文本

以下许可文本同时适用于上述 MIT 许可参考项目的声明要求（在适用于各自版权声明的前提下）：

```text
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 4. 第三方 Python 运行依赖说明

uRoot Research Engine 运行时使用以下 Python 库（均为各库各自开源许可证的独立软件包，通过标准包管理器安装，不内嵌其源码副本）：

- **PyYAML**（MIT License）：读写 Case `case.yaml`、任务 `manifest.yaml` 与角色 YAML 定义；
- **Pillow（PIL）**（HPND / MIT-CMU License）：证据图像哈希计算辅助、接触表拼接、证据裁剪以及多页 PDF 位图编码输出；
- **pytest**（MIT License，仅测试环境）：运行自动化测试与 golden 重放测试；
- Python 标准库组件（PSF License）：`concurrent.futures`、`csv`、`hashlib`、`json`、`re`、`pathlib` 等。

以上第三方库的具体许可证全文可在各自官方发行包中查阅；uRoot 仓库自身继续按根 `LICENSE` 的 MIT 条款发布。
