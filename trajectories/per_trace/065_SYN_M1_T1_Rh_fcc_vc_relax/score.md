# 打分说明 — SYN_M1_T1_Rh_fcc_vc_relax

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: vc_relax；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 15
- 思考总字符: 6.6k
- 犹豫密度: 12.0 /10k 字符
- 重复命令: 0 次
- sed 修补: 7 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 3/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: Correct metallic treatment, numerical stress and symmetry checks, successful re-relaxation, and clean submission provide training value, but a convergence scan on the initial geometry and repeated sed-based input edits substantially weaken process quality.
- 坏习惯标记: Reused the initial geometry for a purported relaxed-cell verification, triggering an unnecessary convergence scan, Repeated sed-based input patching instead of explicit whole-file rewrites, Spent multiple turns working around command guards, Added redundant verification runs and avoidable deliberation

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
