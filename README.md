<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="56" height="56" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center">记住手头任务的进度和下一步，处理完插曲后接着做。</p>

<p align="center">
  <a href="#windows-64-位"><strong>下载 Windows 便携版</strong></a> ·
  <a href="docs/GETTING_STARTED.md">使用指南</a> ·
  <a href="README.en.md">English</a>
</p>

![当前 Windows 工作台与置顶专注信号灯，使用示例任务](docs/images/workbench-focus-zh.png)

IntentAware 是一款帮你记住任务进度、在中断后继续工作的桌面 AI 助手。写报告时遇到需要查证的问题，可以先存成支线，也可以交给 AI 在后台处理，等写完当前一节再看答案。

## 功能

- **接着上次做。** 工作台记录主任务、已确认进度和下一步，暂存的问题归在对应任务下。关闭应用后再打开，还能看到这些记录。
- **随时看专注状态。** Windows 信号灯置顶、可拖动。绿灯表示推进，黄灯表示必要准备，红灯表示可能分神。支持自动识别、手动截图，以及可调的闲置提醒。
- **把支线交给 AI 助手。** 从悬浮窗提交问题，助手会在后台处理。答案可以在就绪后立即显示，也可以等你点击 **到达检查点** 再查看。

## AI 助手与模型配置

视觉识别会结合主任务和下一步，判断屏幕上的活动与任务有多相关。后台委托基于你提交的问题，助手可按需检索公开资料。关闭应用后，工作台仍保留你已确认的进度和暂存的支线。

- **共用一个模型。** 后台委托默认用 Codex。在 **设置 → Codex 模型 → 读取模型** 选择型号。支持图片的模型在授权截图后也可用于视觉识别。
- **分别配置。** 在 **设置 → 整屏视觉识别 → 配置兼容视觉服务** 接入 OpenAI 兼容视觉模型。后台委托可用 `--delegator live` 指定独立的模型和检索服务。 [配置说明](docs/GETTING_STARTED.md#接入分类器或委托执行器)

## 快速开始

### Windows 64 位

1. 登录 GitHub，打开 [Windows 构建列表](https://github.com/Ir1svanquish/IntentAware-Agent/actions/workflows/windows-exe.yml?query=branch%3Amain)，选择最近一次成功的构建。
2. 在构建页底部的 **Artifacts** 下载 **IntentAware-Windows-x64.zip**，完整解压。
3. 打开 `IntentAware` 文件夹，双击 `IntentAware.exe`。便携版自带运行环境。

填写主任务和下一步，点击 **开始专注**。 [专注模式使用指南](docs/GETTING_STARTED.md#windows-专注悬浮窗试用)

### 从源码运行

需要 Python 3.11 或更新版本。在仓库根目录用 PowerShell 运行以下命令。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview
```

其他平台的启动方式和识别限制见[使用指南](docs/GETTING_STARTED.md#手动模式与平台限制)。

## 数据与隐私

任务、进度和支线保存在本地 SQLite。在本机通过窗口标题即可判断的活动，无需调用视觉模型。调用视觉模型时，应用会发送所选显示器的截图、当前目标和下一步。截图包含该显示器上的可见窗口，Codex 截图授权可在设置中撤销。提交 Codex 委托时，应用只发送你填写的问题。

## 文档

[使用指南](docs/GETTING_STARTED.md) · [离线演示](docs/MVP_DEMO.md) · [研究与评估](experiments/README.md) · [开发文档](docs/README.md)
