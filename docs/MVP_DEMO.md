[English](MVP_DEMO.en.md)

# IntentAware 离线演示

用模拟窗口和预置文档摘录体验暂存支线、恢复任务和检查点交付。演示无需联网或配置 AI 模型。

## Windows 64 位便携版

按 [Windows 下载步骤](../README.zh-CN.md#windows-64-位)从 GitHub Actions 下载 **IntentAware-Windows-x64.zip** 并完整解压。打开 `IntentAware` 文件夹，双击 `IntentAware.exe` 即可试用工作台。移动程序时保留整个文件夹，包括 `_internal`。

要加载离线示例，在 `IntentAware.exe` 所在文件夹打开 PowerShell。

```powershell
.\IntentAware.exe --lang zh --demo --condition D --data-dir demo-mvp
```

## 从源码运行

按[源码安装步骤](../README.zh-CN.md#从源码运行)安装后，在仓库根目录用虚拟环境里的 Python 运行以下命令。

```bash
python -m intentaware --lang zh --demo --condition D --data-dir ./demo-mvp
```

## 操作步骤

1. 打开 **实验与记录 → 填入演示示例**，点击 **保存修正**，保存示例主任务、下一步和已确认进度。
2. 点击 **分析这段活动**，在判断结果旁选择 **暂存为支线**。到 **支线与恢复** 查看已确认进度和下一步。
3. 打开 **委托 → 整理请求 → 确认并提交委托**，等待示例问题显示 **待交付**。
4. 点击 **到达检查点**，查看答案、文档摘录和来源。

[日常使用指南](GETTING_STARTED.md) · [实验与日志分析](../experiments/README.md)
