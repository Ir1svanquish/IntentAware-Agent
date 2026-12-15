<p align="center">
  <img src="src/intentaware/ui/assets/intentaware.svg" width="64" height="64" alt="">
</p>

<h1 align="center">IntentAware Agent</h1>

<p align="center"><strong>让 AI 先帮你查，读完这段再看答案。</strong><br>
IntentAware 是一款 Windows 桌面助手，帮你记下做到哪儿了、接下来要做什么。</p>

<p align="center">
  <a href="https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip"><strong>下载 Windows 64 位便携版</strong></a> ·
  <a href="#用它读一篇论文">看看怎么用</a> ·
  <a href="docs/GETTING_STARTED.md">使用指南</a> ·
  <a href="README.md">English</a>
</p>

![工作台显示上次读到的公式、接下来要读的章节，以及当前页面与任务的关系。](docs/images/workbench-focus-zh.png)

翻到《Attention Is All You Need》第 4 页，公式（1）里有个细节让你好奇。为什么要把注意力分数除以 √dₖ？

在悬浮窗里问一句，就能接着往下读。等 AI 查好资料，对话气泡上会出现一个数字。如果想自己推导，也可以先把问题记下来，和阅读进度放在一起。

## Windows 64 位

1. [下载 Windows 便携版 ZIP](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip)。便携版自带 Python。
2. 右键单击压缩包，选择「全部解压缩」。
3. 打开 `IntentAware` 文件夹，双击 **IntentAware.exe**。如需更换位置，请移动整个文件夹，保留其中的 `_internal` 目录。

