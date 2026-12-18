# 打分说明 — M1_T2_Si_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9933**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 55
- 思考总字符: 118.3k
- 犹豫密度: 20.3 /10k 字符
- 重复命令: 22 次
- sed 修补: 8 次
- QE 报错轮: 3

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct physics, successful k-path recovery, thorough numerical verification and clean submission, the trajectory contains excessive indecisive reasoning, repeated environment inspection and serial sed patches that make it poor token-level training material.
- 坏习惯标记: Extremely long speculative and indecisive monologues, Repeated inspection of execution wrappers, environment and logs, Multiple trial-and-error sed patches for JSON serialization, Prolonged confusion over reciprocal-coordinate conventions, Unnecessary deliberation after successful verification

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
