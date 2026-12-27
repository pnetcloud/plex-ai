# 任务示例

[English](../../examples.md) · [Русский](../ru/examples.md) · [Deutsch](../de/examples.md) · [简体中文](examples.md)

## Codex · PNet

在空测试项目中将示例保存为 `cart.py`。

```python
def total(items):
    return sum(items[:-1])
```

```text
$plex pro x2 auto 查明购物车为何丢失最后一项。验证 []、[2,3] 和 [7] 的总额。不要修改文件。
```

实测中 Explorer 跟踪列表切片，QA 独立检查输入。只有空购物车的结果正确。

![Codex · PNet](../../assets/readme/plex-demo.gif)

## Claude Code · PNet

```text
/plex:plex 修复购物车总额。保留公共 API，增加单项回归测试并运行现有测试。
```

## Antigravity · BMad

```text
Use Plex. 规划将价格迁移为整数分。指出舍入规则和回滚步骤。不要修改文件。
```

原生插件使用对应客户端的命令。独立安装请调用单个 Plex 技能。使用 BMad 前先检查工作流。

[← 指南](index.md) · [安装包](distribution.md)
