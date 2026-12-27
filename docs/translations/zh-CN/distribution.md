# 安装包

[English](../../distribution.md) · [Русский](../ru/distribution.md) · [Deutsch](../de/distribution.md) · [简体中文](distribution.md)

每个客户端只选一种安装方式。需要 Python 3.11+。未安装 BMad 时从 PNet 开始。

| Package | 用途 |
|---|---|
| [CLI](installation.md) | 交互式安装、共享插件、项目角色和更新。 |
| `plex-skill-*.zip` | 在 Codex 中将整个 plex 文件夹解压到 .agents/skills/，请 Plex 预览配置。 |
| `plex-{codex,claude,antigravity}-*.zip` | 每个压缩包包含一个插件。保留隐藏清单，安装后通过 plex-setup 配置角色。 |

用同一版本的 SHA256SUMS 校验文件。源码目录 skills/plex 本身不含团队目录。配置后重新打开会话。如果继承的客户端设置变化，请在目标环境刷新角色。

[GitHub releases](https://github.com/pnetcloud/plex-ai/releases) · [ZIP · v0.27.2](releases/v0.27.2.md) · [Build](../../../plugins/README.md)

[← 指南](index.md) · [工作方式对比](comparison.md)
