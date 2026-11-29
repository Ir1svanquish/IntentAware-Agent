"""English text for the desktop app and its feedback."""

ENGLISH = {
    # Visual recognition preview
    "专注悬浮窗": "Focus indicator",
    "可能分神": "Possible detour",
    "正在分析": "Analyzing",
    "专注监测": "Monitoring",
    "手动待命": "Manual",
    "视觉模型": "Vision model",
    "打开工作台": "Open workbench",
    "展开内容": "Panel content",
    "等待分析": "Ready to analyze",
    "模型就绪": "Vision model ready",
    "可配置视觉模型，或把截图发到 ChatGPT 试判。":
        "Configure a vision model or share a screenshot with ChatGPT to try it.",
    "模型地址": "Model endpoint",
    "模型名称": "Model name",
    "允许视觉分析": "Allow screenshot analysis",
    "启用后，试用版会将选定显示器截图和主任务发送到 {0}。自动模式也适用。你同意吗？":
        "Allow this preview to send screenshots of the selected display and your task to {0}, including in automatic mode?",
    "先在工作台填写主任务。": "Set a main task in the workbench first.",
    "截图待分析": "Screenshot ready for analysis",
    "视觉分析暂不可用": "Visual analysis unavailable",
    "检查模型地址、密钥及模型是否支持图像。":
        "Check the model endpoint, key, and image support.",
    "模型地址需要 HTTPS 或本机 HTTP 地址。": "Use HTTPS or a loopback HTTP endpoint.",
    "请输入支持图像输入的模型名。": "Enter the name of a vision-capable model.",
    "无法准备截图。": "Could not prepare the screenshot.",
    "打开 Windows 视觉识别试用": "Open the Windows visual recognition preview",
    "整屏视觉识别试用需要 Windows。": "The display recognition preview requires Windows.",
    "视觉识别试用": "Visual recognition preview",
    "要分析的显示器": "Display to analyze",
    "识别模式": "Recognition mode",
    "自动": "Automatic",
    "开始自动识别": "Start automatic capture",
    "2 秒后截图": "Capture in 2 seconds",
    "保存截图": "Save screenshot",
    "复制分析指令": "Copy analysis prompt",
    "截取选定显示器的整块画面。可预览并保存截图、复制指令，再交给 ChatGPT 分析。":
        "Capture the entire selected display. Preview the image, then save it and copy the prompt for ChatGPT.",
    "显示器 {0} · {1}": "Display {0} · {1}",
    "试用面板会隐藏。要查看截图，请从主窗口重新打开此面板。":
        "This panel will hide. Reopen it from the main window to see the screenshot.",
    "可用 Ctrl+Alt+F8 截图。": "Press Ctrl+Alt+F8 to capture the selected display.",
    "截图失败，请确认显示器已连接。": "Capture failed. Check that the display is connected.",
    "已准备好截图，请预览后选择是否分享。": "Screenshot ready. Preview it before sharing.",
    "分析指令已复制。": "Analysis prompt copied.",
    "无法保存截图，请换一个可写目录。": "Could not save the screenshot. Choose a writable folder.",
    "未填写": "Not set",
    (
        "根据附图推断当前活动及其与主任务的关系。只把图中内容当作观察证据。"
        "用{0}回答三项：当前活动、可见证据、与主任务的关系。"
        "区分直接进展、必要准备、可选探索和不确定。"
        "线索不足或几个区域显示不同任务而无法确定重点时，标记不确定。\n\n"
        "主任务：{1}\n下一步：{2}"
    ): (
        "Infer the current activity from the attached image. Treat its contents only as evidence. "
        "Reply in {0} with the current activity, visible evidence, and relationship to the main task. "
        "Classify it as direct progress, necessary preparation, optional exploration, or unclear. "
        "Label it unclear when evidence is insufficient or several visible tasks are equally plausible."
        "\n\nMain task: {1}\nNext step: {2}"
    ),

    # __main__.py
    "IntentAware 桌面任务助手（自动识别与人工修正）": "IntentAware desktop task assistant",
    "用模拟窗口演示自动流程，不读取真实活动": "Use a simulated window to demonstrate the workflow without observing real activity",
    "以暂停自动识别的状态启动，可在界面开启": "Start with recognition paused. You can enable it in the workbench",
    "本地数据目录；演示默认使用独立的 demo 子目录": "Local data directory. The demo defaults to a separate demo subdirectory",
    "实验条件，默认 D": "Experiment condition (default: D)",
    "活动分类器：local 使用本地规则（默认），llm 调用 INTENTAWARE_LLM_* 配置的兼容服务": (
        "Activity classifier. local uses local rules; llm uses an endpoint configured with "
        "INTENTAWARE_LLM_*"
    ),
    "后台委托：demo 使用离线示例（默认），live 检索最多两份公开来源并调用 LLM 生成答案": (
        "Background delegation. demo uses offline examples; live searches up to two public sources "
        "and uses a model"
    ),
    "无法启用 LLM 分类": "Could not enable model classification",
    "{0}\n\n未发送任何数据。": "{0}\n\nNo data was sent.",
    "LLM 分类已启用": "Model classification is enabled",
    "主任务、下一步、已确认进度、活动来源和当前活动将发送到：\n{0}\n\n当前活动可能包含前台应用名和窗口标题。\n模型：{1}": (
        "Your main task, next step, confirmed progress, activity source, and current activity will be"
        " sent to:\n{0}\n\nThe activity may include the foreground app name and window title.\nModel: {1}"
    ),
    "无法启用实时公开检索委托": "Could not enable live delegation",
    "实时异步委托已启用": "Live delegation is enabled",
    (
        "模型端点：{0}（模型：{1}）\n用模型整理时会发送输入的问题及补充的澄清。\n确认委托后，问题才会发给检索提供方 {2}，最多抓取 {3} 份候选来源。\n"
        "经确认的委托内容和网页摘录会发给模型。委托流程不会自动读取主任务标题、窗口观察或数据库历史。"
    ): (
        "Model endpoint: {0} (model: {1})\nPreparing a request with the model sends your question and "
        "any clarification you enter.\nAfter you confirm, the question goes to {2}. The app attempts "
        "to retrieve up to {3} candidate sources.\nThe confirmed request and page excerpts go to the "
        "model. Delegation does not automatically read your main task title, window activity, or "
        "database history."
    ),
    "无法启动": "Could not start",
    "无法打开本地数据目录：\n{0}\n\n{1}": "Could not open the local data directory:\n{0}\n\n{1}",
    "数据目录正在使用": "Data folder is in use",
    "此数据目录已在另一个 IntentAware 窗口中打开。请切回原窗口，或用 --data-dir 指定另一个目录。\n\n{0}": (
        "This data folder is already open in another IntentAware window. Switch back to that "
        "window or use --data-dir to select a different folder.\n\n{0}"
    ),
    "无法为数据库创建启动锁，请检查目录的写入权限。": "Could not lock the database. Check write access to the data folder.",
    # activity/monitor.py
    "切换到工作窗口，停留几秒后自动识别。": "Switch to a work window and stay there for a few seconds to identify the task.",
    "自动识别已暂停，可随时恢复。": "Automatic recognition is paused. You can resume it at any time.",
    "前台采集模块返回的数据无效。": "The foreground observer returned invalid data.",
    "正在使用 IntentAware，显示最近一次识别的活动。": "IntentAware is in the foreground. Showing your last recognized activity.",
    "当前窗口已跳过识别，不显示或保存相关活动。": "This window was excluded from recognition. Its activity is neither shown nor saved.",
    "当前应用已加入排除列表。": "This application is on the exclusion list.",
    "等待可读取的工作窗口，显示最近一次活动。": "Waiting for a readable work window. Showing your last activity.",
    "暂时无法识别，可点击修正手动设置任务。": "Recognition is temporarily unavailable. Choose Edit task to enter a task manually.",
    "正在自动识别，任务可随时修正。": "Recognizing activities automatically. You can edit the task at any time.",
    "正在观察当前窗口，短暂切换不会改变任务。": "Observing the current window. A brief switch will not change your task.",
    "任务识别模块没有返回建议。": "The task recognizer did not return a suggestion.",
    "窗口信息不足，可以点击修正补充任务。": "The window offers limited clues. Choose Edit task to add more detail.",
    "暂时未能读取当前窗口，稍后会自动重试。": "Could not read the current window. The app will try again shortly.",
    "自动识别已暂停，当前任务已保留。": "Automatic recognition is paused. Your current task is unchanged.",
    "当前没有可切换的任务建议。": "There is no task suggestion to switch to.",
    "尚未识别到应用，请在排除列表中填写应用名称。": "No application has been recognized yet. Add its name to the exclusion list.",
    # activity/observer.py
    "已跳过隐私窗口或密码管理器。": "Private windows and password managers are skipped.",
    "当前没有前台窗口。": "There is no foreground window.",
    "暂时无法识别前台应用。": "Could not identify the foreground application.",
    "无法读取前台应用名称，已跳过本次采集。": "Could not read the foreground application name. This observation was skipped.",
    "窗口标题过长，已跳过本次采集。": "The window title is too long. This observation was skipped.",
    "当前窗口没有可用于识别的标题。": "The current window has no title suitable for recognition.",
    "前台窗口正在切换。": "The foreground window is changing.",
    "暂时无法读取 Windows 前台窗口，请稍后重试。": "Could not read the Windows foreground window. Try again shortly.",
    "X11 窗口管理器未提供前台窗口信息。": "The X11 window manager did not provide foreground window details.",
    "窗口未提供进程标识，已跳过本次采集。": "The window did not provide a process ID. This observation was skipped.",
    "窗口未提供应用名称，已跳过本次采集。": "The window did not provide an application name. This observation was skipped.",
    "暂时无法读取 X11 前台窗口，请检查显示会话和 xprop。": "Could not read the X11 foreground window. Check your display session and xprop.",
    "Windows 前台窗口接口不可用，可继续手动填写任务。": "The Windows foreground window API is unavailable. You can enter a task manually.",
    "Wayland 暂不支持前台窗口识别，可继续手动填写任务。": (
        "Foreground window recognition is unavailable on Wayland. You can enter a task manually."
    ),
    "未检测到 X11 显示会话，可继续手动填写任务。": "No X11 display session was found. You can enter a task manually.",
    "X11 识别需要 xprop；安装后重启应用，或继续手动填写任务。": (
        "X11 recognition requires xprop. Install it and restart the app, or enter a task manually."
    ),
    "macOS 暂未接入前台窗口识别，可继续手动填写任务。": "Foreground window recognition is unavailable on macOS. You can enter a task manually.",
    "当前平台暂不支持前台窗口识别，可继续手动填写任务。": (
        "Foreground window recognition is unavailable on this platform. You can enter a task "
        "manually."
    ),
    # delegation/agent.py
    "委托任务已取消。": "The delegation was canceled.",
    "[{0}] 标题：{1}\n链接：{2}\n正文摘录：{3}": "[{0}] Title: {1}\nLink: {2}\nPage excerpt: {3}",
    "未检索到相关的公开来源，暂不生成无依据回答。": "No relevant public sources were found for this request.",
    "围绕问题本身，基于有限公开来源作答": "Answer the question using the available public sources.",
    "简短结论、依据及未解决点": "A brief conclusion, supporting evidence, and open questions",
    "回答引用未通过公开来源核验，已拦截无依据输出。": (
        "Could not verify the citations against the retrieved public sources. No answer was "
        "delivered."
    ),
    "- [来源 {0}] {1}": "- [Source {0}] {1}",
    "已核对的原文摘录\n{0}": "Verified excerpts\n{0}",
    "未解决的部分（模型整理）\n{0}": "Open questions (suggested by the model)\n{0}",
    "引用核验说明\n- 已过滤 {0} 条未能核实的引用。": "Citation check\n- Unverified citations removed: {0}.",
    "模型返回的 citations 必须是数组。": "The model must return citations as an array.",
    "模型返回的 unresolved 必须是数组。": "The model must return unresolved as an array.",
    # delegation/config.py
    "{0} 必须是 {1} 之一，当前为 {2!r}。": "{0} must be one of {1}. Received {2!r}.",
    "{0} 必须是 http(s) 地址，当前为 {1!r}。": "{0} must be an HTTP(S) URL. Received {1!r}.",
    "启用 tavily 检索时必须设置 {0}。": "Set {0} to enable Tavily search.",
    "{0} 必须是数字，当前为 {1!r}。": "{0} must be a number. Received {1!r}.",
    "{0} 不能小于 {1:g}，当前为 {2}。": "{0} must be at least {1:g}. Received {2}.",
    "{0} 不能大于 {1:g}，当前为 {2}。": "{0} must be at most {1:g}. Received {2}.",
    # delegation/demo.py
    "演示延迟不能小于零。": "The demo delay must be zero or greater.",
    "请输入需要委托的问题。": "Enter a question to delegate.",
    "任务已取消。": "The task was canceled.",
    "离线演示 · 预置公开文档摘录\n\n{0}": "Offline demo · Saved excerpt from public documentation\n\n{0}",
    "离线委托演示\n\n已接收问题：{0}\n\n后台任务已经完成，主窗口在等待期间仍可继续操作。\n本次展示后台处理和交付时机。联网委托可通过 --delegator live 启用。": (
        "Offline delegation demo\n\nQuestion: {0}\n\nThe background job finished. The workbench stays "
        "usable while it runs.\nThis example demonstrates background processing and delivery timing. "
        "Use --delegator live for online delegation."
    ),
    # delegation/formulator.py
    "请补充具体想查询的对象、工具名称或上下文，避免检索范围过宽。": "What specific topic, tool, or context should the search cover?",
    "问题中包含“这个/它”等指代词，请补充具体的工具、文档或比较维度。": "Which tool, document, or comparison criteria do you mean?",
    "{0}（补充：{1}）": "{0} (clarification: {1})",
    "结合补充说明「{0}」，核查最多两份公开来源": "Use this note to guide the search: “{0}”. Check up to two public sources.",
    "围绕与「{0}」相关的当前疑问，核查最多两份公开来源": "Focus on the current question about “{0}”. Check up to two public sources.",
    "（未设置）": "(not set)",
    "（无）": "(none)",
    # delegation/models.py
    "问题：{0}": "Question: {0}",
    "处理范围：{0}": "Scope: {0}",
    "期望输出：{0}": "Expected output: {0}",
    "委托问题不能为空。": "The delegation question cannot be empty.",
    # delegation/prompts.py
    "Prompt {0} 缺少占位符：{1}": "Prompt {0} is missing a value for {1}.",
    "找不到 Prompt 模板：{0}": "Prompt template not found: {0}",
    "Prompt {0} 缺少段落：{1}": "Prompt {0} is missing sections: {1}",
    # delegation/retriever.py
    "已拦截指向非公开地址的重定向。": "A redirect to a non-public address was blocked.",
    "公开检索只允许连接公网地址。": "Public search can only connect to public IP addresses.",
    "公开检索连接超时。": "The public search connection timed out.",
    "公开检索只允许请求公开 HTTP(S) 地址。": "Public search only allows public HTTP(S) URLs.",
    "{0}超过 {1:g} 秒未响应。": "{0} did not respond within {1:g} seconds.",
    "{0}返回 HTTP {1}。": "{0} returned HTTP {1}.",
    "{0}失败，请检查网络连接。": "{0} failed. Check your network connection.",
    "公开搜索请求": "Public search",
    "维基百科检索": "Wikipedia search",
    "维基百科检索返回了无法解析的数据。": "Wikipedia returned a response that could not be read.",
    "Tavily 鉴权失败（HTTP {0}），请检查搜索密钥。": "Tavily authentication failed (HTTP {0}). Check your search API key.",
    "Tavily 搜索请求": "Tavily search",
    "Tavily 返回了非 JSON 数据。": "Tavily did not return JSON.",
    "检索问题不能为空。": "The search query cannot be empty.",
    # delegation/verifier.py
    "未知来源编号 {0}": "Unknown source ID {0}",
    "(空)": "(empty)",
    "来源 {0} 的引用摘录未能在检索原文中核实": "The excerpt for source {0} could not be verified in the retrieved text.",
    # memory/resume.py
    "继续任务：{0}": "Resume task: {0}",
    "已确认进度：{0}": "Confirmed progress: {0}",
    "已确认进度：尚未记录；可在“修正”中补充。": "Confirmed progress: Nothing recorded yet. Use Edit task to add progress.",
    "下一步：{0}": "Next step: {0}",
    "请先在“修正”中填写一个具体的下一步操作。": "Use Edit task to enter a concrete next step.",
    "已暂存 {0} 条支线，先完成下一步，再按需查看。": "Detours saved: {0}. Finish the next step before returning to them.",
    # memory/store.py
    "事务中的写入失败，所有变更已撤销。": "A write in this transaction failed. All changes were rolled back.",
    "任务目标不能为空。": "The task goal cannot be empty.",
    "支线笔记不能为空。": "The detour note cannot be empty.",
    "链接和用途必须是文字。": "The link and purpose must be text.",
    "请输入完整的 http:// 或 https:// 链接，或将链接留空。": "Enter a full http:// or https:// link, or leave the field blank.",
    "找不到当前任务的这条支线记录。": "Could not find this detour for the current task.",
    "请选择其他路径，以保留本地数据库。": "Choose a different path to protect the local database.",
    # nlp/classifier.py
    "活动描述不能为空。": "The activity description cannot be empty.",
    "回退本地规则：{0}": "Using local rules instead: {0}",
    "（未填写）": "(not provided)",
    "窗口观察": "Foreground window observation",
    "用户描述": "User description",
    "模型返回的 label 为空或不是字符串。": "The model must return a nonempty label string.",
    "模型返回了未知的活动类别：{0!r}。": "The model returned an unknown activity label: {0!r}.",
    # nlp/config.py
    "{0} 不能为空。": "{0} cannot be empty.",
    "使用默认服务商时必须设置 {0}；如需本地模型，请同时设置 {1}。": "Set {0} to use the default provider. To use a local model, set {1}.",
    # nlp/demo.py
    "规则演示：活动描述包含你为当前目标设定的下一步。": "Demo rules: The activity description includes the next step for this goal.",
    "继续执行下一步：{0}": "Continue with the next step: {0}",
    "规则演示：检测到“{0}”，{1}。": "Demo rules: Detected “{0}”. {1}.",
    "规则演示：描述中的信息不足以判断活动如何帮助“{0}”。": "Demo rules: There is not enough detail to tell how this activity supports “{0}”.",
    "补充活动会带来的具体结果，然后对照下一步：{0}": "Describe what this activity will produce, then compare it with your next step: {0}",
    # nlp/fields.py
    "模型返回的 {0} 为空或不是字符串。": "The model must return {0} as a nonempty string.",
    # nlp/goal.py
    "请先写下一句目标描述。": "Enter a short description of your goal.",
    "模型返回了未知的置信度：{0!r}。": "The model returned an unknown confidence level: {0!r}.",
    # nlp/llm.py
    "模型返回": "Model response",
    "模型服务鉴权失败（HTTP {0}），请检查 {1}。": "Model authentication failed (HTTP {0}). Check {1}.",
    "模型服务返回 HTTP {0}。": "The model service returned HTTP {0}.",
    "模型服务在 {0:g} 秒内没有响应。": "The model service did not respond within {0:g} seconds.",
    "无法连接模型服务，请检查网络或 INTENTAWARE_LLM_BASE_URL。": (
        "Could not reach the model service. Check your connection and INTENTAWARE_LLM_BASE_URL."
    ),
    "模型请求失败：重试次数已用尽。": "The model request failed after all retry attempts.",
    "FakeLLMClient 没有剩余预设响应。": "FakeLLMClient has no remaining responses.",
    "FakeLLMClient 的预设响应必须是字典。": "FakeLLMClient responses must be dictionaries.",
    "模型服务没有返回 JSON 响应。": "The model service did not return JSON.",
    "模型服务返回了非对象 JSON。": "The model service returned JSON that was not an object.",
    "模型服务返回中没有 choices。": "The model response has no choices.",
    "模型返回内容为空。": "The model returned no content.",
    "模型返回的不是合法 JSON，可能被截断或包含额外说明。": "The model response was not valid JSON. It may be incomplete or contain extra text.",
    "模型返回的 JSON 顶层必须是对象。": "The top-level model response must be a JSON object.",
    # nlp/local.py
    "隐私窗口已排除。": "A private window was excluded.",
    "标题包含休闲或购物线索，暂时仅记录为当前活动。": "The title suggests leisure or shopping. It is shown as your current activity only.",
    "本地规则：应用和窗口标题中的任务线索不足，等待更明确的窗口或你的补充。": (
        "Local rules: The application name and window title offer too few clues. Try a more "
        "descriptive window or add context."
    ),
    "继续开发「{0}」": "Continue developing “{0}”",
    "确认 {0} 的修改目标，并继续处理": "Identify the changes needed in {0} and continue working.",
    "撰写「{0}」": "Write “{0}”",
    "确认「{0}」要完善的段落，并继续编辑": "Identify which section of “{0}” needs work and continue editing.",
    "阅读「{0}」": "Read “{0}”",
    "阅读「{0}」并记下当前需要的要点": "Read “{0}” and note the key points you need.",
    "查阅「{0}」": "Review “{0}”",
    "明确当前页面要解决的问题，并记录有用的信息": "Identify what this page should help you answer and note any useful information.",
    "本地规则：根据前台应用与窗口标题识别为{0}上下文；未读取内容，任务可随时修正。": (
        "Local rules: The foreground application and title suggest a {0} task. You can edit the task "
        "at any time. Window contents were not read."
    ),
    "规则演示：": "Demo rules: ",
    "本地规则：": "Local rules: ",
    "对照当前下一步：{0}": "Compare with the current next step: {0}",
    "补充一个具体的下一步，帮助判断活动与目标的关系。": "Add a concrete next step to help assess how this activity relates to your goal.",
    "本地规则：窗口中的项目或文件与当前目标相符，可能正在处理主线；未验证修改或实际进度。": (
        "Local rules: The project or file in this window matches your current goal. You may be "
        "working on the main task, but actual edits and progress have not been verified."
    ),
    "本地规则：窗口主题与设定的阅读下一步相符；未验证阅读进度。": (
        "Local rules: The window topic matches your planned reading step. Reading progress has not "
        "been verified."
    ),
    "本地规则：页面或文档主题与当前目标相符，可能是在查阅所需资料；未验证具体用途。": (
        "Local rules: The page or document topic matches your current goal. You may be gathering "
        "material, but the exact purpose is unclear."
    ),
    "本地规则：标题含休闲或购物线索，未找到与当前目标的明确关联，可能是可稍后处理的支线。": (
        "Local rules: The title suggests leisure or shopping without a clear link to your goal. This "
        "may be a detour you can return to later."
    ),
    "本地规则：仅凭当前应用与窗口标题，无法确定这项活动如何帮助主目标；你可以补充或修正。": (
        "Local rules: The application name and window title are insufficient to assess how this "
        "activity supports your goal. You can add context or edit the task."
    ),
    # nlp/schema.py
    "{0}不符合约定结构：{1}。": "{0} does not match the expected structure: {1}.",
    "不支持的约束类型 {0}": "Unsupported constraint type {0}",
    "应为 {0}": "Expected {0}",
    "取值不在允许范围内": "Value is outside the allowed range",
    "缺少字段 {0}": "Missing field {0}",
    "字段 {0}：{1}": "Field {0}: {1}",
    "第 {0} 项：{1}": "Item {0}: {1}",
    "内容过短或为空": "The content is too short or empty",
    # session.py
    "当前工作台已关闭，请重新启动应用。": "The workbench is closed. Restart the app.",
    "正在等待自动识别任务，也可点击“修正”设置当前任务。": "Waiting to recognize a task. Choose Edit task to set one manually.",
    "请先查看或取消当前任务的委托，再切换到新任务。": "View or cancel the current task's delegation before switching to a new task.",
    "目标不能为空，请写下这次要完成的任务。": "Enter a goal for this task.",
    "任务来源无效。": "Invalid task source.",
    "请等待当前活动分析完成后再切换实验条件。": "Wait for activity analysis to finish before switching conditions.",
    "请先查看或取消尚未结束的委托，再切换实验条件。": "View or cancel unfinished delegations before switching conditions.",
    "请先输入当前活动或粘贴上下文。": "Describe the current activity or paste some context.",
    "分类模块返回了不符合约定的数据。": "The classifier returned an invalid result.",
    "已有活动正在分析，请稍候。": "An activity is already being analyzed. Please wait.",
    "G 条件仅启用目标与活动分析，请切换到 P、I 或 D 记录偏离。": (
        "Condition G provides goal and activity analysis. Switch to P, I, or D to record detours."
    ),
    "请输入要暂存的内容。": "Enter something to save as a detour.",
    "当前实验条件未启用支线记忆。": "Detour storage is unavailable in this condition.",
    "当前实验条件未启用偏离记录。": "Recording detours is unavailable in this condition.",
    "找不到这条偏离记录，请重新选择。": "Could not find this detour. Select it again.",
    "当前实验条件未启用恢复提示。": "Recovery suggestions are unavailable in this condition.",
    "当前 G 条件未启用任务恢复。": "Task resumption is unavailable in condition G.",
    "请先在工作台设置主任务，再查看恢复提示。": "Set a main task in the Workbench before viewing recovery suggestions.",
    "恢复提示已暂停，仍可点击“恢复主任务”手动查看。": "Recovery suggestions are paused. You can still select Resume main task.",
    "本条恢复提示已忽略；更新任务或进度后将提供新的提示，也可手动查看。": (
        "This suggestion was dismissed. Update the task or progress for a new suggestion, or choose "
        "Resume main task to see it now."
    ),
    "当前实验条件未启用任务恢复。": "Task resumption is unavailable in this condition.",
    "异步委托仅在 I、D 条件下启用。": "Background delegation is available only in conditions I and D.",
    "委托模块没有返回有效的答案。": "The delegation service did not return a valid answer.",
    "委托结果最多包含两份来源。": "A delegation result can contain at most two sources.",
    "来源必须使用 Source(title, url) 格式，且标题和链接不能为空。": (
        "Each source must have a nonempty title and URL in Source(title, url) format."
    ),
    "找不到这项委托，请重新选择。": "Could not find this delegation. Select it again.",
    "当前实验条件未启用委托检查点。": "Delegation checkpoints are unavailable in this condition.",
    "当前实验条件未启用委托查看。": "Delegation results are unavailable in this condition.",
    "答案尚未就绪，或这项委托已经取消、失败。": "The answer is still pending, or the delegation was canceled or failed.",
    # ui/window.py
    "IntentAware · 任务工作台": "IntentAware · Workbench",
    "自动识别状态": "Recognition status",
    "暂停识别": "Pause recognition",
    "操作反馈": "Status message",
    "    让注意力回到眼前的任务": "    Stay with the task at hand",
    "    工作空间": "    WORKSPACE",
    "    偏好与工具": "    TOOLS & PREFERENCES",
    "演示模式": "Demo mode",
    "LLM 分类模式": "Model classification",
    "本地工作空间": "Local workspace",
    "    活动文本发送到模型端点": "    Activity sent to the model",
    "    窗口标题在本机处理": "    Window titles stay local",
    "当前主任务": "Current main task",
    "修正": "Edit task",
    "接下来": "Up next",
    "发现另一项可能的任务": "Another possible task",
    "暂不切换": "Keep current task",
    "切换到此任务": "Switch to this task",
    "当前活动": "Current activity",
    "识别到的活动": "Recognized activity",
    "与主任务的关系": "How it relates to your task",
    "活动分类结果": "Activity classification",
    "暂存此活动": "Save this activity",
    "手动补充活动": "Add activity details",
    "标题线索不足时，补充你正在做的事情。": "Describe what you are doing when the title is unclear.",
    "活动描述": "Activity description",
    "分析这段活动": "Analyze activity",
    "暂存为支线": "Save as detour",
    "你希望完成什么？": "What do you want to finish?",
    "下一项可以着手的具体动作": "A concrete action you can take next",
    "只写下已经完成并确认的进度": "Record progress you have already made and confirmed",
    "主任务": "Main task",
    "下一步": "Next step",
    "已确认进度（可选）": "Confirmed progress (optional)",
    "保存修正": "Save changes",
    "取消": "Cancel",
    "当前 G 条件未启用支线记忆。可在“实验与记录”中切换条件。": "Detours are unavailable in condition G. Change conditions in Experiments & Logs.",
    "暂存的活动": "Saved activities",
    "已暂存支线": "Saved detours",
    "目前没有支线\n\n在工作台点击“暂存此活动”，把临时想法留到稍后。": (
        "No detours yet\n\nSelect Save this activity in the Workbench to revisit an idea later."
    ),
    "新增支线": "New detour",
    "编辑选中支线": "Edit selected detour",
    "删除选中支线": "Delete selected detour",
    "支线内容": "Detour details",
    "https://…（可留空）": "https://… (optional)",
    "为什么保存它，准备什么时候再看？（可留空）": "Why save this, and when should you return to it? (optional)",
    "笔记": "Note",
    "链接": "Link",
    "用途": "Purpose",
    "保存支线": "Save detour",
    "取消编辑": "Cancel editing",
    "接回主任务": "Return to the main task",
    "任务恢复提示": "Recovery suggestion",
    "恢复主任务": "Resume main task",
    "忽略本条提示": "Dismiss this suggestion",
    "暂停恢复提示": "Pause suggestions",
    "当前条件未启用委托。可在“实验与记录”中切换到 I 或 D。": "Delegation is unavailable in this condition. Switch to I or D in Experiments & Logs.",
    "交给后台的问题": "Question for the background worker",
    "公开检索 · LLM": "Online search · LLM",
    "离线演示": "Offline demo",
    "先整理可编辑请求，确认后再检索最多两份公开来源。": (
        "Prepare a request you can edit. After confirmation, the app searches up to two public "
        "sources."
    ),
    "当前使用离线示例回答，用于验证委托与交付流程。": "This mode uses offline examples to demonstrate background processing and delivery.",
    "点击「用模型整理」或按回车会向配置的模型发送输入的问题。补充澄清时也会发送所填内容。": (
        "Selecting Draft with model or pressing Enter sends the question to the configured model. Any"
        " clarification you submit is also sent."
    ),
    "例如：被打断后，怎样更快恢复当前任务？": "For example: How can I get back on task after an interruption?",
    "委托问题": "Delegation question",
    "用模型整理": "Draft with model",
    "整理请求": "Prepare request",
    "提交委托": "Submit request",
    "可编辑委托请求（确认后提交给后台）": "Review and edit the request before submitting",
    "整理后的明确问题": "A clear question",
    "明确问题": "Question",
    "例如：只核对文件兼容性与免费版限制": "For example: Check file compatibility and free-plan limits only",
    "处理范围": "Scope",
    "例如：简短结论、来源链接及未解决点": "For example: A brief conclusion, source links, and open questions",
    "期望输出": "Expected output",
    "补充澄清说明（最多一次，也可直接确认提交）": "Add one clarification, or confirm and submit as is",
    "澄清说明": "Clarification",
    "发送澄清并重新整理": "Send clarification and revise",
    "补充并重新整理": "Add clarification and revise",
    "确认并提交委托": "Confirm and submit",
    "取消整理": "Cancel draft",
    "委托列表": "Delegation list",
    "还没有委托。提交一个问题后，可以继续在其他页面工作。": "No requests yet. Submit a question and continue working on other pages.",
    "答案与交付": "Results and delivery",
    "选择一项委托查看状态，已交付的答案会显示在这里。": "Select a request to check its status. Delivered results will appear here.",
    "委托结果": "Delegation result",
    "可选节点说明，例如：写完本段": "Optional label, e.g. Finish this section",
    "检查点说明": "Checkpoint label",
    "到达检查点": "Reach checkpoint",
    "提前查看": "View early",
    "取消委托": "Cancel request",
    "实验条件": "Experiment condition",
    "当前条件": "Current condition",
    "切换条件会开始新一轮记录。先完成或取消仍在处理、等待交付的委托。": "Changing conditions starts a new run. Finish or cancel pending delegations first.",
    "本次运行记录": "Current run log",
    "导出 JSONL": "Export JSONL",
    "本地事件记录 · 时间为 UTC": "Local event log · Times in UTC",
    "记录有效主任务编辑": "Record main-task edit",
    "研究者实际观察到参与者继续编辑主任务后再记录。": "Record this after observing the participant make a meaningful edit to the main task.",
    "本次运行事件": "Current run events",
    "演示示例": "Demo example",
    "填入一组示例输入，尝试支线和离线委托。示例不会自动保存。": "Load an example to try detours and offline delegation. Nothing is saved automatically.",
    "填入演示示例": "Load demo example",
    "自动任务识别": "Automatic task recognition",
    "活动分类会将主任务、下一步、已确认进度、活动来源和当前活动发送到已配置的模型端点。当前活动可能包含前台应用名和窗口标题。主任务可随时修正。": (
        "The model receives the main task, next step, confirmed progress, activity source, and "
        "current activity. Activity can include the foreground application name and window title. You"
        " can edit the main task at any time."
    ),
    "根据前台应用名和窗口标题，在本机推断当前任务。主任务可随时修正。": (
        "The app uses the foreground application name and window title to infer the task locally. You"
        " can edit the task at any time."
    ),
    "排除当前应用": "Exclude current app",
    "不观察的应用": "Excluded applications",
    "每行一个应用名称，与识别到的应用名称一致。保存后立即生效。": (
        "Enter one application name per line as it appears in the workbench. Changes take effect when"
        " saved."
    ),
    "例如：\nKeePassXC\n1Password": "For example:\nKeePassXC\n1Password",
    "排除的应用名称，每行一个": "Excluded application names, one per line",
    "保存排除列表": "Save exclusions",
    "前台观察只读取应用名称和窗口标题。\n可随时暂停自动识别或在此排除应用。": (
        "Foreground observation reads application names and window titles only.\nYou can pause "
        "recognition or exclude applications here."
    ),
    "LLM 分类会把活动文本（可能含窗口标题）和主任务信息发送到已配置的模型端点。": (
        "Model classification sends activity text, which can include window titles, and main-task "
        "information to the configured model."
    ),
    "自动识别只使用本机的应用名称与窗口标题。": "Automatic recognition uses application names and window titles on this device.",
    "手动模式 · 可修正主任务，或展开手动补充活动。": "Manual mode · Edit the task or add activity details.",
    "完成命令行校验功能": "Complete command-line validation",
    "补齐错误提示并运行测试": "Finish the error messages and run the tests",
    "已实现参数解析": "Argument parsing is implemented",
    "顺便研究 argparse 的可选参数怎么设为必填。": "As a side question, look up how argparse makes an option required.",
    "完成研究报告初稿": "Finish the first draft of the research report",
    "整理三篇文献，写出方法章节的提纲": "Review three papers and outline the methods section",
    "已确定研究问题，收集了三篇参考文献": "The research question is set and three papers have been collected",
    "顺便浏览了一些演示文稿模板，想保存下来以后参考。": "As a side activity, browse presentation templates to save for later.",
    "被打断后，怎样更快地恢复当前任务？": "How can I get back on task after an interruption?",
    "已填入示例。保存修正后，可以分析示例活动或提交离线委托。": (
        "Example loaded. Save the task, then analyze the activity or submit an offline delegation."
    ),
    "已保存主任务、下一步和已确认进度。": "Main task, next step, and confirmed progress saved.",
    "已展开": "Expanded",
    "已折叠": "Collapsed",
    "已切换到这项任务。": "Switched to this task.",
    "已保留当前主任务。": "Kept the current main task.",
    "已排除 {0}，主任务继续保留。": "Excluded {0}. Your main task is unchanged.",
    "已保存应用排除列表。": "Exclusion list saved.",
    "已切换到 {0} 条件，开始新的运行记录。": "Switched to condition {0} and started a new run.",
    "已提交补充活动，判断结果会显示在下方。": "Activity submitted for analysis. The result will appear below.",
    "已暂存这条活动，可以继续主任务。": "Activity saved as a detour. You can continue the main task.",
    "当前任务已改变，请重新打开支线编辑。": "The active task changed. Reopen the detour editor.",
    "已保存支线笔记、链接和用途。": "Detour note, link, and purpose saved.",
    "已删除选中的支线。": "Selected detour deleted.",
    "链接：{0}": "Link: {0}",
    "用途：{0}": "Purpose: {0}",
    "已忽略当前提示，任务与进度仍然保留。": "Suggestion dismissed. The task and progress remain saved.",
    "已暂停恢复提示，可随时手动查看。": "Recovery suggestions are paused. You can still view them manually.",
    "已开启恢复提示。": "Recovery suggestions are enabled.",
    "已提交离线演示委托，后台处理期间可以继续工作。": "Offline demo request submitted. You can keep working while it runs.",
    "澄清建议：{0}": "Clarification: {0}",
    "请先设置主任务并在 I 或 D 条件下整理委托。": "Set a main task and switch to condition I or D to prepare a request.",
    "正在整理委托请求。": "A request is already being prepared.",
    "正在后台整理委托请求，可以继续处理主任务。": "Preparing the request in the background. You can keep working.",
    "已整理委托请求，可编辑后确认。": "Request prepared. Edit it as needed, then confirm.",
    "当前没有正在整理的委托请求。": "There is no request to clarify.",
    "请先填写澄清说明，或直接点击“确认并提交委托”。": "Enter a clarification or choose Confirm and submit.",
    "请等待委托请求整理完成。": "Wait for the request to finish preparing.",
    "明确问题不能为空。": "Enter a question.",
    "已确认并提交异步委托，后台正在检索公开来源，可继续处理主任务。": (
        "Request confirmed. The worker is searching public sources while you continue working."
    ),
    "已确认并提交离线演示委托，后台处理期间可以继续工作。": "Offline demo request confirmed. You can keep working while it runs.",
    "已记录检查点，交付了 {0} 项答案。": "Checkpoint recorded. Results delivered: {0}.",
    "已提前交付选中的答案。": "The selected result was delivered early.",
    "导出本次运行事件": "Export current run events",
    "已导出 {0} 条运行事件。": "Run events exported: {0}.",
    "先完成或取消待交付的委托，再切换主任务。": "Finish or cancel pending delegations before switching tasks.",
    "开启恢复提示": "Enable suggestions",
    "已暂存 {0} 条活动，主任务与进度继续保留。": "Activities saved: {0}. Your task and progress are still available.",
    "把注意力先放回主任务，支线会留在这里。": "Focus on the main task. Your detours will appear here.",
    "先回到你正在做的事": "Return to the work you want to finish",
    "点击“修正”，补充一个可以着手的下一步。": "Choose Edit task to add a concrete next step.",
    "切回正在处理的应用，停留片刻；任务会在这里自动出现。": "Return to a work window and stay there briefly. Your task will appear here.",
    "点击“修正”设置主任务，再补充一次当前活动。": "Choose Edit task to set a goal, then add activity details.",
    "已确认进度 · {0}": "Confirmed progress · {0}",
    "窗口变化不会自动改写已确认进度。": "Switching windows does not change confirmed progress.",
    "自动识别": "Auto-detected",
    "手动确认": "User-confirmed",
    "已恢复": "Restored",
    "待识别": "Not yet recognized",
    "等待任务": "Waiting for a task",
    "建议下一步 · {0}": "Suggested next step · {0}",
    "手动模式": "Manual mode",
    "当前以手动模式运行。重新启动正常模式后可自动识别。": "The app is in manual mode. Restart normally to enable automatic recognition.",
    "暂无前台应用线索": "No foreground application details",
    "等待窗口线索": "Waiting for window details",
    "自动识别中": "Recognition enabled",
    "正在识别": "Recognizing window",
    "识别已暂停": "Recognition paused",
    "识别暂不可用": "Recognition unavailable",
    "当前应用已排除": "Application excluded",
    "等待活动": "Waiting for activity",
    "识别遇到问题": "Recognition failed",
    "演示识别中": "Recognizing demo window",
    "恢复识别": "Resume recognition",
    "最近识别的应用：{0}": "Last recognized app: {0}",
    "暂无可排除的应用线索": "No recognized app to exclude",
    "补充一次当前活动": "Add your current activity",
    "手动输入 · LLM 分类": "Manual input · Model classification",
    "手动输入 · 本地分类": "Manual input · Local classification",
    "手动": "Manual",
    "展开下方“手动补充活动”，描述你现在正在做什么。": "Open Add activity details below and describe what you are doing.",
    "代码编辑": "Code editing",
    "文档编辑": "Document editing",
    "文献阅读": "Reading",
    "网页浏览": "Web browsing",
    "正在使用工作窗口": "Using a work window",
    "示例窗口标题": "Demo window title",
    "前台窗口标题": "Foreground window title",
    "{0} · 活动文本发送到模型端点": "{0} · Activity sent to the model",
    "最近一次": "Last seen",
    "示例": "Example",
    "已识别": "Recognized",
    "把握较高": "High confidence",
    "可供参考": "Medium confidence",
    "需要确认": "Needs confirmation",
    "自动识别已暂停": "Automatic recognition paused",
    "暂时无法读取窗口标题": "Could not read the window title",
    "这个应用不参与识别": "This application is excluded",
    "还没有取得活动线索": "No activity details yet",
    "等待你的工作窗口": "Waiting for a work window",
    "应用名称与窗口标题 · 可随活动文本发送到模型端点": "App name and window title · May be sent with activity text",
    "应用名称与窗口标题 · 仅在本机处理": "App name and window title · Processed locally",
    "已暂停": "Paused",
    "等待": "Waiting",
    "回到正在处理的应用，停留片刻即可。": "Return to the application you are working in and stay there briefly.",
    "正在判断关联": "Analyzing relevance",
    "正在对照当前主任务，稍后会在这里给出判断。": "Checking how the activity relates to your main task.",
    "手动补充 · ": "Manual input · ",
    "{0}{1}\n\n建议：{2}": "{0}{1}\n\nSuggestion: {2}",
    "主任务继续保留": "Main task retained",
    "有新的活动线索时，再判断它与主任务的关系。": "The app will assess relevance once it has new activity details.",
    "暂时无法判断": "Could not classify the activity",
    "{0}\n可以补充活动后重试。": "{0}\nAdd activity details and try again.",
    "等待活动线索": "Waiting for activity details",
    "还需要一些线索": "More context needed",
    "补充当前活动并分析后，会在这里给出判断。": "Add details about the current activity and analyze it to see the result here.",
    "正在判断补充的活动…": "Analyzing the activity you entered…",
    "{0} · {1}\n建议：{2}": "{0} · {1}\nSuggestion: {2}",
    "分析失败：{0}": "Analysis failed: {0}",
    "[来源 {0}] {1}\n{2}": "[Source {0}] {1}\n{2}",
    "{0}\n\n来源\n{1}": "{0}\n\nSources\n{1}",
    "答案已就绪。到达检查点后交付，也可以提前查看。": "The result is ready. It will be delivered at the checkpoint, or you can view it early.",
    "委托失败：{0}": "Delegation failed: {0}",
    "未收到有效的答案。": "No valid result was received.",

    # Captions, language selection, and feedback shared between modules.
    "本次运行的界面和反馈语言，默认使用设置中的语言。": "Interface and feedback language for this launch. Defaults to the saved preference.",
    "语言": "Language",
    "界面语言": "Interface language",
    "简体中文": "Simplified Chinese",
    "界面和反馈将在重启后切换语言。": "Restart the app to change the language of the interface and feedback.",
    "已保存语言设置，重启后生效。": "Language preference saved. Restart the app to apply it.",
    "无法保存语言设置。": "Could not save the language preference.",
    "G · 目标提醒": "G · Goal reminders",
    "P · 支线暂存与任务恢复": "P · Detours and recovery",
    "I · 委托完成后立即交付": "I · Immediate delivery",
    "D · 委托在检查点交付": "D · Checkpoint delivery",
    "保留主任务和活动判断，仅提供目标提醒。": "Keep the main task and activity analysis available with goal reminders.",
    "保留主任务、暂存临时支线，并在返回时恢复已确认的进度。": "Keep the main task, save detours, and restore confirmed progress when you return.",
    "支持支线、恢复和离线委托；委托完成后立即显示答案。": "Save detours, resume work, and delegate offline. See answers as soon as they are ready.",
    "支持支线、恢复和离线委托；答案在到达检查点后显示。": "Save detours, resume work, and delegate offline. See answers when you reach a checkpoint.",
    "支持支线、恢复和公开检索委托；委托完成后立即显示答案。": (
        "Save detours, resume work, and delegate public searches. See answers as soon as they are "
        "ready."
    ),
    "支持支线、恢复和公开检索委托；答案在到达检查点后显示。": (
        "Save detours, resume work, and delegate public searches. See answers when you reach a "
        "checkpoint."
    ),
    "与主任务一致": "Direct progress",
    "在做必要准备": "Necessary preparation",
    "可能是一条支线": "Possible detour",
    "识别到活动后，会自动判断它与主任务的关系。": "When activity is detected, the app checks how it relates to the main task.",
    "点击“恢复主任务”，查看你上次确认的进度和下一步。": "Select Resume main task to see the last confirmed progress and next step.",
    "处理中": "Running",
    "待交付": "Ready to deliver",
    "已交付": "Delivered",
    "失败": "Failed",
    "已取消": "Canceled",
    "开始运行": "Run started",
    "结束运行": "Run ended",
    "保存主任务": "Main task saved",
    "开始判断活动": "Activity analysis started",
    "完成活动判断": "Activity classified",
    "活动判断失败": "Activity analysis failed",
    "暂存支线": "Detour saved",
    "移除支线": "Detour removed",
    "显示支线提示": "Detour prompt shown",
    "确认有效主任务编辑": "Main-task edit recorded",
    "完成委托": "Delegation completed",
    "交付答案": "Answer delivered",
    "委托失败": "Delegation failed",
    "自动识别任务": "Task inferred",
    "修正任务": "Task corrected",
    "采用任务建议": "Suggested task accepted",
    "暂停自动识别": "Pause recognition",
    "恢复自动识别": "Resume recognition",
    "排除应用": "App excluded",
    "更新排除列表": "Exclusions updated",
    "更新窗口线索": "Window observation updated",
    "编辑支线": "Detour edited",
    "忽略恢复提示": "Recovery prompt dismissed",
    "工作台": "Workbench",
    "留住主任务，接着往下做。": "Keep track of your main task and what comes next.",
    "支线与恢复": "Detours & Recovery",
    "把临时想法放在这里，随时接回主任务。": "Save ideas for later and pick up your main task.",
    "委托": "Delegation",
    "把一个问题交给后台，继续手头的工作。": "Send a question to the background and keep working.",
    "实验与记录": "Experiments & Logs",
    "切换实验条件，查看并导出本次运行。": "Choose a study condition and review or export this run.",
    "设置": "Settings",
    "选择语言，管理自动识别和应用排除。": "Choose a language and manage recognition and app exclusions.",
    "前台窗口：": "Foreground window: ",
    "开发": "development",
    "写作": "writing",
    "阅读": "reading",
    "浏览": "browsing",
    "未知": "unknown",
    "可能是可以稍后处理的支线": "This may be a detour you can revisit later",
    "先记下支线，然后回到下一步": "Save the detour and return to the next step",
    "看起来是在为任务查找资料或做准备": "This looks like research or preparation for the task",
    "找够当前所需的信息后，回到下一步": "Return to the next step once you have the information you need",
    "看起来是在执行任务或更新成果": "This looks like work on the main task",
    "继续当前工作，并对照下一步": "Continue the current work and check the next step",
    "{0}：{1}": "{0}: {1}",
    "如何让 argparse 的可选参数变成必填？": "How do I make an argparse option required?",
    "围绕问题本身，仅检索最多两份公开来源进行核对": "Check the question against up to two public sources",
    "简短结论、来源链接及未解决点": "A short conclusion, source links, and open questions",

    # Detour, recovery, and offline delegation flow.
    "这里会显示已确认的进度和下一步。": "See your confirmed progress and next step here.",
    "暂存手动输入": "Save typed activity",
    "目前没有支线\n\n在工作台点击“暂存为支线”，把临时想法留到稍后。": "No detours yet. Use Save as detour in the Workbench to set an idea aside.",
    "编辑": "Edit",
    "删除": "Delete",
    "带入委托": "Use in delegation",
    "返回工作台": "Back to workbench",
    "离线模式只演示后台处理和交付时机。": "Offline mode demonstrates background processing and delivery timing.",
    "这次委托要处理哪些内容？": "What should this request cover?",
    "希望得到什么结果？": "What result do you want?",
    "已提交分析。结果会显示在与主任务的关系卡片中。": "Activity submitted. See the result under How it relates to your task.",
    "委托页已有未提交的问题。请先完成或清空，再从支线带入。": "Delegation already has an unsubmitted request. Finish it or clear it before adding this detour.",
    "已带入支线，可先编辑问题再提交。": "Detour added to the question field. Review it before submitting.",
    "已返回工作台，可从下一步继续。": "Back at the workbench. Pick up from your next step.",
    "使用离线示例演示后台处理和交付时机": "Use an offline example to demonstrate background processing and delivery timing",
    "离线演示结果": "Offline demonstration result",
    "离线委托演示\n\n{0}\n\n后台处理已完成。本次请求用于演示交付时机。联网检索可通过 --delegator live 启用。": "Offline delegation demo\n\n{0}\n\nBackground processing finished. This request demonstrates delivery timing. Use --delegator live for online search.",
    "恢复提示已暂停。工作台仍会显示已确认的进度和下一步。": "Recovery suggestions are paused. Your confirmed progress and next step are available in the Workbench.",
    "当前恢复提示已忽略。更新任务或进度后会提供新的提示。": "Recovery suggestion dismissed. Update the task or progress to get a new suggestion.",
}
