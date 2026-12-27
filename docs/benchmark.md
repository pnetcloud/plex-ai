# Benchmark lab

[English](benchmark.md) · [Русский](translations/ru/benchmark.md) · [Deutsch](translations/de/benchmark.md) · [简体中文](translations/zh-CN/benchmark.md)

In October 2026, 15 completed trials of one form passed all 12 browser checks. Stopped attempts are tracked separately. These historical trials have no plain Codex control and cannot establish a quality or cost advantage for 0.26.0.

The new protocol compares five configurations across six tasks. Fix the main model, tool versions, permissions and starting files. Use three repetitions per cell and rotate execution order. Count every attempt, including failures. No new comparative scores are claimed yet.

1. Codex
2. Codex + PNet Pro ×4
3. Codex + BMad Pro ×4
4. Codex + PNet Ultra ×4
5. Codex + PNet Ultra ×8 Auto

```sh
python3 benchmarks/lab.py prepare /tmp/plex-trials
python3 benchmarks/lab.py report /tmp/plex-trials/results.csv
```

Measure independent acceptance, first-pass success, regressions, human interventions, unnecessary approvals, repeated assignments, elapsed time, root and total tokens. Divide the cost of all attempts by accepted tasks only when every cost is known and at least one task passed.

[Protocol](../benchmarks/README.md) · [Results](testing.md) · [Evaluation](../EVALUATION.md)

[← Guides](README.md) · [How Plex routes work](orchestration.md)
