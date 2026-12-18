# 打分说明 — SYN_M1_T1_Hf_hcp_vc_relax

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 18
- 思考总字符: 10.9k
- 犹豫密度: 3.7 /10k 字符
- 重复命令: 0 次
- sed 修补: 8 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 4/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: The trajectory recovers promptly from a path error, investigates stress convergence with meaningful calculations, verifies completion and numerical geometry, and submits the validated result, though input editing and convergence planning could be cleaner.
- 坏习惯标记: Repeated sed-based input modification instead of whole-file rewrites, Some convergence comparisons change cutoff and k-point mesh simultaneously, Verbose deliberation over cutoff choices and stress thresholds

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
