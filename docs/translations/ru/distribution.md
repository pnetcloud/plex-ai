# Варианты поставки

[English](../../distribution.md) · [Русский](distribution.md) · [Deutsch](../de/distribution.md) · [简体中文](../zh-CN/distribution.md)

Выберите один способ установки для клиента. Нужен Python 3.11+. Если BMad не установлен, начните с PNet.

| Package | Применение |
|---|---|
| [CLI](installation.md) | Интерактивная установка, общие плагины, роли проекта и обновления. |
| `plex-skill-*.zip` | Для Codex распакуйте всю папку plex в .agents/skills/ и попросите Plex показать план настройки. |
| `plex-{codex,claude,antigravity}-*.zip` | В каждом архиве один плагин. Сохраните скрытые манифесты. После установки настройте роли через plex-setup. |

Сверьте выбранный файл с SHA256SUMS того же выпуска. В исходной папке skills/plex нет каталога команд. После настройки откройте новый чат. Если изменились унаследованные настройки клиента, обновите роли в целевой среде.

[GitHub releases](https://github.com/pnetcloud/plex-ai/releases) · [ZIP · v0.27.3](releases/v0.27.3.md) · [Build](../../../plugins/README.md)

[← Руководства](index.md) · [Сравнение подходов](comparison.md)
