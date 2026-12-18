# 打分说明 — SYN_M3_T1_Co_hcp_fm_vc_relax

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 24
- 思考总字符: 13.2k
- 犹豫密度: 12.1 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 4/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: Strong convergence testing, correct magnetic-metal treatment, and exemplary recovery from excessive final-SCF pressure through a second relaxation with thorough numerical and symmetry verification outweigh occasional verbose hesitation and minor environmental detours.
- 坏习惯标记: Occasional verbose and repetitive reasoning about geometry and pressure signs, Initial incorrect interpretation of negative pressure, Minor unnecessary speculation about MPI processes, Single sed-based correction of the pseudopotential path

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
