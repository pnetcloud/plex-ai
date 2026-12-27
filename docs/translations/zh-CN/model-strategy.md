# 模型选择

[English](../../model-strategy.md) · [Русский](../ru/model-strategy.md) · [Deutsch](../de/model-strategy.md) · [简体中文](model-strategy.md)

从 Pro 开始。如果实现正确但审查遗漏边界情况，先调整审查者。决策不明确时，先完善任务再提高推理强度。每次只改变一个变量。

这些是 **Plex 配置档**，与提供商的订阅套餐无关。
在 **OpenAI Codex 多智能体编排**中，两个团队均推荐协调器在 Plus（low）、Pro（medium）和 Pro+（high）上使用 **GPT-6.2 Sol**。Ultra（low）和 Ultra+（medium）推荐使用 **GPT-6.3 Astra**，Dev 和 DevOps 也采用相同的模型和推理强度。请自行选择主对话模型。Plex 仅配置子智能体。

每个单元格表示内置 `pnet` 团队的 **开发 → 代码审查**。

| 客户端 / 模型提供商 | Basic | Plus | Pro | Pro+ | Ultra | Ultra+ |
|---|---|---|---|---|---|---|
| OpenAI Codex | Luna → Luna | Luna → Sol | Terra → Sol | Sol → Sol | Astra → Astra | Astra → Astra |
| Claude Code / Anthropic | Haiku → Haiku | Haiku → Sonnet | Haiku → Sonnet | Sonnet → Sonnet | Sonnet → Opus | Sonnet → Opus |
| Antigravity / Google Gemini | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` |
| Antigravity / Anthropic | Sonnet low → Sonnet low | Sonnet low → Sonnet medium | Sonnet low → Sonnet high | Sonnet medium → Sonnet high | Sonnet medium → Opus medium | Sonnet high → Opus high |

在 Google Antigravity 的主会话中选择推荐模型，开发角色会继承该模型：Gemini 4 Hydrogen（Basic–Pro）、Carbon（Pro+）或 Neon（Ultra/Ultra+）。Carbon 和 Neon 需要相应的 Google 访问权限。

- **Basic：** `pnet` 各角色使用同一基础模型。**Plus：** 在配置支持时，为实现和审查分配不同模型。
- **Pro：** Codex 开发使用 Terra，其他客户端提高部分角色的推理级别。**Pro+：** Sol/Sonnet 负责开发与审查。**Ultra：** 引入 Astra/Opus 专家。**Ultra+：** 提高推理强度。
- **BMad：** 开发与审查的配对相同，但 Basic 已分别使用 Sol、Sonnet、`inherit` 或 Sonnet medium 进行审查。规划、架构等角色有各自的设置。
- **Inherit：** 使用客户端或会话默认值。Gemini 配置中的 `inherit` 并不固定为某个 Gemini Pro 模型。

配置中的标识符：Luna = `gpt-6-luna`，Terra = `gpt-6.1-terra`，Sol (GPT-6.2 Sol) = `gpt-6.2-sol`，Astra (GPT-6.3 Astra) = `gpt-6.3-astra`。
Claude Code 配置固定使用 Haiku 5.5、Sonnet 5.5 和 Opus 5.5。请使用 Claude Code 2.1.293 或更新版本。

Antigravity 的 Anthropic 配置使用 `claude-sonnet-5-5-{low,medium,high}` 和 `claude-opus-5-5-{low,medium,high}`。
这些是随项目提供的设置，不保证模型可用性或成本节省。安装器会显示包含项目覆盖项的有效配置。

[pnet 的全部角色设置](../../../teams/pnet/profiles/) · [BMad 的全部角色设置](../../../teams/bmad/profiles/) · [配置档设置](configuration.md)

比较每个验收成功任务的成本，并计入失败尝试。按实际模型费率分别计算缓存输入、非缓存输入和输出。令牌减少不一定意味着成本下降。

[← 指南](index.md) · [任务示例](examples.md)
