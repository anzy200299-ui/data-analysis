# 打分说明 — SYN5_M1_T2_AlN_zb_w13_kpoints_in_namelist_scf_only

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 38
- 思考总字符: 41.7k
- 犹豫密度: 11.3 /10k 字符
- 重复命令: 2 次
- sed 修补: 3 次
- QE 报错轮: 2

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 1/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct results, verification, and submission, the trajectory exhibits severe repetitive confusion, lengthy indecisive reasoning, and unnecessary bands/DOS work instead of efficiently diagnosing the SCF namelist error.
- 坏习惯标记: Repeated hesitation and self-correction loops, Long redundant monologues about already resolved geometry, Repeated loss of workflow context, Unnecessary bands and DOS calculations for an SCF-only repair, Failure to directly diagnose the original namelist error, Invalid tool calls, Duplicate and conflicting workflow scripts, Excessive waiting and progress polling

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
