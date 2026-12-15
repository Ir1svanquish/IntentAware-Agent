[English](README.en.md) · [项目首页](../README.zh-CN.md)

# 评估结果

## 活动识别

两位评审对 60 条中文文字场景中的 59 条意见一致。唯一分歧是 `holdout-019`。收藏答辩幻灯片排版有帮助，但不影响继续制作，因此最终判为可选探索。

| 方法 | 正确数 | Macro-F1 | 潜在误提醒 |
| --- | ---: | ---: | ---: |
| 关键词规则 | 19/60 | 0.226 | 27/29 |
| DeepSeek-V4.1-Flash | 58/60 | 0.967 | 0/29 |
| gpt-6.2-sol | 58/60 | 0.966 | 1/29 |

29 条属于直接进展或必要准备。将它们判为可选探索或不确定，计作潜在误提醒。54 条描述没有命中关键词规则。两个模型都判断错了幻灯片一题。评审题与 40 道开发题的任务相似，整屏截图的识别效果还需要单独测试。

在仓库根目录运行 `python -m experiments.review_scores` 即可重跑规则，并对[已记录的模型输出](reviewed_activity.csv)按最终标签评分。两次模型测试均使用 `classify_v1@0d676046`，每题独立。DeepSeek 重试了一次，未提供逐题耗时与用量。直接对[原始候选题](data/README.md)运行 `baseline` 会使用设计标签，得到 0.227。

## 委托与交付

- 两名评审对 40 条委托答案的实用性平均打出 4.84/5。37 条有来源评分的答案平均为 4.04/5。77 个来源条目中有 12 个两人都遇到访问问题。
- 单独的浏览器实验包含 16 场完整记录，每场覆盖自行处理（G）、暂存（P）、即时交付（I）和检查点交付（D）。同场配对比较 D 和 I，D 的计划确认时间中位差为 −4.81 秒，后续回答支线问题的时间中位差为 +5.70 秒。规划选择正确数分别为 91/96 与 79/96。总耗时没有明确缩短。
- 该实验只测短时规划，D 条件关闭提前查看。下文的桌面事件分析另有计时定义。原始会话和评审表不公开。

[查看四个规划任务、实验流程和计分代码](planning/README.md)

## 桌面日志分析

使用 `--demo` 或显式指定 `--condition` 可打开「实验与记录」。切换条件前请导出当前轮次，以下命令中的 `events.jsonl` 替换成导出的文件。

```bash
# 1. 导出事件自检：结构与委托生命周期
python -m experiments.evaluate check events.jsonl

# 2. 用候选样本试跑关键词基线，在正式评估时换用已冻结的样本
python -m experiments.evaluate baseline experiments/data/holdout_contexts.jsonl

# 3. 事件日志指标：委托处理/交付延迟、恢复时间
python -m experiments.evaluate events events.jsonl

# 4. 开发集与保留集的字面隔离检查
python -m experiments.evaluate isolate tests/fixtures/nlp_samples.jsonl experiments/data/holdout_contexts.jsonl
```

每个子命令加 `--json` 可输出结构化结果。退出码 `0` 表示正常，`1` 表示检查未通过，`2` 表示输入错误。示例中的 `tests/fixtures/nlp_samples.jsonl` 代表 B 模块的开发样本文件。

### 与 B 模块的分工

B 模块 `nlp/evaluate.py` 负责用 LLM 分类器跑样本并计算 Macro-F1、逐标签 P/R/F1 和 Token/延迟；E 模块不重复实现这部分，只做：

- **关键词基线**：`baseline.py` 提供可复现的下界，接口兼容 B 模块的 `Classifier`，可注入 `nlp.evaluate`。
- **误提醒率**：`metrics.py` 在 G 条件下把"实际在推进任务、却被判为分心/不确定"当作误提醒，口径写在输出里。
- **事件指标**：`analyze_events.py` 计算委托处理延迟（提交→完成）、交付延迟（完成→交付）和恢复时间。
- **样本隔离**：`samples.py` 检查开发集与保留集的 ID、活动描述和目标+活动组合是否重复。

### 恢复时间的硬约束

恢复时间从**支线提示出现**（`distraction_prompted`）开始，到**下一次有意义的主任务编辑**（`effective_edit`）结束，两者必须在同一 `run_id`、同一 `goal_id` 下。起点**只认提示事件**：`detour_saved`（手动保存支线）不是提示，不作为起点，否则同一次分心会因"提示 + 手动保存"被算成两笔。工作台显示支线提示时会自动记录起点。研究者实际观察到参与者继续编辑主任务后，在「实验与记录」中点击 **记录有效主任务编辑**。演示轮次的 `session_started` 带有 `observation_mode: "demo"`。

`resume_requested`（点击"恢复主任务"按钮）**只作参考计数，不作为计时起点**——用户可能在提示出现很久后才点恢复，用它计时会漏掉中间的分心时长。例如提示在第 0 秒、点击恢复在第 8 秒、编辑在第 10 秒，恢复时间是 10 秒而不是 2 秒。

跨任务的下一次编辑不算恢复；缺少起点或缺终点时分别列入 `missing_start` / `missing_end` 并报告不可计算，**绝不用按钮点击、窗口切换或标题分类替代**。这是 Proposal 的明确要求。

交付延迟（`analyze_events.py`）只统计 `completed -> delivered`；缺少 `delegation_completed` 的委托保留在 `missing_completion`，并从交付延迟中排除，不会拿提交时间冒充完成时间。

### 样本格式

分类样本沿用 B 模块格式，每行一个 JSON 对象：

```json
{"id": "holdout-001", "goal_title": "...", "goal_next_step": "...", "progress": "...", "activity": "...", "expected_label": "direct_progress"}
```

标签取 `direct_progress` / `necessary_preparation` / `optional_exploration` / `unclear`。开发样本（B 模块 40 条）与保留样本（E 模块 60 条）必须分开存放，提交前用 `isolate` 校验。测试见 [`tests/test_check_events.py`](../tests/test_check_events.py) 和 [`tests/test_experiment_evaluation.py`](../tests/test_experiment_evaluation.py)。

[上手指南](../docs/GETTING_STARTED.md)
