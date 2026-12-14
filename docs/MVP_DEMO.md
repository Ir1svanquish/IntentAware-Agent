[English](MVP_DEMO.en.md)

# IntentAware 离线演示

假设你正在给命令行工具补充输入检查，突然想到一个问题。怎样才能让用户必须填写某个 `argparse` 选项？

这次演示里，你会先记下这个问题，回到手头的代码，等方便时再打开示例答案。应用会模拟窗口活动，并使用事先保存的 Python 文档摘录。全程无需联网或配置模型。

## Windows 64 位便携版

[下载并解压便携版](../README.zh-CN.md#windows-64-位)，在 `IntentAware.exe` 所在的文件夹打开 PowerShell，运行下面的命令。演示数据会单独保存在 `demo-mvp` 文件夹里。

```powershell
.\IntentAware.exe --lang zh --demo --condition D --data-dir demo-mvp
```

## 从源码运行

按[源码安装步骤](../README.zh-CN.md#从源码运行)安装后，在仓库根目录用虚拟环境里的 Python 运行以下命令。

```bash
python -m intentaware --lang zh --demo --condition D --data-dir ./demo-mvp
```

## 操作步骤

1. 打开 **实验与记录 → 填入演示示例**，看一下示例任务，点 **保存修正**。
2. 点 **分析这段活动**，再点 **暂存为支线**。打开 **支线与恢复**，就能同时看到刚记下的问题和原任务的下一步。
3. 打开 **委托**，保留原来的示例问题，方便匹配本地文档摘录。点 **整理请求**，再点 **确认并提交委托**。
4. 看到 **待交付** 时，答案已经准备好，正文还没显示。点 **到达检查点**，就能看到回答、Python 文档摘录和来源链接。

[日常使用指南](GETTING_STARTED.md) · [实验与日志分析](../experiments/README.md)
