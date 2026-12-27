<p align="center">
  <img src="../../assets/readme/hero-banner.png" width="800" alt="Plex AI by pNet，搭配深色矿物质感背景上的 Triad 标志">
</p>

# Plex AI

[English](../../../README.md) · [Русский](../ru/README.md) · [Deutsch](../de/README.md) · [简体中文](README.md)

**一个请求，多个智能体协同工作。**

Plex 是面向 OpenAI Codex、Claude Code 和 Google Antigravity 的开源**多智能体编排**工具。告诉主对话目标和验收方式，Plex 会选择专家、协调任务并报告验证结果。

[项目主页](https://pnet.cloud/projects/plex-ai) · [GitHub](https://github.com/pnetcloud/plex-ai)

[![Latest Release](https://img.shields.io/github/v/release/pnetcloud/plex-ai?display_name=tag&style=flat-square)](https://github.com/pnetcloud/plex-ai/releases/latest) [![CI](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/pnetcloud/plex-ai/actions/workflows/ci.yml) [![MIT License](https://img.shields.io/github/license/pnetcloud/plex-ai?style=flat-square)](https://github.com/pnetcloud/plex-ai/blob/main/LICENSE)

**[安装](#quickstart)** · **[工作原理](#how-it-works)** · **[对话控制](#use-in-chat)** · **[命令生成器](https://pnetcloud.github.io/plex-ai/)** · **[文档](index.md)** · **[版本](https://github.com/pnetcloud/plex-ai/releases/latest)** · **[报告问题](https://github.com/pnetcloud/plex-ai/issues)**

**状态：积极开发中；当前版本可供评估。** 各客户端的支持范围和验证覆盖度有所不同。

<a id="quickstart"></a>

## 快速开始

需要独立技能？[安装完整的便携包](distribution.md)。

在项目目录中运行。需要 Git、curl、所选客户端的 CLI，以及 uv 或 Python 3.11+：

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash
```

**开发模式 · Codex · 项目本地技能**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash -s -- --dev --client codex
```

选择客户端、范围、团队和模型配置档，然后确认计划。推荐 **Project** 范围。安装后打开新的客户端会话。

常规安装器会完成两部分配置：

- **共享插件** — 为客户端提供可复用的 `plex` 和 `plex-setup` 技能。
- **团队配置** — 在项目或用户范围创建原生智能体角色和托管指令块。

只安装插件并不会配置团队。开发模式在该项目中使用本地技能链接代替共享 Plex 插件。

[环境要求、BMad、开发模式及全部参数](installation.md)。

**Codex**

```text
$plex pro x2 auto 找出项目入口和测试命令。不要修改文件。
```

## 为什么选择 Plex？

- **[自主执行与审批](autonomy.md)** — 让团队处理常规修复，保留需要你授权的决定。
- **[上下文与记忆](context-management.md)** — 为每位专家指定目标、允许修改的文件和检查方式，把详细日志留在各自对话中。
- **[模型选择](model-strategy.md)** — 按角色选择模型和推理强度，同时保持主对话模型不变。
- **[任务分配](orchestration.md)** — 并行执行独立检查，复用同一版本已有的有效审查。
- **[验证结果](role-contracts.md)** — 实施前先明确验收标准，并要求提供实际结果和未完成的检查。

<details>
<summary>观看 35 秒演示 · Codex ×2</summary>

![Explorer + QA](../../assets/readme/plex-demo.gif)

</details>

<a id="use-in-chat"></a>

## 对话示例

新 Codex 项目默认使用 **Pro ×4 balanced**。客户端限制仍然有效。在对话中输入以下命令。

| Codex | 效果 |
|---|---|
| `$plex` | 在新对话中使用保存的默认值 |
| `$plex pro` / `$plex ultra` | 切换配置并恢复保存的并发上限 |
| `$plex ultra x8 auto` | 选择 Ultra、最多八个任务和 Auto |
| `$plex x2` | 将未完成任务限制为两个 |
| `$plex balanced` | 只更改交互模式 |
| `$plex status` | 比较已保存和当前设置 |
| `$plex reset` | 清除当前对话的覆盖设置 |
| `$plex default pro x4 auto` | 保存新默认值 |

**Claude Code** · `/plex:plex` · `/plex:plex-setup`

**Antigravity** · `Use Plex`

**Codex** · `$plex-setup` · [任务示例](examples.md)

<a id="how-it-works"></a>

## 工作方式

| 任务 | 团队 | 示例路径 |
|---|---|---|
| 已知缺陷 | PNet / BMad | Dev → 针对性测试 |
| 回归原因未知 | PNet | Explorer → Dev → QA |
| 验收标准不明确 | BMad | PM → PO → Dev |
| 新的服务边界 | BMad | Architect → Dev → Reviewer |
| 新的结账流程 | BMad | UX → Dev → 浏览器验证 |

[工作方式对比](comparison.md) · [任务示例](examples.md)

## 团队与模型

| 团队 | 用途 |
|---|---|
| **pnet** | 通用开发：PM、explorer、researcher、dev、reviewer、QA 和 DevOps；无需 BMad |
| **bmad** | 已安装的 BMad 角色和工作流，以及原生 DevOps；安装器提供所选依赖安装和项目初始化 |

**Inherit、Basic、Plus、Pro、Pro+、Ultra、Ultra+** 配置子智能体。主对话模型由你选择；安装器显示所选配置档的建议。参见[配置](configuration.md)。

### 智能体编排模式

| 模式 | 团队如何与你协作 |
|---|---|
| **Interactive** | 共同澄清需求和重要决策 |
| **Balanced** · 默认 | 自行处理常规选择；对尚未解决的重要决策和必要确认进行询问 |
| **Auto** | 无需等待回答，执行已授权的工作；返回结果与阻碍因素 |

这些是 **Plex 配置档**，与提供商的订阅套餐无关。
在 **OpenAI Codex 多智能体编排**中，两个团队均推荐协调器在 Plus（low）、Pro（medium）和 Pro+（high）上使用 **GPT-6.2 Sol**。Ultra（low）和 Ultra+（medium）推荐使用 **GPT-6.3 Astra**，Dev 和 DevOps 也采用相同的模型和推理强度。请自行选择主对话模型。Plex 仅配置子智能体。

PNet 在 Codex Pro 下使用 **GPT-6.1 Terra** 开发，使用 **GPT-6.2 Sol** 审查。Claude Code 的配置组合使用 Haiku、Sonnet 和 Opus。Antigravity 可继承主对话的 Gemini 模型。

[模型选择](model-strategy.md)

## 终端命令

| 任务 | 命令 |
|---|---|
| 配置或刷新项目 | `plex` |
| 检查安装 | `plex status` |
| 下载更新并打开安装器 | `plex update` |
| 预览团队移除 | `plex uninstall --dry-run` |
| 移除当前项目团队 | `plex uninstall` |

若没有可选的 `plex` 命令，可使用 `~/.local/share/plex-ai/setup.sh`。**Update only** 保留设置；**Reconfigure** 打开配置菜单。

## 结果与局限

2026 年 10 月，同一表单任务的 15 次已完成试验均通过 12 项浏览器检查。中断的尝试单独记录。这些历史试验没有原生 Codex 对照组，不能证明 0.26.0 在质量或成本上的优势。

[指南](index.md) · [实测结果](testing.md) · [基准测试实验室](benchmark.md)

## 卸载

在项目目录运行 `plex uninstall`，移除未被修改的托管角色、Plex 指令块和所属技能链接；保留周围项目指令。偏好设置、备份和共享插件仍保留。

其他项目不再需要共享 **Codex 插件**时，可一并移除：

```sh
codex plugin remove plex@plex
```

其他客户端及用户级团队移除方式参见[卸载说明](installation.md#卸载)。

## 更多内容

- [报告问题](https://github.com/pnetcloud/plex-ai/issues).
- [文档](index.md) — 安装与使用详情。
- [参与贡献](../../../CONTRIBUTING.md).
- [关于 Plex](product.md) — 目标和原则。
- [兼容性](host-compatibility.md) — Codex 和部分 Antigravity 配置已有实际测试；原生 Claude Code 任务尚未验证。
- [测试与效率](testing.md) — 方法、token/成本测量和主观质量观察。
- [架构](architecture.md) — 配置与协调如何协作。

## 许可证

[MIT](../../../LICENSE)。智能体指令参考 [Awesome Codex Subagents](https://github.com/VoltAgent/awesome-codex-subagents) 适配；
详见[第三方声明](../../../THIRD_PARTY_NOTICES.md)。
