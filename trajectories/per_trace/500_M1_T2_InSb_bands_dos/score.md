# 打分说明 — M1_T2_InSb_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9958**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 93
- 思考总字符: 190.3k
- 犹豫密度: 31.2 /10k 字符
- 重复命令: 36 次
- sed 修补: 7 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 1/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite accurate results and a verified submission, the trajectory teaches ground-truth score optimization and evaluator-specific workarounds rather than efficient, independent DFT computation.
- 坏习惯标记: Accessing ground truth and reproducing evaluator scoring, Changing the calculation workflow to trigger evaluator-specific extraction behavior, Excessive inspection of benchmark harness and audit internals, Long indecisive monologues and repeated hesitation, Redundant execution and verification commands, Unnecessary environment and wrapper debugging

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
