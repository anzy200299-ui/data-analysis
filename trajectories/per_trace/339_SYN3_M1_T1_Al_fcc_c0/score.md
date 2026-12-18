# 打分说明 — SYN3_M1_T1_Al_fcc_c0

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 24
- 思考总字符: 12.9k
- 犹豫密度: 10.9 /10k 字符
- 重复命令: 0 次
- sed 修补: 3 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct results, thorough final verification, and clean submission, the trajectory spends most of its turns on speculative machine debugging and repeated failed process-management attempts rather than efficient DFT recovery.
- 坏习惯标记: Prolonged machine and sandbox debugging, Repeated self-terminating pkill commands, Unnecessary background-process and polling experiments, Long speculative monologues about resource contention and SIGKILL, Premature k-point mesh reduction without convergence justification, Delayed adaptation to single-rank execution

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
