# data-analysis

DFT-Agent 教师轨迹数据集与质量分析（2026-12-18）。包含 519 条原始教师轨迹、逐条评分/审计记录、评分细则，以及筛选后的 298 条高价值 V2 训练集。

## 目录

### trajectories/
| 文件/目录 | 内容 |
| --- | --- |
| **INDEX.md** | **519 条总索引表**：题目/题型/教师/判分/轮数/GPT 分/是否保留，每条链接到详情与打分说明 |
| **per_trace/** | **每条轨迹一个目录**（519 个），内含三件套：`trajectory.json`（完整 messages+tools）、`trace.md`（逐轮可读版：思考/动作/工具返回，标注 ✅JOB DONE / ❌QE ERROR）、`score.md`（打分说明：任务判分 + 过程质量指标 + GPT 审查理由 + 筛选规则适用） |
| INDEX.json | 索引的机器可读版 |
| all_519_trajectories.jsonl | 519 条合集（V1 快照） |
| v2_highvalue_298.jsonl | 298 条高价值合集（V2 训练集） |
| dropped_233.jsonl | 被剔除轨迹合集（含原因字段） |

浏览建议：从 [trajectories/INDEX.md](trajectories/INDEX.md) 进入，点任意一条的"详情"看逐轮过程、"打分"看为什么保留/剔除。

### scoring/（评分细则）
| 文件 | 内容 |
| --- | --- |
| bench_rubric_details.zip | 主榜 100 题完整 rubric：每题字段、容差、权重、审计 gate |
| example_task_with_gt.json | 一道合成题完整示例：题面 + 坏输入 + ground_truth（数值+容差）+ scoring（字段权重） |
| eval9b_score.py | eval-9b 判分器 |
| synth_score_task.py | 合成题判分器 score_task：字段级比对，没 submit / 没真 JOB DONE = 0 |

判分口径：score = Σ(字段误差在容差内 × 字段权重)；主榜均分"失败/未评分/审计不过记 0"。

### audits/（逐条质量审计）
| 文件 | 内容 |
| --- | --- |
| metric_audit_v1.json | 519 条量化指标：轮数、思考字符、犹豫密度(hesi/10k)、重复命令数、sed 次数、QE 报错数 |
| manual_review_v2.json | 人工精读裁决（含环境调试占比判据） |
| drop_plan_round1.json | 第一轮剔除计划（轮询/反刍/犹豫修复） |
| gpt_judgments_531.jsonl | **gpt-6.3-astra 逐条审查**：value 1–5、keep、reason、bad_habits（531 条全判） |
| gpt_summary.json | GPT 审查汇总与筛选策略 |

### scripts/（可复现管线）
| 文件 | 内容 |
| --- | --- |
| build_teacher_reasoning.py | 教材冻结：质量门（score>=0.8 + reasoning + 末动作 submit + 真 JOB DONE + 真写输入 + 无 CJK 参数 + 路径改写）+ 低价值过滤（轮询/反刍/犹豫/环境调试）+ 恢复白名单 |
| recover_eval_teacher.py | 从评测留档（transcript+bash.log）重建教师轨迹 |
| gpt_judge_trajectories.py | GPT 逐条审查脚本（digest + 评审 prompt） |

## 筛选结论（519 → 298）

- GPT 评分分布：5 分 50 / 4 分 128 / 3 分 114 / 2 分 223 / 1 分 16
- 最大毒源：**长篇犹豫独白**（v2 轨迹思考中位 12.9k 字符 vs v4+ 4.4k）——即使答案正确、干净交卷，犹豫过程仍会被逐 token 模仿
- 剔除：轮询循环（同一命令重复 20+ 次）、反刍（>=2500 字符/轮 ×40+ 轮）、犹豫修复、环境调试主导
- 保护：磁性能带 / 大体系能带 / MnF2 等稀有覆盖的正确示范（6 条）
- 恢复：8 条被指标误杀的简洁诊断轨迹（人工精读确认）

## 数据来源

repair-9b（glm-5.3）282 · main-qwen4max 103 · hq 20 · early-dsv4pro 16 · synth-1000 13 · synth-hard 7 · synth-weak 19 · eval-recovered 59（q4max 37 + flash 21 + glm 1，从主榜评测 transcript+bash.log 重建）

## 说明

- 全部轨迹带 reasoning（`<think>` 块内联），score >= 0.8
- eval-9b 留出材料（Pd/Pt/CaO/SrO/Ir/W/CsCl/ZnO）轨迹已排除防泄漏
- API key 已脱敏为 `*-REDACTED`
- 519 中 59 条与主榜评测同题（蒸馏吸收率口径），对外报分需区分 seen/unseen
