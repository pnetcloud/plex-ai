# Выбор моделей

[English](../../model-strategy.md) · [Русский](model-strategy.md) · [Deutsch](../de/model-strategy.md) · [简体中文](../zh-CN/model-strategy.md)

Начните с Pro. Если код работает, но ревью пропускает граничные случаи, сначала поменяйте настройки ревьюера. Если решения неясны, уточните задачу до повышения уровня рассуждений. Проверяйте по одному изменению.

Это **профили конфигурации Plex**, независимые от тарифов провайдеров.
Для **оркестрации субагентов в OpenAI Codex** обе команды рекомендуют координатору **GPT-6.2 Sol** на Plus (low), Pro (medium) и Pro+ (high). На Ultra (low) и Ultra+ (medium) рекомендуем **GPT-6.3 Astra**. Эту же модель и уровень рассуждения получают Dev и DevOps на обоих профилях Ultra. Модель основного чата выбираете вы. Plex настраивает только субагентов.

В ячейках — **разработка → ревью кода** для встроенной команды `pnet`.

| Клиент / провайдер моделей | Basic | Plus | Pro | Pro+ | Ultra | Ultra+ |
|---|---|---|---|---|---|---|
| OpenAI Codex | Luna → Luna | Luna → Sol | Terra → Sol | Sol → Sol | Astra → Astra | Astra → Astra |
| Claude Code / Anthropic | Haiku → Haiku | Haiku → Sonnet | Haiku → Sonnet | Sonnet → Sonnet | Sonnet → Opus | Sonnet → Opus |
| Antigravity / Google Gemini | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` | `inherit` → `inherit` |
| Antigravity / Anthropic | Sonnet low → Sonnet low | Sonnet low → Sonnet medium | Sonnet low → Sonnet high | Sonnet medium → Sonnet high | Sonnet medium → Opus medium | Sonnet high → Opus high |

В Google Antigravity выберите рекомендованную модель в главном чате, чтобы её унаследовал Dev: Gemini 4 Hydrogen (Basic–Pro), Carbon (Pro+) или Neon (Ultra/Ultra+). Для Carbon и Neon нужен соответствующий доступ Google.

- **Basic:** одна базовая модель для ролей `pnet`. **Plus:** разделение моделей реализации и ревью, где это задано профилем.
- **Pro:** разработка в Codex на Terra; больше рассуждений для отдельных ролей других клиентов. **Pro+:** разработка и ревью на Sol/Sonnet. **Ultra:** подключаются специалисты Astra/Opus. **Ultra+:** повышается reasoning.
- **BMad:** те же пары разработки и ревью, но уже в Basic ревью выполняет Sol, Sonnet, `inherit` или Sonnet medium соответственно. Планирование, архитектура и остальные роли имеют свои настройки.
- **Inherit:** настройки клиента/сессии. В профилях Gemini значение `inherit` не закрепляет модель Gemini Pro.

Идентификаторы в конфигурации: Luna = `gpt-6-luna`, Terra = `gpt-6.1-terra`, Sol (GPT-6.2 Sol) = `gpt-6.2-sol`, Astra (GPT-6.3 Astra) = `gpt-6.3-astra`.
Профили Claude Code закрепляют Haiku 5.5, Sonnet 5.5 и Opus 5.5. Используйте Claude Code 2.1.293 или новее с доступом к этим моделям Anthropic. Если у провайдера другие ID, задайте переопределение модели в проекте или выберите inherit.

Профили Anthropic в Antigravity используют `claude-sonnet-5-5-{low,medium,high}` и `claude-opus-5-5-{low,medium,high}`.
Это поставляемые настройки, без гарантии доступности моделей или экономии. Установщик показывает итоговую конфигурацию с учётом переопределений проекта.

[Все роли pnet](../../../teams/pnet/profiles/) · [Все роли BMad](../../../teams/bmad/profiles/) · [Настройка профилей](configuration.md)

Сравнивайте стоимость принятой задачи с учётом неудачных попыток. Считайте кешированный и обычный ввод и вывод по ставкам реальных моделей. Меньший объём токенов сам по себе не доказывает экономию.

[← Руководства](index.md) · [Примеры задач](examples.md)
