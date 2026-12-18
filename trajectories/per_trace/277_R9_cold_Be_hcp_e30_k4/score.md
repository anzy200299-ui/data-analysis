# 打分说明 — R9_cold_Be_hcp_e30_k4

## 1. 任务判分（数值正确性）

- **score = 1.0**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: repair；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 8
- 思考总字符: 1.4k
- 犹豫密度: 0.0 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 3/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ✅ 保留进 V2
- 理由: The teacher adapts to a SIGKILL and verifies JOB DONE plus key SCF outputs before submitting, but spends too much effort diagnosing CPU oversubscription and changes the requested k-mesh without clearly establishing that the lower-resolution calculation remains physically adequate.
- 坏习惯标记: machine-focused debugging, unjustified reduction of k-point mesh, repeated polling commands

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
