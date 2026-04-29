# SmartCode-Refactor-Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

> AI 驱动的代码质量闭环治理引擎：从深层审查到自动重构，让代码质量提升形成可持续、可追踪、可演进的自动化流程。

## Introduction

`SmartCode-Refactor-Agent` 是一个面向现代研发团队的智能代码治理框架，通过双 Agent 协作模式，将“发现问题”与“修复问题”整合为一条可编排、可流式观测的工程化管道。  
它不仅关注风格层面的 lint 问题，更聚焦于逻辑正确性、可维护性、安全性与性能的系统性优化。

## Core Features

### 1) Deep Logic Review

- 超越传统 Lint：识别潜在逻辑漏洞、异常处理缺陷与可维护性风险
- 结构化输出：统一生成 JSON 审查报告（`issue_type`, `severity`, `location`, `reason`, `suggestion`）
- 可扩展推理：支持接入 LLM 审查策略，实现可演进的高质量审查链路

### 2) Auto-Optimization

- 基于审查报告自动生成 Patch（Unified Diff）
- 优先遵循最小可审计变更原则，降低回归风险
- 融合 SOLID 设计思想，提升模块内聚性与可扩展性

### 3) Context Awareness

- 能够读取路径级输入或 Git Diff 输入
- 支持面向项目上下文的分析与重构建议生成
- 面向真实工程依赖关系进行策略化优化（可与 RAG 检索模块继续扩展）

## Architecture Diagram

```mermaid
flowchart LR
    A[Code Input<br/>Local Path or Git Diff] --> B[Engine Pipeline]
    B --> C[Reviewer Agent]
    C --> D[JSON Review Report]
    D --> E[Refactor Agent]
    F[Best Practices Prompts<br/>RAG-style Grounding] --> E
    E --> G[Optimized Unified Diff Patch]
    G --> H[CLI Output / CI Integration]
```

## Quick Start

### 1) 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) 配置 API Key

```bash
cp .env.example .env  # Windows 可手动复制
```

编辑 `.env`：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
LOG_LEVEL=INFO
MAX_TOKENS=4096
```

### 3) 运行示例

基于 Git Diff 输入：

```bash
python main.py --diff "diff --git a/a.py b/a.py"
```

基于本地路径输入：

```bash
python main.py --path ./src
```

启用流式阶段输出：

```bash
python main.py --diff "diff --git a/a.py b/a.py" --stream
```

## Performance Showcase

下表示例展示了一个复杂函数在优化前后的典型复杂度收益：

| Scenario | Before | After | Gain |
|---|---|---|---|
| Nested scan + repeated lookup | `O(n^2)` | `O(n log n)` | 显著降低大规模输入下的执行开销 |
| Branch-heavy logic | 高认知复杂度 | 低认知复杂度 | 可维护性与可测试性提升 |
| Error handling | 分散且不一致 | 统一策略化处理 | 稳定性与可观测性提升 |

## Why It Matters

- 对研发团队：减少低价值人工 Review 负担，提升代码审查吞吐
- 对项目质量：将“发现问题”转化为“自动修复候选”，形成闭环
- 对工程治理：可嵌入 CI/CD，实现持续化、标准化的代码质量护栏

## Project Structure

```text
src/
  agent/      # Reviewer / Refactor / Engine
  prompts/    # System and best-practice prompt templates
  utils/      # Diff parser and token utilities
tests/        # Unit tests
examples/     # Before/after examples
```

## Roadmap

- 更强的文件级/块级 Diff 语义解析
- 更细粒度的 RAG 检索（规则库、历史 PR、代码规范）
- GitHub PR 自动评论与建议修复联动
- 多语言代码审查与跨仓库治理

## Contributing

欢迎提交 Issue 与 PR，一起完善智能化代码治理生态。

## License

MIT License
