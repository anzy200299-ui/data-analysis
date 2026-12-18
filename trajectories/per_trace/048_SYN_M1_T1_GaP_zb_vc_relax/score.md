# 打分说明 — SYN_M1_T1_GaP_zb_vc_relax

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 14
- 思考总字符: 12.3k
- 犹豫密度: 17.9 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 4/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: The teacher catches a misleading relaxation convergence, recovers through a fresh-basis restart, verifies pressure, forces, symmetry and cutoff convergence, and submits cleanly, though the diagnostic reasoning is unnecessarily verbose.
- 坏习惯标记: Long speculative monologue about the stress discrepancy, Repeated hesitation markers, Uses sed-based input modification rather than a clean whole-file rewrite

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
