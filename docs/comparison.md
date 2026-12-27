# Choosing a workflow

[English](comparison.md) · [Русский](translations/ru/comparison.md) · [Deutsch](translations/de/comparison.md) · [简体中文](translations/zh-CN/comparison.md)

| Approach | When to use it | Trade-off |
|---|---|---|
| One chat | A small local edit | Minimal handoff overhead. Investigation shares the same history. |
| Native agents | An occasional second opinion | You decide how to split and reconcile tasks. |
| Plex · PNet | Repeated implementation and verification | Shared roles and handoffs require setup and additional calls. |
| Plex · BMad | Formal specifications or design decisions | Reusable workflows add dependencies and checkpoints. |

Choose by the decisions that remain. A fixed defect rarely needs a new specification. A breaking API change may need one even when the code diff is small.

[← Guides](README.md) · [Benchmark lab](benchmark.md)
