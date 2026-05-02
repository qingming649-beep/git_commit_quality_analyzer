# Git Commit Quality Analyzer

一个用于分析 Git 提交质量的工具，帮助团队维护良好的提交规范。

## 功能特性

- **提交统计**：统计每位作者的提交次数、平均提交说明长度、修改文件数
- **高频提交检测**：识别一天内频繁提交（默认 >= 5 次）的情况
- **质量检测**：
  - 检查提交信息是否过短（默认 < 10 字符）
  - 检测过于随意的提交信息，如 "fix"、"update"、"temp"、"wip" 等

## 输出文件

- `commit_quality_report.md`：详细的 Markdown 格式报告
- `author_stats.csv`：作者统计数据，方便导入 Excel 分析

## 快速开始

### 基本用法

```bash
# 分析当前目录的 Git 仓库
python main.py

# 指定仓库路径和输出目录
python main.py --path /path/to/repo --output /path/to/output

# 分析最近一个月的提交
python main.py --since "1 month ago"

# 自定义规则
python main.py --min-subject-length 15 --high-freq-threshold 3

# CI 模式（检测到违规时返回非零退出码）
python main.py --ci
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-p, --path` | Git 仓库路径 | 当前目录 |
| `-s, --since` | 时间范围，如 "2024-01-01" 或 "1 week ago" | 无限制 |
| `-o, --output` | 报告输出目录 | 当前目录 |
| `--min-subject-length` | 提交信息最小长度 | 10 |
| `--high-freq-threshold` | 单日高频提交阈值 | 5 |
| `--ci` | CI 模式，有违规时返回非零退出码 | 关闭 |
| `-v, --verbose` | 详细输出 | 关闭 |

## 模块架构

```
git_commit_quality_analyzer/
├── main.py              # 主程序入口
├── config.py            # 配置文件（规则、输出文件名）
├── git_reader.py        # Git 提交记录读取模块
├── rule_detector.py     # 质量规则检测模块
├── statistics.py        # 统计分析模块
├── report_generator.py  # 报告生成模块
├── unit_tests.py        # 单元测试（无需 Git）
├── test_analyzer.py     # 集成测试（需要 Git）
└── README.md            # 本文档
```

### 模块职责

| 模块 | 职责 |
|------|------|
| `git_reader` | 调用 Git 命令读取提交历史，解析为结构化数据 |
| `rule_detector` | 应用质量规则检测违规提交（短信息、随意关键词） |
| `statistics` | 统计每位作者的各项指标，识别高频提交 |
| `report_generator` | 生成 Markdown 报告和 CSV 统计文件 |

## 测试说明

本项目包含两种测试：**单元测试** 和 **集成测试**，它们有不同的目的和要求。

### 单元测试 (`unit_tests.py`)

**无需 Git 环境**，使用 Mock 数据测试各核心模块的逻辑。

**测试内容：**
- `RuleDetector`：规则检测逻辑（短提交、关键词匹配）
- `StatisticsAnalyzer`：统计计算（平均长度、违规率）
- `ReportGenerator`：报告生成（Markdown、CSV 格式）
- CI 模式概念验证

**运行方式：**
```bash
python unit_tests.py
```

**适用场景：**
- 快速验证代码逻辑
- CI 环境中没有 Git 时
- 开发过程中的频繁测试

### 集成测试 (`test_analyzer.py`)

**需要 Git 环境**，创建真实的临时 Git 仓库，验证**完整端到端流程**。

**⚠️ 重要提示：**
> **没有 Git 环境的情况下，无法验证端到端主流程是否正确。**
>
> 单元测试（`unit_tests.py`）只能验证各模块的**独立逻辑**，
> 无法证明：
> - `git_reader` 能正确读取真实 Git 仓库的提交记录
> - 所有模块能正确协同工作
> - 最终生成的报告数据准确无误

**测试流程：**
1. 检测 Git 是否可用
2. 临时初始化一个 Git 仓库
3. 创建包含各种场景的提交记录：
   - **Alice**: 5 次提交（3 次好的，2 次违规）
   - **Bob**: 8 次提交（2 次好的，6 次违规，其中 1 天内 6 次高频提交）
4. 运行 `main.py` 分析
5. **详细验证** `author_stats.csv`：
   - Alice: 5 次提交，4 次违规
   - Bob: 8 次提交，10 次违规
6. 验证 `commit_quality_report.md` 存在且包含关键信息
7. 清理临时文件

**运行方式：**
```bash
python test_analyzer.py
```

**如果没有 Git：**
测试会优雅跳过，并给出清晰的提示：
```
======================================================================
SKIPPED: Git executable not found in PATH
======================================================================

IMPORTANT: Without Git, we CANNOT verify the end-to-end flow.
The unit tests (unit_tests.py) only verify individual module logic,
not the actual integration with real git repositories.

To run this integration test:
  1. Install Git from https://git-scm.com/downloads
  2. Add Git to your system PATH
  3. Restart your terminal/IDE

For quick validation WITHOUT Git (module logic only):
  python main.py --help
  python unit_tests.py
```

**有 Git 环境下的预期测试输出：**

当你的环境安装了 Git 并运行 `python test_analyzer.py` 时，会看到完整的端到端测试流程：

