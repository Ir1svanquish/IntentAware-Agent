[首页](../README.zh-CN.md) · [English](GETTING_STARTED.en.md) · **简体中文**

# IntentAware 使用指南

Windows 用户可以[下载 64 位便携版](../README.zh-CN.md#windows-64-位)，完整解压后双击 `IntentAware.exe`。如果想从源码运行，请先[安装依赖](../README.zh-CN.md#从源码运行)，再双击仓库根目录的 `start.bat`。

首次启动时界面为英文。要改成简体中文，打开 **Settings → Interface language**，选择 **Simplified Chinese**，然后重启。应用会记住你的选择。想临时换一种语言，可以在启动时指定 `--lang en` 或 `--lang zh`。浅色和深色主题可在 **设置 → 外观** 中随时切换。

## 开始专注

1. 在工作台点 **修正**，写下主任务、下一步和已确认的进度。比如读论文时，可以记下「读到第 4 页，下次从公式（1）接着看」。点 **保存修正**。
2. 点右上角的 **开始专注**。工作台会最小化，屏幕上留下一盏置顶的信号灯。只把窗口最小化也能看到灯，但不会因此开启自动截图。
3. 按住灯面或文字可以拖动。点一下灯面查看判断依据，点铅笔修改任务，点对话气泡提问。

**绿灯**表示正在做主任务，**黄灯**表示可能在查资料或做准备。**红灯**提示你可能偏离了任务，或有一段时间没有操作。

阅读长段落时，画面可能很久都不变。如果经常在阅读时收到提醒，可以到 **设置 → 专注提醒** 延长等待时间或关闭提示音。默认情况下，只有窗口和画面持续不变、同时也没有键盘或鼠标操作，才会在 5 分钟后触发闲置提醒。画面比对和计时都在本机完成。

## 截图与识别

点信号灯打开 **专注详情**，选择要识别的显示器。**截图会包含这块屏幕上的所有可见窗口**，请先移开不想分享的内容。

- **自动识别**会先在本机检查窗口标题。如果标题里的项目名、文档名或论文标题已经足够明确，应用就能直接判断。标题信息不足时，已获授权的视觉模型会结合截图、主任务和下一步来判断。
- **手动截图**时，点 **2 秒后截图** 或按 `Ctrl+Alt+F8`。快捷键可在 **设置 → 整屏视觉识别 → 截图快捷键** 修改。
- 想**暂时停止截图**，打开专注详情或工作台即可。如果收起面板后也想保持暂停，请点 **暂停自动识别**。
- 想**只在使用某些程序时截图**，请在 **设置 → 识别白名单** 里每行填一个程序名，例如 `Code.exe`。保存后，只有列表里的程序处于前台时才允许手动或自动截图。留空时，应用仍会跳过能识别出的隐私窗口和密码管理器。白名单不会遮挡同屏的其他窗口。

分析失败时，先看一眼 **专注详情** 里的预览。点 **重试分析** 会重新发送这张截图。如果你已经翻页，请重新截图。

<details>
<summary><strong>自动识别多久会发送一次截图？</strong></summary>

自动发送的截图最长边不超过 1280 像素，两次自动请求至少间隔 8 秒。如果窗口标题没变，只是正文换了，应用会等画面稳定 2 秒再判断是否需要重新分析。这类请求至少间隔 15 秒。

切回刚才的窗口时，如果画面没变，应用可以直接使用最近的判断。内存里最多保留 6 条结果，每条保留 90 秒。暂停识别、更换任务或模型、修改白名单，都会清空这些结果。

</details>

## 配置 AI 模型

记录任务、保存临时想法和查看进度都不需要配置模型。如果想让 AI 帮你查资料或识别屏幕内容，请打开 **设置 → AI 模型**。

1. 点 **配置视觉模型** 或 **配置委托模型**，填入服务地址。需要密钥时再填写 API key。Windows 会加密保存密钥，其他平台重启后需要重新填写。
2. 点 **读取模型**，输入部分名称即可筛选。选择模型后，可以看到服务商是否注明支持图片或联网搜索。若服务商不提供列表，直接输入模型 ID 即可。
3. 如果想用同一个模型识别屏幕和回答问题，选择支持图片的模型，并勾选 **也用于后台委托** 或 **也用于视觉识别**。只想问问题，可以只配置委托模型。
4. 点 **应用**。允许发送截图前，请确认接收截图、主任务和下一步的服务地址。要清除某项配置，点 **恢复默认模型**。

服务需要兼容 OpenAI Chat Completions 接口。可参考 [Gemini](https://ai.google.dev/gemini-api/docs/openai) 和 [Ollama](https://docs.ollama.com/api/openai-compatibility) 的接入说明。[Claude 文档](https://platform.claude.com/docs/en/api/openai-sdk)在部分地区可能无法打开。如果已经登录 Codex，也可以在对应设置里读取当前账号可用的模型。

## 从悬浮窗向 AI 提问

点对话气泡，输入问题，点 **提交委托**。按 `Esc` 收起面板，继续手头的工作。助手不会自动读取之前的回答或进度笔记，提问时请写清楚需要的背景。

气泡上的省略号表示助手还在处理，数字表示有几个答案等你查看，感叹号表示有请求失败了。点气泡可以打开对应的问题。

**检查点就是你自己选的停顿时机。** 比如读完一节、写完一段代码，就可以点 **到达检查点** 一起查看已有的回答。急着看某一条时，点 **提前查看**。如果不再需要这个答案，可以点 **取消委托**。

点 **展开阅读** 查看原问题、完整答案和来源。按一次 `Esc` 返回列表，再按一次收起面板。还没提交的草稿会保留到退出应用为止。

### 什么时候需要联网？

使用自定义 API 时，可以在委托页的主任务旁边选择问答方式。

| 方式 | 适合什么情况 |
| --- | --- |
| **普通问答** | 想让模型直接回答。应用默认使用这种方式，不会另外搜索网页。 |
| **模型联网** | 希望由服务商搜索并附上来源。部分服务可能另行收费。应用最多显示两条公开链接。 |
| **网页检索** | 希望由应用查找公开资料。问题可能发给 DuckDuckGo 或维基百科。部分 Python 标准库问题会直接查阅官方文档。应用将最多两页的摘录交给模型，提交后自动切回普通问答。 |

如果模型不支持联网或没有返回来源，点 **重新编辑** 取回问题，再改选 **网页检索** 或 **普通问答**。应用不会自行把失败的请求转发给其他搜索服务。

**网页检索** 需要模型能按要求返回 JSON。应用会核对引文是否出现在原文里。要判断原文能否支持结论，请点来源编号查看上下文。

## 委托历史与重启恢复

在 **委托 → 历史** 里，可以按任务名、问题、答案内容或模型搜索过去的回答。点击来源编号可以打开原网页。删除一条记录后，当前任务的列表也会同步更新。

- **重启后**，委托页会显示当前任务最近 5 条已展开的回答。还没到检查点就退出也没关系，已经完成的回答会保留，正文和链接仍然隐藏。
- **退出时**，应用会取消还在处理的请求。重启后如果还需要答案，请重新提交。失败、已取消的请求和草稿不会进入历史。
- **默认保存位置**是本机的 SQLite 数据库。问题、答案和来源以明文保存，另有模型、检索方式和时间记录。实验日志不包含问答正文。
- **关闭保存**后，今后完成的问答只会保留到本次退出。已有记录仍可查看。要调整这个选项，打开 **设置 → 委托历史**。

## 自动识别的日常使用

如果你只想根据窗口标题判断当前活动，可以从源码启动下面介绍的窗口识别模式。便携版默认使用上文的[专注悬浮窗](#开始专注)。

1. 运行 `python -m intentaware`，打开工作台。Windows 使用系统原生前台窗口接口；Linux X11 需要 `xprop`。macOS、Wayland 或无法读取窗口的环境会显示不可用原因，可继续使用手动输入。
2. 切到 VS Code、Word 或带有具体页面标题的浏览器，停留几秒，再回到工作台。没有已保存任务且观察信息足够时，「当前主任务」会自动生成；已有任务则继续保留。工作台同时显示当前活动、识别来源和分类理由。
3. 如任务或下一步不正确，点击 **修正**，编辑后点击 **保存修正**。已确认进度仅填写自己确实完成的内容；应用不会从窗口切换推断已完成工作。标题信息不足时，也通过这个入口补充任务。
4. 继续在其他窗口工作，当前活动会自动更新。新任务建议会显示建议的下一步，只有点击 **切换到此任务** 才会更换主任务。点 **暂不切换** 后，本次启动期间处理同一主任务时会隐藏这条建议，其他建议仍可出现。信息不足或带有休闲、购物线索的浏览器标题只用于观察活动。
5. 需要停止观察时点击 **暂停识别**，之后可点击 **恢复识别**。在「设置」中可 **排除当前应用**，或在排除列表中每行填写一个应用名称后 **保存排除列表**。暂停状态与排除设置会保留到下次启动。

「修正」会更新同一个任务并保留其支线。修正自动识别或采用过的任务后，原识别结果不会再被提示为新任务。采用新任务建议会建立新任务；旧支线仍归属于旧任务，当前页面只显示当前任务的支线。切换前需等待活动分析结束，并先查看或取消尚未结束的委托。

在 P、I 或 D 条件下，可在工作台的判断结果旁点击 **暂存为支线**。如果结果来自手动补充，会保存那段补充文字。在 I 或 D 条件下，还可以在「支线与恢复」选中一条记录，点击 **带入委托**，把笔记带入问题输入框再编辑和提交。

这种模式只读取应用名和窗口标题，无法判断页面或文档的完整内容。如果你打开 IntentAware 本身、隐私窗口或已排除的应用，或当前窗口没有标题，应用可能无法判断当前活动。已经保存的任务会保留。

### 手动模式与平台限制

用 `python -m intentaware --manual` 以识别暂停状态启动；需要时可从界面开启。点击 **修正** 保存任务，在 **手动补充活动** 中描述活动，再点击 **分析这段活动**。这是 macOS、Wayland 和其他无法采集前台窗口的环境的可用流程。

## 跑通模拟观察与离线委托

跟着[离线演示](MVP_DEMO.md)试一遍，看看怎样记下临时问题、回到主任务，再挑个合适的时机看答案。

下面的命令把演示记录单独保存在 `demo-data`，不会改动日常任务。

```bash
python -m intentaware --demo --data-dir ./demo-data
```

窗口会明确标注模拟观察并立即启用；演示不读取真实前台窗口。不提供 `--data-dir` 时，`--demo` 默认使用常规数据目录下独立的 `demo` 子目录。

1. 在「工作台」等待模拟活动出现，检查来源和判断理由。首次使用该数据目录时会生成任务；已有任务继续保留。点击 **修正** 可查看、调整任务和下一步；需要记录进度时，填写已确认进度并 **保存修正**。
2. 展开 **手动补充活动**，输入“顺便刷短视频”，点击 **分析这段活动**。界面应显示「可能是一条支线」、判断理由和建议下一步，对应可选探索类别。四分类分别为直接进展、必要准备、可选探索和不确定。
3. 点击 **暂存为支线**，在「支线与恢复」页确认记录出现，检查已确认进度和下一步，再点击 **返回工作台**。以同一数据目录重启后，任务、进度和支线仍应保留。点击 **返回工作台** 会记录当前轮次的恢复事件。
4. 保持实验条件为 **D**，打开「委托」页，输入问题并点击 **提交委托**。任务从「处理中」变为「待交付」，此时答案仍隐藏，窗口可以继续操作。
5. 点击 **到达检查点**，检查任务变为「已交付」并显示离线示例。再提交两次，分别验证 **提前查看** 与 **取消委托**：提前查看用于「待交付」任务，取消用于「处理中」或「待交付」任务。取消后应显示「已取消」，不展示该任务答案。
6. 打开「实验与记录」，点击 **导出 JSONL**。用 `python -m experiments.evaluate check events.jsonl` 检查日志。工作台会记录显示的支线提示，研究者可在观察到同一主任务的下一次有效编辑后点击 **记录有效主任务编辑**。**返回工作台** 记录 `resume_requested`。

「实验与记录」中的 **填入演示示例** 仅用于填入可编辑示例；检查内容后再保存修正或提交分析。

### 对照条件

| 条件 | 可验证的行为 |
| --- | --- |
| G | 可以保存或修正目标，并分析活动。 |
| P | 在 G 的基础上，可暂存支线并恢复任务。 |
| I | 在 P 的基础上，可提交异步委托，结果就绪即交付。 |
| D | 在 P 的基础上，可提交异步委托。结果就绪后，在检查点交付，也可提前查看。 |

日常启动默认使用 D，工作台和悬浮窗均隐藏「实验与记录」。如需切换条件或导出记录，请以演示模式（`.\start.bat --demo`）启动，或显式指定条件（例如 `.\start.bat --condition D`）。指定条件时仍可使用专注悬浮窗。便携版也接受相同参数。

切换条件会开启新的实验轮次（`run_id`）并清空委托列表，旧轮次事件仍保留在 SQLite。界面只导出当前轮次，应在切换前完成导出。切换前须等待分析结束，并交付或取消所有「处理中」或「待交付」的委托。演示、显式指定实验条件以及 `--delegator demo` 均不读取或写入日常委托历史。

## 开发从哪个文件开始

| 板块 | 改动入口 | 验证方式 |
| --- | --- | --- |
| [A 桌面交互](https://github.com/Ir1svanquish/IntentAware-Agent/issues/1) | [`ui/window.py`](../src/intentaware/ui/window.py) 的 `MainWindow`，以及 [`ui/theme.py`](../src/intentaware/ui/theme.py)。工作台、修正、状态反馈与侧栏页面。 | [`test_ui.py`](../tests/test_ui.py)、[`test_automatic_ui.py`](../tests/test_automatic_ui.py) 和上述操作。 |
| [B 目标与活动分类](https://github.com/Ir1svanquish/IntentAware-Agent/issues/2) | [`nlp/local.py`](../src/intentaware/nlp/local.py) 的 `LocalTaskRecognizer` 与 `LocalActivityClassifier`。[`nlp/demo.py`](../src/intentaware/nlp/demo.py) 保留原有离线分类器。 | [`test_task_inference.py`](../tests/test_task_inference.py)、[`test_classifier.py`](../tests/test_classifier.py)，覆盖标题推断、低置信度和四分类。 |
| [C 任务记忆与恢复](https://github.com/Ir1svanquish/IntentAware-Agent/issues/3) | [`memory/store.py`](../src/intentaware/memory/store.py) 的 `SQLiteStore`；[`DesktopSession.resume()`](../src/intentaware/session.py) 组织恢复提示。 | [`test_storage.py`](../tests/test_storage.py) 和同一数据目录重启检查。 |
| [D 异步委托](https://github.com/Ir1svanquish/IntentAware-Agent/issues/4) | [`delegation/demo.py`](../src/intentaware/delegation/demo.py) 的 `DemoDelegator` 与 [`delegation/agent.py`](../src/intentaware/delegation/agent.py) 的 `LiveDelegator`；[`session.py`](../src/intentaware/session.py) 管理后台执行与交付。 | [`test_session.py`](../tests/test_session.py) 与 `test_delegation_*.py`，检查整理确认、检索、核验、交付、失败与取消。 |
| [E 研究评估](https://github.com/Ir1svanquish/IntentAware-Agent/issues/5) | [实验评估工具](../experiments/README.md)和[候选样本](../experiments/data/README.md)。 | 分别导出 G/P/I/D JSONL，用 `experiments.evaluate` 核对同一任务的提示、人工标注的有效编辑和委托事件。 |
| [F 前台观察与集成](https://github.com/Ir1svanquish/IntentAware-Agent/issues/6) | [`activity/observer.py`](../src/intentaware/activity/observer.py) 适配系统；[`activity/monitor.py`](../src/intentaware/activity/monitor.py) 稳定采样与协调任务；[`__main__.py`](../src/intentaware/__main__.py) 装配模式。 | [`test_observer.py`](../tests/test_observer.py)、[`test_monitor.py`](../tests/test_monitor.py) 和完整测试。 |

共享任务类型与接口位于 [`contracts/models.py`](../src/intentaware/contracts/models.py) 和 [`contracts/interfaces.py`](../src/intentaware/contracts/interfaces.py)，窗口观察与候选任务类型位于 [`activity/models.py`](../src/intentaware/activity/models.py)。默认数据目录由 [`config.py`](../src/intentaware/config.py) 选择。

## 接入分类器或委托执行器

在 `nlp/` 或 `delegation/` 新建实现类，按 [`contracts/interfaces.py`](../src/intentaware/contracts/interfaces.py) 实现对应方法。开发时用构造函数注入；若要让命令行入口使用新实现，在 [`__main__.py`](../src/intentaware/__main__.py) 创建 `DesktopSession` 的位置传入实例。

```python
session = DesktopSession(
    store,
    classifier=my_classifier,
    delegator=my_delegator,
    condition=Condition.D,
)
```

这里的 `store` 是 `SQLiteStore` 实例，`my_classifier` 与 `my_delegator` 是新实现实例。只替换其中一个时，可省略另一个参数以继续使用会话的默认实现。

- `Classifier.classify(context: ActivityContext) -> Classification` 从目标、活动与用户确认的进度取得输入，返回 `ActivityLabel`、理由与建议下一步。外部请求需有有限超时。`session.start_analysis(activity)` 在后台提交分类；`session.analyze(activity)` 是同步入口。带有监视器的界面通过 `monitor.analyze_manual(activity)` 提交人工补充，保留结果直到任务或观察上下文变化。
- `Delegator.run(question: str, cancel: threading.Event) -> DelegationResult` 返回非空答案与最多两条 `Source(title, url)`。请求需有有限超时，在操作前后检查 `cancel.is_set()`；需要等待时可用能提前结束的 `cancel.wait(seconds)`。
- 后台实现只处理输入并返回结果，或抛出异常交给会话处理。主线程通过 `session.poll()` 接收结果。Qt 控件与 SQLite 连接留在主线程。

自动观察由 `TaskMonitor` 调用观察器的 `capture() -> CaptureResult`，稳定后使用 `LocalTaskRecognizer.infer(snapshot)` 生成候选任务，再协调后台活动分类。替换观察器时保留空闲、排除与不可用状态，给外部命令设置超时；暂停、排除或关闭后不得应用之前发出的延迟结果。

日常委托使用界面中配置的模型。`--delegator demo` 可用离线示例，`--delegator live` 可用独立的公开搜索与 LLM 配置（详情见 [`delegation/README.md`](../src/intentaware/delegation/README.md)）。活动分类默认使用本地规则，也可以显式切换到 LLM。不要把标题分类结果写成用户已完成的进度。

```bash
# 启用实时异步委托
INTENTAWARE_LLM_API_KEY=... python -m intentaware --delegator live
```

「用模型整理」会把输入的问题发给配置的模型，也可以补充一次澄清。后台整理时可继续操作工作台。编辑草稿并确认后才开始检索。应用会尝试获取最多两份公开来源，并展示能在原文核对的摘录。委托不会自动发送主任务标题、窗口观察或数据库历史。

### LLM 分类（可选）

`--classifier llm` 使用 [`nlp/llm.py`](../src/intentaware/nlp/llm.py) 的 OpenAI 兼容客户端；不传该参数时仍是本地规则，行为与之前一致。启动时会弹窗说明将要发送的字段与端点。

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `INTENTAWARE_LLM_BASE_URL` | `https://api.deepseek.com/v1` | 任意 OpenAI 兼容端点 |
| `INTENTAWARE_LLM_API_KEY` | 空 | 默认服务商必填；本地端点可省略 |
| `INTENTAWARE_LLM_MODEL` | `deepseek-chat` | 实验时固定并记录 |
| `INTENTAWARE_LLM_TIMEOUT` | `20` | 单次请求秒数 |
| `INTENTAWARE_LLM_RETRIES` | `1` | 仅对 429、5xx 与超时重试 |

```bash
INTENTAWARE_LLM_API_KEY=... python -m intentaware --classifier llm
python -m intentaware.nlp.clarify "下周三前交论文初稿"
python -m intentaware.nlp.evaluate tests/fixtures/nlp_samples.jsonl
```

启用 LLM 分类后，主任务、下一步、已确认进度、活动来源和当前活动会发送到配置的模型端点。当前活动可能包含前台应用名称、窗口标题或手动补充的内容。事件历史和数据库不会随请求发送。运行日志记录模型与 Prompt 版本，分类事件也记录可用的 token 用量与耗时。细节与错误分析见 [`nlp/README.md`](../src/intentaware/nlp/README.md)。

扩展存储时，用 `with store.transaction():` 将一次操作的数据修改与事件记录共同提交。保存失败应整体回滚，界面状态只在提交成功后更新。

## 本地数据与测试

SQLite 文件名为 `intentaware.sqlite3`，默认目录如下。

| 系统 | 数据目录 |
| --- | --- |
| Windows | `%LOCALAPPDATA%\IntentAware` |
| macOS | `~/Library/Application Support/IntentAware` |
| Linux | `$XDG_DATA_HOME/IntentAware`，未设置时为 `~/.local/share/IntentAware` |

用 `--data-dir ./demo-data` 指定独立目录，也可设置 `INTENTAWARE_DATA_DIR`。命令行参数优先；应用不会自动加载 `.env`。同一目录中的任务、已确认进度、支线、暂停状态与排除应用会保留。

每个数据库同时只允许一个应用窗口使用。要同时打开日常工作台和演示，可为演示指定另一个 `--data-dir`。

自动观察不采集截图、键盘输入或剪贴板，也不读取正文。默认本地分类将观察数据留在设备上。启用 LLM 分类时，活动文本及其中可能包含的窗口标题会发送到配置的模型端点。

持续观察到的原始标题不会追加到事件导出。由标题生成或用户修正的任务会保存在本地，可能含文件或页面名称。用户主动保存的支线与进度也属于本地记录，分享前检查内容。

安装开发依赖后，从仓库根目录运行：

```bash
python -m pytest
```

Linux 无显示环境可运行：

```bash
QT_QPA_PLATFORM=offscreen python -m pytest
```

测试使用临时数据库和可控制的观察输入。原生适配器仍需在 Windows 或 Linux X11 真机验证；无显示测试不能证明系统已授予窗口访问权限。提交 PR 时附相关测试结果，以及可复现的正常、失败或取消操作。

[项目首页](../README.zh-CN.md) · [评估结果](../experiments/README.md)
