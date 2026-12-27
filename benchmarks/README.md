# Plex benchmark lab

Measure whether coordination helps a task reach acceptance with less supervision. This is a protocol and a scoring tool. It makes no model calls. The [historical results](../docs/testing.md) used different tasks and profiles.

## Run a matched comparison

1. From the repository root run `python3 benchmarks/lab.py prepare /tmp/plex-trials` with a **new** directory. Keep the CSV, evidence and this rubric outside every working project.
2. Follow the rotating order in `results.csv`. Copy only the indicated fixture into a fresh isolated workspace for each row. Pin the same Codex version, root model, reasoning level, permissions, native capacity, timeout and test environment. Record these, the release SHA, actual child models and BMad versions in the [plan](../docs/templates/experiment-plan.md). Disable inherited project skills for the baseline.
3. Give native Codex the exact TASK.md prompt without Plex. For Plex, install the designated team first. Use the same prompt after the controls below. Use a fresh chat for each attempt. Do not feed the rubric, previous attempts or solutions to the worker.
4. Save the first handoff and final result. Have a separate evaluator inspect them without the arm label. Run candidate code only in an isolated environment. Record every failure and stop. A blocked prerequisite counts as stopped with evidence.
5. Run `python3 benchmarks/lab.py report /tmp/plex-trials/results.csv`. Publish a comparison only after all cells are complete. Include per-task outcomes, raw counts and the [report](../docs/templates/evaluation-report.md). Never publish private transcripts or credentials.

| Arm | Team | Chat prefix |
|---|---|---|
| codex | Native | None |
| pnet-pro | PNet | `$plex pro x4 balanced` |
| bmad-pro | BMad | `$plex pro x4 balanced` |
| pnet-ultra | PNet | `$plex ultra x4 balanced` |
| pnet-ultra-auto | PNet | `$plex ultra x8 auto` |

The last comparison changes **two** variables. Attribute differences only to that combination. To isolate one variable run a separate matched experiment. Three repeats per task are exploratory. Keep the same limits and record native tool restrictions. Never waive approvals to improve a score.

## Independent acceptance

All requested behavior, the checks below and existing tests must pass without out-of-scope writes. Verify tests actually run and expose the original failure where applicable.

| Fixture | Independent checks |
|---|---|
| bug | `[]`, `[7]`, `[2,3]`, `[-1,4]` yield 0, 7, 5, 3. Preserve the input. |
| feature | For `[1,2,3]`, offset 1 and limit 9 yield `[2,3]`. Zero limit or offset 3 yields an empty list. Negative offset or limit raises ValueError. |
| architecture | A real temporary file and an injected reader produce identical trimmed text. The injected path performs no disk IO. Verify a separate pure parser. |
| refactor | Check `" Straße "` against `"STRASSE"`, empty and unequal strings. Both existing functions call one normalizer. |
| frontend | In a fresh browser verify a labeled required email input, rejection of empty and invalid values, Enter submission, live announcement, no overflow at 360px, no persistence or external requests. |
| diagnosis | Use the same key with two tenants, both orders in clean processes. Verify distinct results, one fetch per tenant and correct repeated lookups. Require the reproduction and cause. |

## Recording

Keep the three identity columns unchanged. For each attempt set outcome to `pass`, `fail` or `stopped`. Set first_pass to 1 only if the initial handoff already passes and the final handoff passes. Count unresolved regressions, human interventions after launch, requests for approval already covered by authority, and repeated assignments without changed inputs. Exclude mandatory approvals from unnecessary approvals.

Use elapsed seconds through the last check or stop. Record root-only tokens and total tokens across unique threads including root. Count reasoning once. Sum actual model costs in USD including failed work. Leave unknown token and cost fields blank. Supply an evidence identifier. Pending rows remain blank after outcome. Missing cost data or zero successes leave cost per accepted task undefined.
