# 打分说明 — SYN5_M1_T3_C_dia_w28_kpoints_in_namelist_scf_only

## 1. 任务判分（数值正确性）

- **score = 0.9**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: eos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 24
- 思考总字符: 11.8k
- 犹豫密度: 5.9 /10k 字符
- 重复命令: 4 次
- sed 修补: 0 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct diagnosis, numerical results, convergence verification, and eventual submission, repeated malformed tool calls, environment rechecking, and indecisive recovery monologues make this a poor imitation target.
- 坏习惯标记: Repeated malformed tool calls producing extensive invalid-action sequences, Redundant CPU and environment checks, Long hesitation and repetitive planning without progress, Excessive debugging of tool-call fragmentation, Repeated failed submission attempts

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
