# 打分说明 — SYN_M1_T3_C_dia_eos

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: eos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 14
- 思考总字符: 4.8k
- 犹豫密度: 0.0 /10k 字符
- 重复命令: 0 次
- sed 修补: 2 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 4/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: The trajectory efficiently completes a physically sound EOS workflow with correct error diagnosis, numerical fit validation, a convergence spot-check, and clean submission, despite minor input-patching and execution inefficiencies.
- 坏习惯标记: Patches generated inputs rather than correcting the generator and regenerating them, Confused pseudopotential path handling, Apparently redundant EOS execution commands, Infers a bulk-modulus convergence bound from a single-volume spot-check

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
