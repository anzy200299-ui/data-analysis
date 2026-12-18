# 打分说明 — M1_T2_NaCl_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9533**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 29
- 思考总字符: 18.5k
- 犹豫密度: 15.1 /10k 字符
- 重复命令: 7 次
- sed 修补: 0 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 3/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: Completes and submits the NaCl SCF, bands, and DOS workflow with appropriate tetrahedron DOS settings, but spends many turns on repeated path generation and speculative analysis without focused verification.
- 坏习惯标记: repeatedly regenerates and checks the k-path and cell instead of consolidating setup, long indecisive monologues and speculative band-gap claims, weak final verification of DOS output and reported artifacts

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
