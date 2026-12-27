# 安装

[English](../../installation.md) · [Русский](../ru/installation.md) · [Deutsch](../de/installation.md) · [简体中文](installation.md)

## 自动迁移插件

为每个已安装的客户端运行 `plex update`，然后开启新会话。安装程序会先安装并验证共享插件 `plex`，再移除旧的 `pnet-plex` 注册。团队设置和自定义配置均会保留。

Codex 继续使用 `$plex` 和 `$plex-setup`。Claude Code 改用 `/plex:plex` 和 `/plex:plex-setup`。Antigravity 中的插件名称为 `plex`。

共享插件更新适用于该客户端配置下的所有项目。请分别更新每个项目的角色。Codex 的 `--dev` 模式会迁移受管理的本地配置块。`--dev` 和 `--roles-only` 模式会保留共享插件。

## 安装

在项目目录运行。需要 Git、curl、客户端 CLI，以及 uv 或 Python 3.11+。

**普通安装**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash
```

**开发模式 · Codex**

```sh
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/install.sh | bash -s -- --dev --client codex
```

选择客户端、范围、团队和模型配置，确认计划。推荐 **Project** 范围。安装后打开新的客户端会话。

安装和刷新时，最后的 **Apply this plan?** 默认选择 **Yes**。选择 **No** 可取消。归档其他代理及卸载仍需要单独确认。

模型配置档用于子智能体。请在主对话中选择根协调者的模型；安装计划会显示建议。
参见[主对话与团队](product.md#主对话与团队)。

安装器注册共享 Plex 插件并应用所选团队。插件提供技能；团队配置提供原生角色和托管指令块。开发模式使用本地技能链接。

[对话请求示例](README.md#对话示例)。

## 技能短名称 · Codex

标准安装通过符号链接提供 `$plex` 和 `$plex-setup`，指向共享 Plex 工作副本；插件保持启用。项目范围使用 `.agents/skills/`，用户范围使用 `$CODEX_HOME/skills/`（默认 `~/.codex/skills/`）。不复制技能内容，请保留源工作副本。

现有安装刷新一次配置后，打开新的 Codex 会话即可使用。其他技能会被保留并报告冲突。`--roles-only` 保留已有链接，但不会为新安装添加链接。带插件前缀的调用仍可使用。

## 其他 Codex 代理

Plex 自有任务只使用已检查的活动团队中准确的 `plex-<role>` 名称。其他已安装或内置代理不属于该团队；工作流内部执行者遵循该工作流的约定。

安装器列出所选范围内的其他 `.toml` 代理，提供**保留**（默认）或**移至备份**。这些代理对客户端仍可用，可能影响角色选择。可处理的文件移至 `.plex/backups/<timestamp>/codex/other-agents/`，需要时可从中手动恢复。其他范围、符号链接及在 `config.toml` 中显式注册的文件会被保留。被修改的托管角色仍会报告冲突。

Codex 原生角色选择还需要受信任的项目配置和新会话。安装器通过备份及归属检查管理所需的角色选择参数，并保留冲突的个人值。参见[配置](configuration.md)。

如果没有显式的原生容量限制，安装器会根据 `max(16, max_agents)` 保存 Codex 子线程限制。预览、应用和状态会分别显示未完成的 Plex 任务与最多可打开的子代理线程数；主线程不计入。会话激活状态在 Codex 中得到验证前始终未知。安装器不会重启 Codex。

如果无法确定配置档或祖先配置层是否适用，即使 `max_agents` 变化，现有未修改
的 Plex 托管容量块及其回执也保持原样。只有确认显式继承限制适用，或存在相同
的本地旧别名时，Plex 才会移除自己的键。

无人值守清理需明确使用 `--archive-other-agents --client codex`；仅使用 `--yes` 会保留其他代理。`--dry-run` 不移动文件。

## 常用命令

若没有可选的 `plex` 命令（例如首次开发模式安装后），下文用 `~/.local/share/plex-ai/setup.sh` 代替 `plex`。

| 任务 | 命令 |
|---|---|
| 配置或刷新项目 | `plex` |
| 检查配置 | `plex status` |
| 下载新版本并打开安装器 | `plex update` |
| 预览安装，不写入 | `plex --dry-run --client codex --project .` |
| 预览卸载 | `plex uninstall --dry-run` |
| 卸载项目团队 | `plex uninstall` |
| JSON 状态 | `plex status --json` |
| JSON 卸载计划 | `plex uninstall --dry-run --json` |

已有团队时：

| 参数 | 用途 |
|---|---|
| **Update only** | 保留设置并刷新托管文件。 |
| **Reconfigure** | 使用已保存值重新打开菜单。 |

显式 CLI 选项仍生效。`plex` 使用当前工作副本；`plex update` 下载更新的已发布版本，包括预览版。

下载前显示当前源码版本及所选目标，例如 `Plex update: v0.17.0 → v0.17.1`。预览显示相同的版本变化；无法读取当前版本时显示 `unknown`。

## 开发模式

- 仅支持 Codex 和 **project** 范围。两个 Plex 技能目录链接到源码副本，请保留该副本。
- 项目禁用共享插件，托管指令区块选择本地 Plex 技能。Codex 必须信任项目。云端插件及其他同名技能不受影响。
- 技能修改通过链接可见。角色、模型配置和工作流目录修改需要刷新安装并新建会话。开发模式保留至指定 `--no-dev`。

| 任务 | 命令 |
|---|---|
| 链接工作副本 | `./setup.sh --dev --client codex --project /path/to/project` |
| 恢复共享插件 | `./setup.sh --no-dev --client codex --project /path/to/project` |

## BMad

安装需要 uv。Claude Code 和 Antigravity 还需要 Node.js 和 npm。

| 任务 | 命令 |
|---|---|
| 安装官方插件并初始化项目 | `plex --team bmad --client codex --install-bmad` |
| 使用已安装技能初始化 | `plex --team bmad --client codex --init-bmad` |

Codex 使用官方插件 `bmad-core-tools` 和 `bmad-method`。Claude Code 和 Antigravity 从 BMad 7.2.1 目录安装缺失的技能，保留现有有效技能。

依赖由当前用户的项目共享，初始化只作用于当前项目。取消或后续失败不会撤销这两项操作。添加 `--project . --yes` 即可接受默认值。

Setup 还会在所选安装范围内自动将有效的协调器状态从 JSON 迁移为 Markdown，使用
现有备份与回滚机制，无需额外确认。`plex status` 显示实际存储格式；有冲突或无效的
状态文件保持原样并给出警告。

安装计划会列出检查点文件名、备份位置和本地 Git 忽略文件。如果预览后迁移输入发生变化，请重新运行安装程序。

## 卸载

旧版预设只能选择对应角色随包提供的技能。卸载时，Plex 会根据已安装的模板核对角色文件和受管指令块。如有差异，请先检查文件和安装版本再刷新。

**项目团队** · 在项目目录运行：

```sh
plex uninstall --dry-run
plex uninstall
```

移除未修改的托管角色、Plex 指令块和所属技能链接及开发模式覆盖配置。块外的项目指令保留。托管文件被修改时会停止移除，等待检查。

**用户级团队** · 选择安装全局角色的客户端：

```sh
plex uninstall --scope user --client codex
```

**共享插件** · 仅在其他项目不再需要时移除。运行对应客户端的命令：

| 客户端 | 命令 |
|---|---|
| Codex | `codex plugin remove plex@plex` |
| Claude Code | `claude plugin uninstall plex@plex --scope user` |
| Antigravity | `agy plugin uninstall plex` |

Codex 也可通过 `/plugins` 浏览器卸载插件。参见 [OpenAI 插件指南](https://learn.chatgpt.com/docs/plugins#remove-a-plugin)和 [Claude Code 命令参考](https://code.claude.com/docs/en/plugins/cli-reference#plugin-uninstall)。

移除团队会保留 `.plex` 中的偏好设置和备份、BMad 依赖/运行时、可选启动命令和源码副本。移除插件是独立的客户端操作，不会移除其他项目的团队。只要仍有项目或开发链接使用共享源码目录，就应保留它。

## 参数参考

省略的设置保留已有值。每个应用的 preset 均保存 `interaction`。模型配置、覆盖及路径见[配置](configuration.md)。

### 客户端与范围

| 参数 | 用途 |
|---|---|
| `--project PATH` | 现有项目目录。 |
| `--client CLIENT` | codex、claude 或 antigravity；可重复选择多个客户端。 |
| `--host CLIENT` | 单客户端兼容别名，允许厂商专用模型配置。 |
| `--scope project / user` | 角色/指令范围，默认 project；普通插件为用户共享。 |
| `--instructions / --no-instructions` | 管理 Plex 指令区块，或跳过。 |

### 团队与模型

| 参数 | 用途 |
|---|---|
| `--team pnet / bmad` | 角色集合，新安装默认 pnet。 |
| `--model-profile PROFILE` | inherit、basic、plus、pro、pro-plus、ultra 或 ultra-plus。 |
| `--interaction MODE` | interactive、balanced（默认）或 auto。 |
| `--max-agents N` | 未完成 Plex 任务的正整数上限；Codex 原生线程容量会单独显示。 |

### 执行与输出

| 参数 | 用途 |
|---|---|
| `--dev / --no-dev` | 链接本地技能或退出开发模式，仅限 Codex/project。 |
| `--archive-other-agents` | Codex：明确授权将所选范围内其他可处理代理移至备份。 |
| `--allow-claude-read` | 允许读取 Plex 技能与团队目录，不授予 Bash 权限。 |
| `--roles-only` | 跳过 Plex 插件安装；显式 BMad 选项仍有效。 |
| `--command / --no-command` | 创建 ~/.local/bin/plex（默认）或跳过；开发模式不创建命令。 |
| `--install-command` | 仅安装命令，不替换其他命令，不能与 --dev 组合。 |
| `--dry-run` | 仅预览，不能与 --install-command 组合。 |
| `--yes` | 无提示执行；须指定客户端和项目路径（--scope user 可省略路径）。 |
| `--json` | status 或 uninstall 的 JSON 输出，包括卸载预览。 |
| `-h / --help` | 显示分组帮助和示例。 |

### BMad

| 参数 | 用途 |
|---|---|
| `--install-bmad` | 允许安装共享依赖并初始化项目。 |
| `--init-bmad` | 使用已安装的官方 setup 初始化 runtime。 |
| `--bmad-skill PATH` | 显式指定已安装的 BMad setup 技能目录。 |

### 源码选择 — update / GitHub 引导安装

| 参数 | 用途 |
|---|---|
| `--source-commit SHA` | 无人值守安装或更新时，请指定完整的 GitHub 提交 SHA。先运行 `plex update --dry-run` 核对。交互模式会在下载前请求确认。`--yes` 仅用于确认配置。 |
| `--release TAG` | 使用发布标签，例如 v0.5.11。 |
| `--development` | 使用 main，不启用 --dev。 |
| `--checkout PATH` | 仅用于 GitHub 引导安装，默认 ~/.local/share/plex-ai。 |

引导安装在 `~/.local/share/plex-ai` 保存共享副本，请保留。引导安装/update 的 `--dry-run` 仅预览源码选择，其余安装选项转发给 setup。

## 文件保护与故障排查

- 卸载也会删除收据确认归 Plex 管理且未被修改的 Codex 路由设置；安装前已有的相同设置仍归用户所有。
- 卸载默认作用于项目。`--client codex` 限定客户端，`--scope user` 选择用户级角色，`--yes` 无提示确认卸载。
- 仅删除未修改的托管角色、指令区块和技能链接及开发模式覆盖配置。共享插件、源码、偏好及备份保留；托管文件被修改或格式未知时停止。
- 源码更新拒绝修改有本地更改、来源不同或使用符号链接的副本。插件管理器更改及已完成的客户端安装与角色回滚分离。
- `status` 优先检查项目，否则检查用户范围。它检查配置和插件发现，不证明实际模型路由。

| 如果… | 使用方式 |
|---|---|
| PATH 中没有 plex | 使用 ~/.local/bin/plex，或在源码目录运行 ./setup.sh。 |
| 命令属于另一个副本 | 使用显示的 setup.sh 路径，已有命令会保留。 |
| 技能或托管文件冲突 | 检查报告的文件，安装器不会覆盖。 |
| 现有插件覆盖阻止 --dev | 手动设置 enabled = false；退出时保留已有覆盖。 |

## 输出

颜色仅用于终端。`NO_COLOR=1` 或 `TERM=dumb` 选择纯文本和数字菜单；重定向输出为纯文本。使用 `--json` 时，stdout 不含样式或进度消息。
