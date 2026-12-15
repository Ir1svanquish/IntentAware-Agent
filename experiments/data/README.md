# 原始候选题与空白评审表

[English results](../README.en.md) · [最终结果](../README.md)

这里保留出题时的标签与空白表。复算终稿请使用[裁定后的分类记录](../reviewed_activity.csv)。

本目录由 `python -m experiments.data.prepare_samples` 生成，包含：

| 文件 | 内容 | 状态 |
| --- | --- | --- |
| `holdout_contexts.jsonl` | 60 条活动上下文候选，四类各 15 条 | **候选，待评审** |
| `holdout_delegations.jsonl` | 40 条独立委托请求候选 | **候选，待评审** |
| `annotation_sheet.csv` | 两名评审的空白标注表 | 待填写 |
| `delegation_eval_sheet.csv` | 委托答案质量的空白评估表 | 待填写 |

## 学术诚信边界（务必先读）

- `expected_label` 是脚本的**场景设计意图**，不是人工标注的真值；
- `baseline_prediction` 是关键词基线的预测。当前候选集中有 41 条与设计标签不同，供双人标注后复核。
- 全部 60 条 `review_status` 都是 `pending`，**不能**直接用于正式评估，也不能据此声称任何模型分数；
- 这些是程序生成的候选样本。组内实验数据需按获批的研究流程另行采集。

## 转为正式保留集的步骤

1. 两名评审各自在 `annotation_sheet.csv` 独立填写 `reviewer_a_label` / `reviewer_b_label`，填写时不要看 `expected_label` 和 `baseline_prediction`，避免锚定偏差。
2. 对分歧样本讨论出 `final_label`，记录 `disagreement_reason`。
3. 将最终标签按 ID 单独保存，保留候选文件中的原始标签。
4. 用 `python -m experiments.evaluate isolate <B模块开发样本> holdout_contexts.jsonl` 校验与 B 模块 40 条开发样本的字面隔离。
5. 冻结样本文件（提交 PR 后不再改动），之后再跑评估。

## 与 B 模块的分工

40 条开发题与 60 条评审题没有完全相同的活动描述，但涉及相似的任务。评审结果已公开，后续调参应另留一组评估题。
