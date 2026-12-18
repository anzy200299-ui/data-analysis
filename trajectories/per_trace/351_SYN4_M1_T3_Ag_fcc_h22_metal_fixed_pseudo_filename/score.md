# 打分说明 — SYN4_M1_T3_Ag_fcc_h22_metal_fixed_pseudo_filename

## 1. 任务判分（数值正确性）

- **score = 0.9**（字段级比对：Σ 字段误差在容差内 × 权重；没 submit / 没真 JOB DONE = 0）
- 题型: eos；判分器见 `scoring/`

## 2. 过程质量指标

- 轮数: 30
- 思考总字符: 17.4k
- 犹豫密度: 6.9 /10k 字符
- 重复命令: 0 次
- sed 修补: 1 次
- QE 报错轮: 1

## 3. GPT 审查（gpt-6.3-astra）

- **价值评分: 2/5**（5 优秀 / 4 良好 / 3 可接受 / 2 低价值 / 1 有害）
- 结论: ❌ 剔除
- 理由: Despite correct final results, genuine completion checks, and successful recovery, the trajectory teaches excessive machine debugging, indecisive reasoning, and costly repeated EOS batches caused by preventable geometry and stress-setting errors.
- 坏习惯标记: Repeated CPU and process inspection, Long speculative reasoning and hesitation, Launching full EOS batches before validating the primitive-cell volume, Failing to set tstress explicitly before pressure calculations, Repeated string-replacement patches and unnecessary batch reruns, Excessively long fixed sleeps

## 4. 筛选规则

- 保留: GPT value ≥ 3，或稀有覆盖保护（磁性能带/大体系/MnF2 等唯一正确示范）
- 剔除: 轮询循环(dup≥20) / 反刍(≥2500字符/轮×40+轮) / 犹豫修复(hesi≥28/10k) / 环境调试主导 / GPT value≤2
- 恢复: 指标误杀但人工精读确认简洁诊断+干净收尾的轨迹