```
======================================================================
Git Commit Quality Analyzer - Integration Test
======================================================================

This test verifies the COMPLETE end-to-end flow:
  git repo -> read commits -> analyze -> generate reports

What this test will verify:
  - Alice: 5 commits, 4 violations
  - Bob: 8 commits, 10 violations, high frequency on one day
  - Both CSV and Markdown reports are generated with correct data

[PASS] Git is available - will run full integration test

Working directory: C:\Users\...\Temp\git_qa_test_...

  [1/4] Initializing git repository...

  [2/4] Creating commits by Alice (mixed quality)...

    [OK] Commit 1: 'Initial commit with project structure...' (GOOD)
    [OK] Commit 2: 'Add user authentication module...' (GOOD)
    [OK] Commit 3: 'fix' (BAD - too short + vague keyword)
    [OK] Commit 4: 'Implement email verification system...' (GOOD)
    [OK] Commit 5: 'temp' (BAD - too short + vague keyword)

  [3/4] Creating commits by Bob (mostly poor quality)...

    [OK] HF Commit 1: 'update' (BAD - too short + vague keyword)
    [OK] HF Commit 2: 'fix' (BAD - too short + vague keyword)
    [OK] HF Commit 3: 'add' (BAD - too short)
    [OK] HF Commit 4: 'wip' (BAD - too short + vague keyword)
    [OK] HF Commit 5: 'temp' (BAD - too short + vague keyword)
    [OK] HF Commit 6: 'Add proper API endpoint...' (GOOD)
    [OK] Commit 7: 'Short' (BAD - too short)
    [OK] Commit 8: 'Add comprehensive unit tests...' (GOOD)

  [4/4] Verifying test repository...

    Commits in test repo:
      ... (list of all 13 commits)

  Expected:
    - Alice: 5 commits, 4 violations
    - Bob: 8 commits, 10 violations

======================================================================
Running Analyzer
======================================================================

  Running: python main.py --path ... --output ... --verbose

  [STDOUT]
  ... (analyzer output)

======================================================================
Verifying Results
======================================================================

  [Verifying Output]

  [PASS] Markdown report exists: ...\commit_quality_report.md
    [PASS] Report header
    [PASS] Alice mentioned
    [PASS] Bob mentioned
    [PASS] Violation section
    [PASS] Keyword 'fix' detected

  [PASS] CSV report exists: ...\author_stats.csv

    Parsed 2 authors from CSV

    [Verifying Alice Developer]
      [PASS] Commit Count: 5
      [PASS] Violation Count: 4
      [INFO] Average Subject Length: 35.2
      [INFO] Violation Rate: 80.00%

    [Verifying Bob Tester]
      [PASS] Commit Count: 8
      [PASS] Violation Count: 10
      [INFO] Average Subject Length: 14.6
      [INFO] Violation Rate: 125.00%
      [INFO] Bob has >= 5 commits on at least one day (high frequency)

======================================================================
Test Summary
======================================================================

[SUCCESS] End-to-end Integration Test PASSED!

The analyzer correctly:
  - Read commits from a REAL git repository
  - Detected short/vague commit messages
  - Identified high-frequency commits (Bob has 6+ commits in one day)
  - Generated commit_quality_report.md
  - Generated author_stats.csv with CORRECT values for:
      * Alice: 5 commits, 4 violations
      * Bob: 8 commits, 10 violations
```

**预期数据核对表：**

| 作者 | Commit Count (提交次数) | Violation Count (违规检测数) | 说明 |
|------|--------------------------|-------------------------------|------|
| **Alice** | 5 | 4 | 2 次违规提交，每次产生 2 个检测（短 + 关键词）|
| **Bob** | 8 | 10 | 6 次违规提交，产生 10 个检测 |

**Bob 的 8 次提交明细：**
1. `update` → 短(<10) + bad_keyword → **2 个检测**
2. `fix` → 短(<10) + bad_keyword → **2 个检测**
3. `add` → 短(<10) → **1 个检测** (add 已从 bad_keywords 移除)
4. `wip` → 短(<10) + bad_keyword → **2 个检测**
5. `temp` → 短(<10) + bad_keyword → **2 个检测**
6. `Add proper API endpoint...` → GOOD → 0 个检测
7. `Short` → 短(<10) → **1 个检测**
8. `Add comprehensive unit tests...` → GOOD → 0 个检测

**合计：8 次提交，10 个违规检测**

### 测试对比表

| 特性 | 单元测试 | 集成测试 |
|------|----------|----------|
| 需要 Git | ❌ 否 | ✅ 是 |
| 测试速度 | 快 | 较慢 |
| 真实 Git 操作 | 模拟 | 真实 |
| 完整流程验证 | 部分 | 端到端 |
| 输出文件验证 | 内存验证 | 实际文件 |
| 适用环境 | 任何 Python 环境 | 需要 Git 的环境 |

**建议：**
- 开发时：运行 `unit_tests.py` 快速验证
- 提交前：运行 `test_analyzer.py` 确保完整流程正确
- CI 环境：优先运行 `unit_tests.py`，有 Git 时再运行 `test_analyzer.py`

## 配置说明

编辑 `config.py` 自定义检测规则：

```python
RULES = {
    "min_subject_length": 10,           # 提交信息最小长度
    "bad_keywords": [                    # 随意关键词列表
        "fix", "update", "temp", "tmp", 
        "test", "wip", "commit", "done", "todo"
    ],
    "bad_keyword_max_length": 25,        # 关键词开头的短提交阈值
    "high_frequency_threshold": 5,        # 单日高频提交阈值
}
```

## 许可

MIT License
