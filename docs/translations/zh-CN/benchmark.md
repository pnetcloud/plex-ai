# 基准测试实验室

[English](../../benchmark.md) · [Русский](../ru/benchmark.md) · [Deutsch](../de/benchmark.md) · [简体中文](benchmark.md)

2026 年 10 月，同一表单任务的 15 次已完成试验均通过 12 项浏览器检查。中断的尝试单独记录。这些历史试验没有原生 Codex 对照组，不能证明 0.26.0 在质量或成本上的优势。

新方案比较五种配置和六类任务。固定主模型、工具版本、权限和初始文件。每组重复三次并轮换执行顺序。所有尝试均计入，包括失败。目前尚无新对比结果。

1. Codex
2. Codex + PNet Pro ×4
3. Codex + BMad Pro ×4
4. Codex + PNet Ultra ×4
5. Codex + PNet Ultra ×8 Auto

```sh
python3 benchmarks/lab.py prepare /tmp/plex-trials
python3 benchmarks/lab.py report /tmp/plex-trials/results.csv
```

记录独立验收、首次成功、回归、人工介入、多余审批、重复分配、耗时、主对话和全部令牌。只有在所有成本已知且至少一次成功时，才能用总成本除以验收成功数。

[Protocol](../../../benchmarks/README.md) · [Results](testing.md) · [Evaluation](../../../EVALUATION.md)

[← 指南](index.md) · [任务分配](orchestration.md)
