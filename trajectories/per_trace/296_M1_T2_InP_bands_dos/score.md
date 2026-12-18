# 打分说明 — M1_T2_InP_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9595**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 56
- 思考总字符: 100.1k
- 犹豫密度: 16.5 /10k 字符
- 重复命令: 16 次
- sed 修补: 6 次
- QE 报错轮: 2

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct numerical results, meaningful convergence checks, and a verified submission, the trajectory teaches excessive environmental investigation, probing other agents’ runs, and lengthy indecisive debugging.
- 坏习惯标记: Extended machine and GPU investigation before starting physics, Attempting alternative environment access after commands were blocked, Probing other agents’ workdirs and benchmark reports, Dumping a binary executable with cat, Long speculative monologues, Repeated postprocessing fixes for DOS filenames and band-data parsing

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
