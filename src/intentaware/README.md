语言：**简体中文** | [English](README.en.md)

# PySide6 桌面应用源码

Windows 启动器默认使用 `--vision-preview`。从源码运行 `python -m intentaware --vision-preview --lang zh` 可打开同样的简体中文界面。日常模式可使用已配置的模型处理截图和委托。`--demo` 使用模拟窗口和示例答案。

| 入口 | 作用 |
| --- | --- |
| A [桌面交互](ui/README.md) | `ui/window.py` 与 `ui/theme.py`：当前任务、自动活动、人工修正、支线、委托与实验页面。 |
| B [目标与活动分类](nlp/README.md) | `nlp/local.py`：`LocalTaskRecognizer` 推断候选任务，`LocalActivityClassifier` 提供四分类。`nlp/demo.py` 保留原有演示分类器。 |
| C [任务记忆](memory/README.md) | `memory/store.py`：SQLite 保存任务、用户确认的进度、支线、事件和观察设置。 |
| D [异步委托](delegation/README.md) | `delegation/compatible.py` 和 `delegation/codex.py` 调用模型，`delegation/demo.py` 提供离线示例。 |
| E [研究评估](../../experiments/) | 使用当前 G/P/I/D 轮次的 JSONL 事件，并独立观测有效主任务编辑。 |
| F [前台观察](activity/README.md)与[共享接口](contracts/README.md) | `activity/` 负责平台适配、稳定采样与任务监视器；`contracts/`、`session.py` 与 `__main__.py` 负责类型、会话与启动装配。 |

[标题观察](activity/README.md)使用本地窗口信息。[专注悬浮窗](ui/vision_preview.py)经授权可将所选显示器整屏截图发送给视觉模型。窗口观察不会自动填写已确认进度。

同一数据目录可恢复任务与笔记。日常模式默认保留已完成的委托历史。使用 `--demo` 或 `--condition` 时可见实验页，日常历史停用。

[运行、扩展与测试](../../docs/GETTING_STARTED.md) · [项目首页](../../README.md)
