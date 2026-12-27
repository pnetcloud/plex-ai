# Tasks to try

[English](examples.md) · [Русский](translations/ru/examples.md) · [Deutsch](translations/de/examples.md) · [简体中文](translations/zh-CN/examples.md)

## Codex · PNet

In an empty test project, save this example as `cart.py`.

```python
def total(items):
    return sum(items[:-1])
```

```text
$plex pro x2 auto Find why the cart drops its last item. Verify totals for [], [2,3] and [7]. Do not edit files.
```

In our test, Explorer traced the slice and QA checked the inputs independently. Only the empty cart was correct.

![Codex · PNet](assets/readme/plex-demo.gif)

## Claude Code · PNet

```text
/plex:plex Fix the cart total. Keep the public API. Add a regression test for one item and run the existing tests.
```

## Antigravity · BMad

```text
Use Plex. Plan a migration of stored prices to integer cents. Identify rounding decisions and rollback steps. No edits.
```

Use the native plugin commands where available. In a portable installation, invoke the single Plex skill. For BMad, verify installed workflows first.

[← Guides](README.md) · [Installation packages](distribution.md)
