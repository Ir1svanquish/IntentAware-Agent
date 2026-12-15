# A 桌面交互

[工作台](window.py)管理主任务、支线、委托和设置。点击「开始专注」会最小化工作台并显示[悬浮窗](focus_indicator.py)。实验页仅在演示或指定实验条件时显示。

[视觉模式](vision_preview.py)先在本机检查窗口标题，经授权可使用整屏截图。直接运行 `python -m intentaware` 时由 [TaskMonitor](../activity/monitor.py) 处理标题观察。

[`theme.py`](theme.py) 集中管理配色与系统中文字体，[`icons.py`](icons.py) 提供 Qt 渲染的矢量图标。标题和长内容支持换行，完整内容可从工具提示查看。[模型设置](vision_model_dialog.py)支持单独配置视觉与委托，也可以共用支持图片的模型。

交互修改后，检查自动识别无需填写表单、修正草稿不被覆盖、暂停后仍可手动分析、采用新任务需要明确操作，以及小尺寸窗口的按钮可达性。在 D 条件下还需检查等待委托期间窗口可操作、答案在检查点前隐藏、取消后不显示答案。回归用例位于 [`test_ui.py`](../../../tests/test_ui.py) 与 [`test_automatic_ui.py`](../../../tests/test_automatic_ui.py)。

[自动识别使用指南](../../../docs/GETTING_STARTED.md#自动识别的日常使用) · [模拟观察与离线委托](../../../docs/GETTING_STARTED.md#跑通模拟观察与离线委托) · [认领与验收](https://github.com/Ir1svanquish/IntentAware-Agent/issues/1)
