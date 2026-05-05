# 🔍 GitDiffLens

**[简体中文](#-项目介绍)** | **[繁體中文](#-項目介紹)** | **[English](#english)**

---

## 🎉 项目介绍

> **GitDiffLens** 是一款轻量级 Git 变更智能摘要与影响分析 CLI 工具。

每天面对大量的 Git Diff，你是否觉得难以快速理解变更的全貌？**GitDiffLens** 就是为了解决这个问题而生的。它能够：

- 🧠 **智能分类**：自动识别变更类型（新功能 / Bug修复 / 重构 / 文档等）
- ⚠️ **风险评估**：分析变更影响范围与风险等级（低 / 中 / 高 / 严重）
- 📊 **可视化统计**：生成直观的变更分布图表
- 📝 **多格式输出**：支持终端彩色、Markdown、JSON 三种输出格式
- 🚀 **零外部依赖**：纯 Python 标准库实现，开箱即用

### 💡 灵感来源

在 GitHub Trending 中，AI Agent 工具爆发式增长，但开发者日常最频繁的操作——阅读和理解 Git Diff——却缺乏一个轻量、智能的分析工具。GitDiffLens 参考了社区对代码审查自动化的需求，独立自研实现了完整的变更分析引擎。

### ✨ 自研差异化亮点

| 特性 | GitDiffLens | 其他同类工具 |
|------|------------|-------------|
| 外部依赖 | **零依赖** | 通常需要 Node.js / Rust |
| 变更分类 | **智能多维度分类** | 仅基础统计 |
| 风险评估 | **4级风险 + 敏感文件检测** | 无 |
| 输出格式 | **终端/Markdown/JSON** | 通常仅终端 |
| 安装方式 | **pip 一键安装** | 需编译或复杂配置 |

---

## ✨ 核心特性

- 🧠 **智能变更分类** — 自动识别 feat/fix/refactor/docs/style/perf/test/ci/chore/security 等类型
- ⚠️ **多维度风险评估** — 基于文件路径、变更大小、敏感内容、影响区域综合计算风险等级
- 🔒 **敏感文件检测** — 自动识别可能包含密钥、凭证、密码的高风险文件
- 📊 **ASCII 可视化图表** — 在终端中直观展示变更分布
- 🌈 **彩色终端输出** — 按风险等级、变更类型着色，一目了然
- 📝 **Markdown 格式输出** — 可直接粘贴到 PR 描述或代码审查评论中
- 📋 **JSON 结构化输出** — 完美适配 CI/CD 流水线集成
- 🔀 **支持管道输入** — 可从 stdin 接收 diff 数据
- 🏷️ **编程语言检测** — 自动识别 40+ 种编程语言
- 🎯 **变更范围分析** — 检测核心逻辑、API、数据模型、配置等影响区域
- 💡 **智能建议** — 根据分析结果生成可操作的建议
- 🚀 **零外部依赖** — 纯 Python 3.8+ 标准库实现

---

## 🚀 快速开始

### 📋 环境要求

- **Python** >= 3.8
- **Git** (用于分析仓库变更)

### 📦 安装

```bash
# 从 PyPI 安装（推荐）
pip install gitdifflens

# 或从源码安装
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
```

### 🎯 基本使用

```bash
# 分析未暂存的变更
gitdifflens

# 分析已暂存的变更
gitdifflens --staged

# 比较两个分支
gitdifflens main..feature

# 分析最近3次提交
gitdifflens HEAD~3..HEAD

# 输出为 Markdown 格式（适合粘贴到 PR）
gitdifflens --format markdown

# 输出为 JSON 格式（适合 CI/CD）
gitdifflens --format json

# 仅查看风险等级
gitdifflens --risk-only

# 仅查看文件列表
gitdifflens --files-only

# 从管道读取 diff
git diff main..feature | gitdifflens --stdin

# 快速统计
gitdifflens --stat
```

---

## 📖 详细使用指南

### 📊 输出格式

#### 终端模式（默认）

```bash
gitdifflens
```

输出包含完整的变更摘要面板，包括：
- 📊 概览统计（文件数、增删行数）
- 📁 变更类型分布
- 🏷️ 智能分类结果
- 💻 编程语言分布图
- ⚠️ 风险评估
- 📋 文件详细列表
- 📈 ASCII 变更分布图
- 💡 智能建议

#### Markdown 模式

```bash
gitdifflens --format markdown
```

生成 GitHub/GitLab 兼容的 Markdown 表格，可直接粘贴到 Pull Request 描述中。

#### JSON 模式

```bash
gitdifflens --format json
```

输出结构化 JSON 数据，包含完整的分析结果，适合 CI/CD 流水线集成。

### ⚠️ 风险等级说明

| 等级 | 标识 | 说明 |
|------|------|------|
| 🟢 LOW | 低风险 | 小幅修改，影响范围有限 |
| 🟡 MEDIUM | 中风险 | 中等规模修改，涉及部分关键区域 |
| 🟠 HIGH | 高风险 | 大幅修改，涉及核心逻辑或敏感文件 |
| 🔴 CRITICAL | 严重风险 | 重大变更，需要全面审查 |

### 🔧 高级用法

```bash
# 分析指定仓库
gitdifflens --path /path/to/repo

# 禁用彩色输出
gitdifflens --no-color

# 组合使用
gitdifflens main..develop --format json --no-color | jq '.impact.overall_risk'
```

---

## 💡 设计思路与迭代规划

### 🎯 设计理念

GitDiffLens 的核心理念是 **"让每一次代码变更都清晰可见"**。我们相信：

1. **零依赖是最高级的工程** — 不让用户为工具本身安装工具
2. **智能分析应无感知** — 运行即得结果，无需配置
3. **多格式适配多场景** — 终端、PR、CI/CD 一站式覆盖

### 🛠️ 技术选型

- **Python 标准库** — 零外部依赖，跨平台兼容
- **数据驱动架构** — Parser → Classifier → Analyzer → Formatter 清晰的管道模式
- **正则表达式引擎** — 高效的 diff 解析与模式匹配

### 📅 后续迭代计划

- [ ] 🔄 Git 历史趋势分析（跨多次提交的变更趋势）
- [ ] 🌐 Web 仪表盘模式（本地启动可视化界面）
- [ ] 🔗 GitHub App 集成（PR 自动评论）
- [ ] 📊 更多图表类型（饼图、趋势图）
- [ ] 🌍 更多语言版本的文档
- [ ] ⚡ 性能优化（大仓库支持）

---

## 📦 打包与部署

### 📥 从源码安装

```bash
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
```

### 🧪 运行测试

```bash
pip install pytest
python -m pytest tests/ -v
```

### 🐍 兼容环境

| 环境 | 版本 |
|------|------|
| Python | 3.8+ |
| 操作系统 | Linux / macOS / Windows |
| Git | 任意版本 |

---

## 🤝 贡献指南

欢迎贡献！请遵循以下规范：

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 编写代码和测试
4. 确保测试通过：`python -m pytest tests/ -v`
5. 使用 Angular 提交规范提交
6. 创建 Pull Request

详见 [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

## 繁體中文

## 🎉 項目介紹

> **GitDiffLens** 是一款輕量級 Git 變更智慧摘要與影響分析 CLI 工具。

每天面對大量的 Git Diff，你是否覺得難以快速理解變更的全貌？**GitDiffLens** 就是為了解決這個問題而生的。它能夠：

- 🧠 **智慧分類**：自動識別變更類型（新功能 / Bug修復 / 重構 / 文件等）
- ⚠️ **風險評估**：分析變更影響範圍與風險等級（低 / 中 / 高 / 嚴重）
- 📊 **視覺化統計**：生成直觀的變更分佈圖表
- 📝 **多格式輸出**：支援終端彩色、Markdown、JSON 三種輸出格式
- 🚀 **零外部依賴**：純 Python 標準庫實現，開箱即用

### 💡 靈感來源

在 GitHub Trending 中，AI Agent 工具爆發式增長，但開發者日常最頻繁的操作——閱讀和理解 Git Diff——卻缺乏一個輕量、智慧的分析工具。GitDiffLens 參考了社群對程式碼審查自動化的需求，獨立自研實現了完整的變更分析引擎。

### ✨ 自研差異化亮點

| 特性 | GitDiffLens | 其他同類工具 |
|------|------------|-------------|
| 外部依賴 | **零依賴** | 通常需要 Node.js / Rust |
| 變更分類 | **智慧多維度分類** | 僅基礎統計 |
| 風險評估 | **4級風險 + 敏感檔案偵測** | 無 |
| 輸出格式 | **終端/Markdown/JSON** | 通常僅終端 |
| 安裝方式 | **pip 一鍵安裝** | 需編譯或複雜配置 |

---

## ✨ 核心特性

- 🧠 **智慧變更分類** — 自動識別 feat/fix/refactor/docs/style/perf/test/ci/chore/security 等類型
- ⚠️ **多維度風險評估** — 基於檔案路徑、變更大小、敏感內容、影響區域綜合計算風險等級
- 🔒 **敏感檔案偵測** — 自動識別可能包含金鑰、憑證、密碼的高風險檔案
- 📊 **ASCII 視覺化圖表** — 在終端中直觀展示變更分佈
- 🌈 **彩色終端輸出** — 按風險等級、變更類型著色，一目了然
- 📝 **Markdown 格式輸出** — 可直接貼上到 PR 描述或程式碼審查評論中
- 📋 **JSON 結構化輸出** — 完美適配 CI/CD 流水線整合
- 🔀 **支援管道輸入** — 可從 stdin 接收 diff 資料
- 🏷️ **程式語言偵測** — 自動識別 40+ 種程式語言
- 🎯 **變更範圍分析** — 偵測核心邏輯、API、資料模型、配置等影響區域
- 💡 **智慧建議** — 根據分析結果生成可操作的建議
- 🚀 **零外部依賴** — 純 Python 3.8+ 標準庫實現

---

## 🚀 快速開始

### 📋 環境要求

- **Python** >= 3.8
- **Git**（用於分析倉庫變更）

### 📦 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install gitdifflens

# 或從原始碼安裝
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
```

### 🎯 基本使用

```bash
# 分析未暫存的變更
gitdifflens

# 分析已暫存的變更
gitdifflens --staged

# 比較兩個分支
gitdifflens main..feature

# 分析最近3次提交
gitdifflens HEAD~3..HEAD

# 輸出為 Markdown 格式
gitdifflens --format markdown

# 輸出為 JSON 格式
gitdifflens --format json
```

---

## 📖 詳細使用指南

### ⚠️ 風險等級說明

| 等級 | 標識 | 說明 |
|------|------|------|
| 🟢 LOW | 低風險 | 小幅修改，影響範圍有限 |
| 🟡 MEDIUM | 中風險 | 中等規模修改，涉及部分關鍵區域 |
| 🟠 HIGH | 高風險 | 大幅修改，涉及核心邏輯或敏感檔案 |
| 🔴 CRITICAL | 嚴重風險 | 重大變更，需要全面審查 |

### 🔧 進階用法

```bash
# 分析指定倉庫
gitdifflens --path /path/to/repo

# 從管道讀取 diff
git diff main..feature | gitdifflens --stdin

# 組合使用
gitdifflens main..develop --format json --no-color | jq '.impact.overall_risk'
```

---

## 💡 設計思路與迭代規劃

### 🎯 設計理念

GitDiffLens 的核心理念是 **「讓每一次程式碼變更都清晰可見」**。

### 📅 後續迭代計劃

- [ ] 🔄 Git 歷史趨勢分析
- [ ] 🌐 Web 儀表盤模式
- [ ] 🔗 GitHub App 整合
- [ ] 📊 更多圖表類型
- [ ] 🌍 更多語言版本的文件

---

## 📦 打包與部署

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .

# 執行測試
pip install pytest
python -m pytest tests/ -v
```

**相容環境**：Python 3.8+ | Linux / macOS / Windows

---

## 🤝 貢獻指南

歡迎貢獻！請遵循 Angular 提交規範，詳見 [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 開源協議

本項目基於 [MIT License](LICENSE) 開源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

## English

## 🎉 About

> **GitDiffLens** is a lightweight Git Diff intelligent summary and impact analysis CLI tool.

Struggling to quickly understand the full picture of your daily Git changes? **GitDiffLens** is built to solve exactly that. It provides:

- 🧠 **Smart Classification** — Auto-detects change types (feature / bugfix / refactor / docs, etc.)
- ⚠️ **Risk Assessment** — Analyzes change impact scope and risk levels (Low / Medium / High / Critical)
- 📊 **Visual Statistics** — Generates intuitive change distribution charts
- 📝 **Multi-Format Output** — Supports colorful terminal, Markdown, and JSON output
- 🚀 **Zero Dependencies** — Pure Python standard library, works out of the box

### 💡 Inspiration

While AI Agent tools are exploding on GitHub Trending, developers' most frequent daily operation — reading and understanding Git diffs — lacks a lightweight, intelligent analysis tool. GitDiffLens was independently developed to fill this gap, inspired by the community's need for automated code review.

### ✨ What Makes GitDiffLens Different

| Feature | GitDiffLens | Similar Tools |
|---------|------------|---------------|
| Dependencies | **Zero** | Usually requires Node.js / Rust |
| Change Classification | **Smart multi-dimensional** | Basic stats only |
| Risk Assessment | **4-level + sensitive file detection** | None |
| Output Formats | **Terminal / Markdown / JSON** | Terminal only |
| Installation | **pip install** | Compile or complex setup |

---

## ✨ Key Features

- 🧠 **Smart Change Classification** — Auto-detects feat/fix/refactor/docs/style/perf/test/ci/chore/security types
- ⚠️ **Multi-dimensional Risk Assessment** — Calculates risk based on file path, change size, sensitive content, and impact zones
- 🔒 **Sensitive File Detection** — Identifies files that may contain keys, credentials, or passwords
- 📊 **ASCII Visualization** — Intuitive change distribution charts in terminal
- 🌈 **Colorful Terminal Output** — Color-coded by risk level and change type
- 📝 **Markdown Output** — Ready to paste into PR descriptions or code review comments
- 📋 **JSON Output** — Perfect for CI/CD pipeline integration
- 🔀 **Pipe Support** — Accepts diff data from stdin
- 🏷️ **Language Detection** — Auto-detects 40+ programming languages
- 🎯 **Impact Zone Analysis** — Detects core logic, API, data model, config, and other impact areas
- 💡 **Smart Recommendations** — Generates actionable suggestions based on analysis
- 🚀 **Zero Dependencies** — Pure Python 3.8+ standard library

---

## 🚀 Quick Start

### 📋 Requirements

- **Python** >= 3.8
- **Git** (for analyzing repository changes)

### 📦 Installation

```bash
# Install from PyPI (recommended)
pip install gitdifflens

# Or install from source
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
```

### 🎯 Basic Usage

```bash
# Analyze unstaged changes
gitdifflens

# Analyze staged changes
gitdifflens --staged

# Compare two branches
gitdifflens main..feature

# Analyze last 3 commits
gitdifflens HEAD~3..HEAD

# Output as Markdown (for PR descriptions)
gitdifflens --format markdown

# Output as JSON (for CI/CD)
gitdifflens --format json

# Risk assessment only
gitdifflens --risk-only

# File list only
gitdifflens --files-only

# Read from pipe
git diff main..feature | gitdifflens --stdin

# Quick stats
gitdifflens --stat
```

---

## 📖 Detailed Guide

### 📊 Output Formats

#### Terminal Mode (default)

```bash
gitdifflens
```

Outputs a complete change summary panel including:
- 📊 Overview stats (file count, added/deleted lines)
- 📁 Change type distribution
- 🏷️ Smart classification results
- 💻 Language distribution chart
- ⚠️ Risk assessment
- 📋 Detailed file list
- 📈 ASCII change distribution chart
- 💡 Smart recommendations

#### Markdown Mode

```bash
gitdifflens --format markdown
```

Generates GitHub/GitLab compatible Markdown tables, ready to paste into Pull Request descriptions.

#### JSON Mode

```bash
gitdifflens --format json
```

Outputs structured JSON data with complete analysis results, ideal for CI/CD pipeline integration.

### ⚠️ Risk Levels

| Level | Icon | Description |
|-------|------|-------------|
| 🟢 LOW | Low Risk | Minor changes, limited impact scope |
| 🟡 MEDIUM | Medium Risk | Moderate changes, some critical areas affected |
| 🟠 HIGH | High Risk | Significant changes, core logic or sensitive files involved |
| 🔴 CRITICAL | Critical Risk | Major changes requiring thorough review |

### 🔧 Advanced Usage

```bash
# Analyze a specific repository
gitdifflens --path /path/to/repo

# Disable colored output
gitdifflens --no-color

# Pipeline integration
gitdifflens main..develop --format json --no-color | jq '.impact.overall_risk'
```

---

## 💡 Design Philosophy & Roadmap

### 🎯 Philosophy

GitDiffLens is built on the principle that **"every code change should be clearly visible."** We believe:

1. **Zero dependencies is the highest form of engineering** — Don't make users install tools for your tool
2. **Smart analysis should be invisible** — Run and get results, no configuration needed
3. **Multi-format adapts to multi-scenario** — Terminal, PR, CI/CD all covered

### 🛠️ Technical Choices

- **Python Standard Library** — Zero external dependencies, cross-platform compatible
- **Data-driven Architecture** — Parser → Classifier → Analyzer → Formatter pipeline
- **Regex Engine** — Efficient diff parsing and pattern matching

### 📅 Roadmap

- [ ] 🔄 Git history trend analysis (cross-commit change trends)
- [ ] 🌐 Web dashboard mode (local visualization UI)
- [ ] 🔗 GitHub App integration (auto PR comments)
- [ ] 📊 More chart types (pie charts, trend charts)
- [ ] 🌍 More language versions of documentation
- [ ] ⚡ Performance optimization (large repository support)

---

## 📦 Build & Deploy

### 📥 Install from Source

```bash
git clone https://github.com/gitstq/GitDiffLens.git
cd GitDiffLens
pip install -e .
```

### 🧪 Run Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

### 🐍 Compatible Environments

| Environment | Version |
|-------------|---------|
| Python | 3.8+ |
| OS | Linux / macOS / Windows |
| Git | Any version |

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Write code and tests
4. Ensure tests pass: `python -m pytest tests/ -v`
5. Commit with Angular convention
6. Create a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
