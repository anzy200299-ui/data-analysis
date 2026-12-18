# 打分说明 — SYN5_M1_T2_GaN_zb_w43_missing_ntyp

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 26
- 思考总字符: 10.0k
- 犹豫密度: 10.0 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 2

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Correct completed calculations, tetrahedron DOS, explicit completion checks, and submission are outweighed by prolonged speculative environment debugging, repeated parser patches, and avoidable missing-input recovery that make this a poor process demonstration for token-level imitation.
- 坏习惯标记: Speculates repeatedly about overwritten files and working directories before establishing the input defect, Devotes extended reasoning to CPU contention and other agents, Chains input creation after a lengthy calculation, causing a timeout to leave the next input missing, Repairs the band-data parser through successive fragile text patches, Repeatedly checks DOS progress while speculating about machine contention

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
