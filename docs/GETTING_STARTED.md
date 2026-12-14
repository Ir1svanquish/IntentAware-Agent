[首页](../README.zh-CN.md) · [English](GETTING_STARTED.en.md) · **简体中文**

# 桌面应用上手指南

Windows 64 位用户可以[下载便携版 ZIP](../README.zh-CN.md#windows-64-位)，全部解压后打开 `IntentAware` 文件夹，双击 `IntentAware.exe`。本指南中的 Python 命令需要先[从源码安装](../README.zh-CN.md#从源码运行)，再在仓库根目录用虚拟环境中的 Python 运行。可在设置里接入兼容的 AI 模型服务，离线演示也可独立运行。

## Windows 专注悬浮窗试用

便携版双击 `IntentAware.exe`，源码版双击仓库根目录的 `start.bat`。两种方式都默认打开带有 **开始专注** 的工作台。直接点最小化也会显示置顶信号灯。首次启动时，单纯最小化不会开始自动截图。

如需使用独立的测试数据目录，可在 Windows PowerShell 中运行以下命令。

```powershell
.\start.bat --data-dir .\vision-test
```

1. 填写主任务和下一步，在工作台右上角点 **开始专注**。默认自动识别，也可在按钮旁切换为手动截图。进入专注后会出现置顶信号灯。按住灯面或文字可拖动，点击查看详情。右侧的铅笔图标打开主任务修正，对话图标打开委托页。
2. 在专注详情选择显示器。手动模式可点 **2 秒后截图**，或使用当时显示的快捷键。默认 `Ctrl+Alt+F8`，可在 **设置 → 整屏视觉识别 → 截图快捷键** 修改。
   自动模式会检查首个稳定窗口和窗口切换。标题明确匹配主任务时，程序直接在本机判断，详情里只显示任务和依据。需要视觉判断时，自动上传的图像最长边为 1280 像素，自动请求至少间隔 8 秒。窗口标题没变但正文明显变化时，程序会等画面稳定 2 秒，同一窗口因此发起的请求至少间隔 15 秒。打开详情会暂停取样。

   分析失败时，在 **专注详情** 里核对截图。点 **重试分析** 会重新发送这张截图。要分析新页面，请重新截图。
3. 在 **设置 → AI 模型** 选择支持图片的模型并授权发送截图。视觉识别和后台委托可共用一个模型，也可单独配置。 [详细步骤](#配置-ai-模型)
4. 绿灯表示推进主任务，黄灯表示必要准备，红灯表示可能分神。红灯出现时有一次光晕提醒，可在 **设置 → 专注提醒** 关闭提示音或调整无操作提醒时间，默认为 5 分钟。静止提醒只在前台窗口和画面持续不变且系统没有键鼠输入时触发，画面比对和键鼠计时都在本机进行。
5. 在 **设置 → 识别白名单** 每行填一个程序名，例如 `Code.exe`。保存后立即生效。空列表不限制；非空时，手动和自动截图都要求白名单中的程序在前台。截图仍包含选定显示器的全部可见窗口。
6. 首次启动默认使用英文，已有语言偏好会保留。可在 **Settings → Interface language**（设置 → 界面语言）选择 **Simplified Chinese** 或 **English**，重启应用后生效。通过命令行传入的 `--lang` 会覆盖该次启动的语言。
7. 在 **设置 → 外观** 切换浅色或深色主题，选择立即生效。

## 配置 AI 模型

1. 在 **设置 → AI 模型** 点 **配置委托模型** 或 **配置视觉模型**。填写服务地址和服务要求的 API key。Windows 会加密保存密钥，其他平台在重启后需要重新填写密钥。
2. 点击 **读取模型**，输入部分名称即可筛选。选择后可查看服务声明的图片输入和原生联网能力。仅文本模型无法勾选 **也用于视觉识别**。若服务不提供模型列表，可以直接输入模型 ID。
3. 要共用同一个模型，勾选 **也用于视觉识别** 或 **也用于后台委托**。首次启用视觉识别时会确认截图和任务信息的发送地址。可点击 **恢复默认模型** 清除对应配置。

服务需要支持 OpenAI 兼容的 Chat Completions 接口。可参考 [Gemini](https://ai.google.dev/gemini-api/docs/openai)、[Claude](https://platform.claude.com/docs/en/api/openai-sdk) 和 [本地 Ollama](https://docs.ollama.com/api/openai-compatibility) 的接入说明。若要使用已登录的 Codex，也可从其专用设置读取模型。

## 从悬浮窗委托给 AI 助手

1. 确认已经[配置委托模型](#配置-ai-模型)。点悬浮窗右侧的对话图标打开委托页。自定义 API 可在主任务右侧选择检索方式，工作台里也有同一入口。
2. 输入问题并点 **提交委托**，再点 **收起** 或按 Esc 返回信号灯。助手会在后台处理问题。对话图标上的省略号表示处理中，数字表示待交付或尚未查看的答案数量，感叹号表示有失败的请求。点击图标直接定位到对应记录。
3. 默认 **D** 条件完成后显示「待交付」。点 **到达检查点** 可取回已完成的答案，也可以选择 **提前查看**。**I** 条件完成后立即展示答案。处理中可点 **取消委托**。
4. 点击 **展开阅读** 查看原问题、答案和来源。自定义 API 委托会保留提交时的模型和检索方式。按 Esc 返回列表，再按一次收起面板。未提交的草稿会保留到本次运行结束。

| 自定义 API 检索方式 | 提交后会发生什么 |
| --- | --- |
| 普通问答（默认） | 向所选模型提交问题，应用不额外发起搜索。 |
| 模型联网 | 请求模型服务检索并提供来源，可能产生额外费用。应用读取服务返回的引用信息，最多展示两条公开链接。 |
| 网页检索 | 应用将问题发给 DuckDuckGo，必要时使用维基百科。提取最多两份公开网页的正文片段，交给所选模型生成带引用的回答。每次提交后恢复普通问答。 |

模型列表明确标注不支持联网时，选择 **模型联网** 会显示红字并阻止提交。服务未声明能力时，以实际请求结果为准。若接口拒绝联网或没有返回带来源的答案，点 **重新编辑** 取回问题，再选择 **网页检索** 或 **普通问答**。应用不会自动把失败的请求转发给其他搜索服务。

模型联网使用服务商提供的引用，网页检索还会逐条比对模型提供的原文摘录。摘录匹配只能确认文字出现在网页里。重要结论仍应点击来源编号查看上下文。网页检索需要模型能按提示返回 JSON。独立配置搜索服务的命令行模式见[接入分类器或委托执行器](#接入分类器或委托执行器)。

## 委托历史与重启恢复

日常模式默认在本机 SQLite 数据库保存已完成的委托，包括问题、答案、来源链接、模型、检索方式和时间。正文以明文存储，不随实验事件导出。应用不会把历史记录自动附在新问题里。

- 重新启动后，委托页恢复当前主任务最近 5 条已交付答案和所有待交付委托。待交付的正文和链接仍需点击 **到达检查点** 或 **提前查看** 才会显示。
- 在工作台或悬浮窗的 **委托 → 历史** 中，可按任务名、问题、答案或模型搜索所有任务已交付的记录。点击来源编号打开链接。点击 **删除** 并确认后，这条记录也会从当前任务的列表移除。
- 在 **设置 → 委托历史** 中关闭本机保存后，之后完成的委托只保留到本次运行结束。已有记录仍可查阅。取消一条待交付委托会移除它的暂存答案。
- 退出时还在运行的委托会取消，重启不会重新发起请求。失败、已取消的请求和未提交草稿不进入历史。升级前未保存的答案无法补回。

## 自动识别的日常使用

1. 运行 `python -m intentaware`，打开工作台。Windows 使用系统原生前台窗口接口；Linux X11 需要 `xprop`。macOS、Wayland 或无法读取窗口的环境会显示不可用原因，可继续使用手动输入。
2. 切到 VS Code、Word 或带有具体页面标题的浏览器，停留几秒，再回到工作台。没有已保存任务且观察信息足够时，「当前主任务」会自动生成；已有任务则继续保留。工作台同时显示当前活动、识别来源和分类理由。
3. 如任务或下一步不正确，点击 **修正**，编辑后点击 **保存修正**。已确认进度仅填写自己确实完成的内容；应用不会从窗口切换推断已完成工作。标题信息不足时，也通过这个入口补充任务。
4. 继续在其他窗口工作，当前活动会自动更新。新任务建议会显示建议的下一步，只有点击 **切换到此任务** 才会更换主任务。点 **暂不切换** 后，本次启动期间处理同一主任务时会隐藏这条建议，其他建议仍可出现。信息不足或带有休闲、购物线索的浏览器标题只用于观察活动。
5. 需要停止观察时点击 **暂停识别**，之后可点击 **恢复识别**。在「设置」中可 **排除当前应用**，或在排除列表中每行填写一个应用名称后 **保存排除列表**。暂停状态与排除设置会保留到下次启动。

「修正」会更新同一个任务并保留其支线。修正自动识别或采用过的任务后，原识别结果不会再被提示为新任务。采用新任务建议会建立新任务；旧支线仍归属于旧任务，当前页面只显示当前任务的支线。切换前需等待活动分析结束，并先查看或取消尚未结束的委托。

在 P、I 或 D 条件下，可在工作台的判断结果旁点击 **暂存为支线**。如果结果来自手动补充，会保存那段补充文字。在 I 或 D 条件下，还可以在「支线与恢复」选中一条记录，点击 **带入委托**，把笔记带入问题输入框再编辑和提交。

工作台只利用应用名称和标题，无法知道页面或文档的完整含义。打开自身窗口、标题为空、隐私窗口或被排除应用时，可能没有可用观察；这不会清除已保存任务。

### 手动模式与平台限制

用 `python -m intentaware --manual` 以识别暂停状态启动；需要时可从界面开启。点击 **修正** 保存任务，在 **手动补充活动** 中描述活动，再点击 **分析这段活动**。这是 macOS、Wayland 和其他无法采集前台窗口的环境的可用流程。

## 跑通模拟观察与离线委托

可按[离线演示步骤](MVP_DEMO.md)体验暂存支线、任务恢复和检查点交付。

使用独立目录演示，避免改变日常任务：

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

[项目首页](../README.md) · [认领任务](WORKSTREAMS.md)
