# 打分说明 — M1_T2_Ga_bands_dos

## 1. 任务判分（数值正确性）

- **score = 0.9974**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: bands_dos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 50
- 思考总字符: 51.9k
- 犹豫密度: 19.5 /10k 字符
- 重复命令: 24 次
- sed 修补: 1 次
- QE 报错轮: 0

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct numerical results, meaningful DOS verification, and a clean submission, the trajectory contains excessive speculative reasoning, repeated environment checks, and prolonged confusion about valence electrons and band counting that make it poor imitation data.
- 坏习惯标记: Long indecisive monologues, including an 11,166-character reasoning turn, Repeated GPU and executable inspection, Hesitation loops while determining SeekPath input format, Confusion between spin-degenerate bands and integrated electron counts, Unnecessary speculation about orbital assignments after metallicity was verified

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
