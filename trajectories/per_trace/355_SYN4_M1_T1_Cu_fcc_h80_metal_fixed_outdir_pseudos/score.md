# 打分说明 — SYN4_M1_T1_Cu_fcc_h80_metal_fixed_outdir_pseudos

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 29
- 思考总字符: 19.3k
- 犹豫密度: 15.0 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 1/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct physics, thorough final verification, and successful submission, the trajectory is dominated by prolonged machine debugging, repetitive polling, speculative monologues, and dangerous indiscriminate process killing.
- 坏习惯标记: Repeated unscoped pkill -9 commands that could terminate unrelated jobs, Excessive machine and resource debugging, Repeated sleep-and-poll loops, Long indecisive reasoning and unsupported speculation, Multiple unnecessary restarts before resolving MPI binding

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