[版本说明](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest) · [SHA-256 校验文件](https://github.com/Ir1svanquish/IntentAware-Agent/releases/latest/download/IntentAware-Windows-x64.zip.sha256)

首次打开默认显示英文。要切换到简体中文，请在 **Settings → Interface language** 选择 **Simplified Chinese**，然后重启应用。

记录任务、进度和临时想法都不需要配置模型。你也可以先试试[离线演示](docs/MVP_DEMO.md)，再[接入模型](#配置-ai-模型)分析屏幕内容或回答自己的问题。

## 用它读一篇论文

### 1. 记下读到哪里

在工作台点 **修正**，填好主任务和下一步。在 **已确认进度** 里给明天的自己留句话。

> 读到第 4 页，已在图 2 标出 Q、K 和 V。下次从公式（1）接着看。

点 **开始专注** 后，工作台会最小化，屏幕上留下一盏置顶的信号灯。按住灯面或文字就能拖动。

<p align="center">
  <img src="docs/images/signal-ready.png" width="31%" alt="绿灯，正在做主任务，另有一个答案可查看">
  <img src="docs/images/signal-preparing.png" width="31%" alt="黄灯，正在做准备工作">
  <img src="docs/images/signal-detour.png" width="31%" alt="红灯，可能分神">
</p>

**绿灯**表示正在做主任务。**黄灯**表示你可能在做准备，比如查一个术语。**红灯**提示你可能偏离了任务，或已经有一段时间没有操作。

点一下灯面就能看到判断依据。想修改任务或更新进度，点铅笔图标。

### 2. 边读边问

点对话气泡，输入问题。如果模型支持联网，可以选择 **模型联网**，让助手附上出处。点 **提交委托**，按 `Esc` 收起面板，继续读论文。

<p align="center">
  <img src="docs/images/checkpoint.png" width="49%" alt="答案已准备好，可以提前查看，也可以等到检查点再看">
  <img src="docs/images/desktop-delegation.png" width="49%" alt="展开答案后，可以点击来源链接核对论文原文">
</p>

读完一节，正好可以停下来看看答案。这就是一个**检查点**。点 **到达检查点**，就能一起查看已经完成的回答。如果某个问题让你读不下去，点 **提前查看** 就能先看这一条。点 **展开阅读** 查看完整答案，还能通过来源链接[核对论文原文](https://arxiv.org/pdf/1706.03762#page=4)。

### 3. 回到上次停下的地方

如果你还想对照图 2 和编码器结构图，可以到 **支线与恢复 → 新增支线**，记下想法和链接。点 **返回工作台**，就能看到刚才留的进度和下一步。

<details>
<summary><strong>查看支线笔记和恢复提示</strong></summary>

<p align="center"><img src="docs/images/detour.png" width="660" alt="暂存的想法下方是主任务、阅读进度和下一步。"></p>
</details>

<details>
<summary><strong>重启后去哪里找答案？</strong></summary>

在 <strong>委托 → 历史</strong> 里，可以按任务名、问题、答案内容或模型搜索以前的回答。如果开着历史记录，没到检查点就退出也没关系。下次打开<strong>委托</strong>页，还能看到那些已经完成、等你查看的回答。

<p align="center"><img src="docs/images/history.png" width="800" alt="用关键词 attention 找回之前的回答和论文链接。"></p>
</details>

## 配置 AI 模型

屏幕识别和问答可以共用一个模型，也可以分开设置。如果只想问问题，纯文本模型就够用。

想共用一个模型，打开 **设置 → AI 模型 → 配置视觉模型**。

1. 填写兼容 OpenAI Chat Completions 接口的服务地址。服务商要求密钥时，再填写 API key。
2. 点 **读取模型**，选择支持图片输入的模型。
3. 勾选 **也用于后台委托**，点 **应用**。允许发送截图前，先核对接收截图的服务地址。

<p align="center"><img src="docs/images/model-setup.png" width="540" alt="本机服务示例，选择支持图片的模型，同时用于识别和问答。"></p>

配图中的任务、模型名称和回答仅作示例。可用的模型和联网功能取决于服务商。

| 问答方式 | 提交问题后会发生什么 |
| --- | --- |
| **普通问答** | 模型直接回答，应用不会另外搜索网页。 |
| **模型联网** | 由支持联网的模型服务搜索资料并附上来源。 |
| **网页检索** | IntentAware 查找公开网页，并核对回答中的引文是否出现在原文里。 |

[模型设置、截图快捷键和使用说明](docs/GETTING_STARTED.md)

## 数据与隐私

- **识别屏幕**时，应用先在本机查看当前窗口标题。标题不足以判断且已启用视觉分析时，模型会收到主任务、下一步和**所选显示器的整屏截图**。白名单只决定什么时候可以截图，同一屏幕上其他可见的窗口也会出现在截图里。
- **向 AI 提问**时，应用只会把你输入的内容作为问题发送，不会自动附上进度笔记和历史回答。选择 **网页检索** 时，问题还可能发给外部搜索服务。
- **任务和笔记**保存在本机的 SQLite 数据库中。应用默认以明文保存已完成的问答和来源。你可以在 **设置 → 委托历史** 关闭后续保存，或在 **历史** 里删除单条记录。

## 实验结果

在 60 条文字描述的活动中，GPT 和 DeepSeek 各判对 58 条，关键词规则判对 19 条。整屏截图识别的准确率仍需单独测试。

在 16 场规划任务中，等到检查点再交付答案时，用户更早确认主计划，但随后回答支线问题花了更长时间。总耗时没有明确缩短。

[复算分数与查看研究局限](experiments/README.md)

## 从源码运行

Windows 安装 Python 3.11 或更新版本后，双击仓库根目录的 `start.bat`，或在该目录打开 PowerShell，运行以下命令。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m intentaware --vision-preview --lang zh
```

[其他平台的使用限制](docs/GETTING_STARTED.md#手动模式与平台限制) · [开发文档](docs/README.md) · [测试](tests/README.md) · [研究与评估](experiments/README.md)

## 许可证

IntentAware 采用 [MIT 许可证](LICENSE)。Windows 便携版附有[第三方组件说明](scripts/windows-portable/THIRD-PARTY.md)。
