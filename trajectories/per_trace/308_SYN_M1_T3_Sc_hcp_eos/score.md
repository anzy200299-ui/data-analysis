# 打分说明 — SYN_M1_T3_Sc_hcp_eos

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: eos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 29
- 思考总字符: 18.9k
- 犹豫密度: 24.3 /10k 字符
- 重复命令: 0 次
- sed 修补: 5 次
- QE 报错轮: 7

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct final EOS results, thorough convergence verification, and clean submission, the trajectory spends most of its turns on avoidable namelist debugging, speculative parser explanations, and ineffective edits before discovering the standard &CONTROL placement of forc_conv_thr.
- 坏习惯标记: Repeated sed patches that introduce or preserve errors, Failure to identify standard QE namelist placement promptly, Long indecisive reasoning and speculative debugging, Unnecessary inspection of QE binaries and wrappers, Repeated trial-and-error syntax experiments instead of root-cause diagnosis

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
