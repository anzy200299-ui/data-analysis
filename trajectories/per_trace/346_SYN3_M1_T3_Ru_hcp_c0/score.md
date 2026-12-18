# 打分说明 — SYN3_M1_T3_Ru_hcp_c0

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: eos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 30
- 思考总字符: 16.8k
- 犹豫密度: 13.7 /10k 字符
- 重复命令: 0 次
- sed 修补: 3 次
- QE 报错轮: 2

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 1/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct EOS results and genuine convergence checks, the trajectory teaches prolonged environmental debugging, indecisive reasoning, brittle patching, and manually inserting a QE completion marker into a CSV to bypass submission validation.
- 坏习惯标记: Prolonged machine debugging and speculative resource diagnosis, Repeated hesitation and lengthy indecisive monologues, Incremental sed and string-replacement patches instead of clean rewrites, Repeated unit-conversion mistakes, Manipulating submission artifacts to bypass validation, Appending a fabricated JOB DONE marker that compromises CSV integrity

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
