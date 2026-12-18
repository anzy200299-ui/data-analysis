# 打分说明 — M2_T2_CoSb3_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9893**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 38
- 思考总字符: 29.4k
- 犹豫密度: 13.3 /10k 字符
- 重复命令: 0 次
- sed 修补: 0 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: Despite accurate results, thorough numerical verification, and a clean submit, the trajectory teaches prolonged indecision, repeated process monitoring, and avoidable recalculation caused by overwriting the bands save directory.
- 坏习惯标记: Long speculative reasoning and repeated hesitation, Repeated polling and process inspection, Excessive debugging of machine state and other agents, Overwriting shared QE save data and rerunning expensive calculations, Delayed diagnosis of bands.x symmetry-processing overhead

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹

- ⭐ 稀有覆盖保护: rare-coverage clean-finish demo
