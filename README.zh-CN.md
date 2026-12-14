<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="56" height="56" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center">记住手头任务的进度和下一步，处理完插曲后接着做。</p>

<p align="center">
  <a href="#windows-64-位"><strong>下载 Windows 便携版</strong></a> ·
  <a href="docs/GETTING_STARTED.md">使用指南</a> ·
  <a href="README.md">English</a>
</p>

![工作台上的论文阅读示例，显示上次读到的公式、下一步和当前判断依据](docs/images/workbench-focus-zh.png)

读论文时遇到一个看不懂的公式，可以先把问题记下来，也可以交给 AI 助手在后台查。等读完这一节再看答案，工作台会保留你标记的页码、公式和下一步。

## 功能

- **接着上次做。** 工作台记录主任务、已确认进度和下一步，暂存的问题归在对应任务下。关闭应用后再打开，还能看到这些记录。
- **随时看专注状态。** Windows 信号灯置顶、可拖动。绿灯表示推进，黄灯表示必要准备，红灯表示可能分神。支持自动识别、手动截图，以及可调的闲置提醒。
- **把支线交给 AI 助手。** 从悬浮窗提交问题，收起后可从对话图标的角标查看进度。答案可立即交付，也可等你点击 **到达检查点** 再展开阅读。
- **找回以前的答案。** 日常模式重启后可继续查看待交付委托。在 **委托 → 历史** 搜索已交付的问题、答案和来源，或回到原网页核对。

## 一次论文阅读

在工作台点击 **开始专注** 后，主窗口最小化，信号灯置顶显示。点击灯面查看判断依据，用铅笔修改主任务，点对话气泡提交问题。

<p align="center">
  <img src="docs/images/signal-ready.png" width="31%" alt="绿灯，正在推进，另有一条答案待查看">
  <img src="docs/images/signal-preparing.png" width="31%" alt="黄灯，正在准备">
  <img src="docs/images/signal-detour.png" width="31%" alt="红灯，可能分神">
</p>

例如，读到第 4 页时想知道注意力分数为什么要除以 √dₖ。你可以在悬浮窗里提问，按 Esc 收起面板，继续读完这一节。对话气泡出现数字后，选择 **到达检查点** 查看已完成的答案，或点 **提前查看**。检查点由你决定。

<p align="center">
  <img src="docs/images/checkpoint.png" width="49%" alt="英文界面示例，答案已就绪，等待交付">
  <img src="docs/images/desktop-delegation.png" width="49%" alt="英文界面示例，展开答案并查看论文出处">
</p>

配图使用示例任务、模型和答案。你可以在 **设置 → 界面语言** 切换简体中文或英文，重启后生效。

## AI 助手与模型配置

视觉识别会结合主任务和下一步，判断屏幕上的活动与任务有多相关。后台委托基于你提交的问题。启用检索后，委托也可使用公开资料。关闭应用后，工作台仍保留你已确认的进度和暂存的支线。

- **接入模型。** 在 **设置 → AI 模型** 填写 OpenAI 兼容的服务地址和 API key，读取模型列表或手动输入模型 ID。本机服务可按需留空密钥。
- **共用或分别配置。** 视觉识别需要支持图片的模型。支持图片的模型可在授权截图后同时用于委托，也可给两项功能指定不同模型。 [模型接入指南](docs/GETTING_STARTED.md#配置-ai-模型)
- **带来源的委托。** 自定义 API 在委托页默认使用普通问答。选 **模型联网** 可请求服务商检索并返回引用。模型不支持时，可选 **网页检索**，由应用查找公开资料并核对引用摘录。点击答案里的来源编号即可查看原网页。

## 快速开始

### Windows 64 位

1. 登录 GitHub，打开 [Windows 构建列表](https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain)，选择最近一次成功的构建。
2. 在构建页底部的 **Artifacts** 下载 **IntentAware-Windows-x64.zip**，完整解压。
3. 打开 `IntentAware` 文件夹，双击 `IntentAware.exe`。便携版自带运行环境。

填写主任务和下一步，点击 **开始专注**。 [专注模式使用指南](docs/GETTING_STARTED.md#windows-专注悬浮窗试用)

### 从源码运行

Windows 安装 Python 3.11 或更新版本后，双击仓库根目录的 `start.bat` 即可启动带专注悬浮窗的工作台。也可用 PowerShell 手动安装和启动。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview
```

其他平台的启动方式和识别限制见[使用指南](docs/GETTING_STARTED.md#手动模式与平台限制)。

## 数据与隐私

任务、进度和支线保存在本地 SQLite。日常模式默认在本机以明文保存已完成的委托，可在 **设置 → 委托历史** 关闭，或在历史中删除单条记录。[历史与恢复](docs/GETTING_STARTED.md#委托历史与重启恢复)

窗口标题足以判断时，识别在本机完成。调用视觉模型时，应用会发送所选显示器的截图、当前目标和下一步。截图包含该显示器上的可见窗口。普通模型委托只发送你填写的问题。

选择 **网页检索** 时，应用可能把这次委托问题发给 DuckDuckGo 或维基百科，再将问题和网页摘录发给模型。部分 Python 标准库问题会直接查阅官方文档。提交后自动回到普通问答。

## 文档

[使用指南](docs/GETTING_STARTED.md) · [离线演示](docs/MVP_DEMO.md) · [研究与评估](experiments/README.md) · [开发文档](docs/README.md)
