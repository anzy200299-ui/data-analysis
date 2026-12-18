# 打分说明 — M3_T1_CuO_vc_relax

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 83
- 思考总字符: 146.2k
- 犹豫密度: 17.5 /10k 字符
- 重复命令: 56 次
- sed 修补: 3 次
- QE 报错轮: 2

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite verified completion, numeric geometry checks, and a final submission, the trajectory teaches prolonged indecision, machine-focused debugging, unsafe process killing, and late convergence-threshold loosening that outweigh its successful result.
- 坏习惯标记: Long speculative monologues and repeated hesitation, Excessive investigation of GPU utilization and execution infrastructure, Repeated polling and confused process-state diagnosis, Broad process matching that accidentally killed its own shell, Sed-patching convergence thresholds to finish under time pressure, Treating zero absolute magnetization as a successful check for intended antiferromagnetic CuO

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
