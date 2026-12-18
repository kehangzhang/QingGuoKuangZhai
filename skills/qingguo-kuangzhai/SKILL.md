---
name: qingguo-kuangzhai
description: >-
  青果狂摘（QingGuoKuangZhai）——生物猜想“如果验证”重要性评估 Agent Skill。用于对尚未证实或刚提出的
  生物学猜想、候选发现、预印本主张、科研选题打分、排序与分流：八维评分（科学意义 S、应用转化价值 A、
  普遍性 P、新颖性 N、证据强度 E、可验证性 T、杠杆效应 L、人类健康相关性 H）→ 青果指数 ITI / 熟度指数
  CTI → 水果档位与 P0–P3 行动优先级。触发词：“青果狂摘”“生物猜想打分”“如果验证重要性”“这猜想值不值得做”
  “给猜想排个序”“青果指数”“/qingguo”“/qingguo-kuangzhai”“QingGuoKuangZhai”。灵感与结构致谢
  CappuChira/XiaoGuoKuangZhai（《小果狂摘》）。
---

# 🍏 青果狂摘（QingGuoKuangZhai）

> **Skill 版本**：`v1.0.0` ｜ **评分规范**：`Rubric 8D v1.0` ｜ **基准日**：`2026-12-18`
> **定位**：把“这条生物猜想如果被证实，有多重要？”变成一套可复算、可审计、可多智能体并行执行的公开刻度。
> **致谢**：体例、果档趣味外壳与安装方式受 [`CappuChira/XiaoGuoKuangZhai`](https://github.com/CappuChira/XiaoGuoKuangZhai)（《小果狂摘》）启发；内核已针对“未验证猜想”重构为八维条件评分。

---

## 1. 何时使用

- 用户给出 **一条或多条生物猜想 / 候选发现 / 预印本结论 / 基金选题**，想知道“如果成立有多重要、值不值得做、先做哪条”。
- 用户明确说“青果狂摘”“如果验证重要性打分”“给这些猜想排个序”“做一个生物版小果狂摘”。
- 需要把大批量猜想（几十到几百条）分给多个智能体并行评分并汇总成榜单。

**不适用**：已完成的成熟论文的“实际贡献”评估（请用原版小果狂摘）；纯文献翻译；医学诊疗建议；科研诚信调查。

---

## 2. 必读参考（渐进式加载）

执行前按需读取（路径相对本 Skill 目录）：

| 文件 | 用途 |
|---|---|
| [references/rubric_8d.md](./references/rubric_8d.md) | **八维评分细则**：每维 0–10 锚点描述，必须先读 |
| [references/anchor_items.md](./references/anchor_items.md) | **12 条强制锚点**（Genome Gazing 目录），批评分时评分者必读 |
| [references/tier_scale.md](./references/tier_scale.md) | ITI/CTI 公式、10 个果档、P0–P3 规则、多智能体一致性守则 |
| [references/multi_agent_protocol.md](./references/multi_agent_protocol.md) | 大批量（>30 条）分批评分、审计、合并的完整协议 |
| [references/legal_disclaimers.md](./references/legal_disclaimers.md) | 强制免责声明与对外口径 |
| [templates/quick_card.md](./templates/quick_card.md) | 单条猜想快速卡模板 |
| [templates/full_scorecard.md](./templates/full_scorecard.md) | 单条深度评分单模板 |
| [scripts/score.py](./scripts/score.py) | 校验、合成 ITI/CTI、果档、优先级、导出 CSV/JSON |

---

## 3. 八维速查

每条猜想打 8 个 **0–10 整数**：

| 代码 | 维度 | 问题 | 计入 |
|---|---|---|---|
| S | 科学意义 | 若成立，对教科书/领域共识改变多大？（10 颠覆 ↔ 1 小修正） | 条件重要性 |
| A | 应用转化价值 | 若成立，能治疗重大疾病 / 改善农牧业产量 / 造平台工具吗？ | 条件重要性 |
| P | 普遍性 | 若成立，是普适规律还是单一类群特例？（真核→高等到低等动物均保守 = 9–10） | 条件重要性 |
| N | 新颖性/意外度 | 若成立，现有共识觉得多意外？ | 条件重要性 |
| L | 杠杆效应 | 若成立，能打开多少新工具、新方向？ | 条件重要性 |
| H | 人类健康直接相关性 | 若成立，离人类疾病/临床有多近？ | 条件重要性 |
| E | 证据强度 | 当下公共证据有多硬？（已实验支持=10；在测≤9） | 可信度 |
| T | 可验证性/成本 | 现在验证有多快、多便宜？（越高越容易） | 可行性 |

**合成**（由脚本计算，评分者不要自己算）：

```
ITI（青果指数）= 10 × (0.28S + 0.20A + 0.15P + 0.15N + 0.12L + 0.10H)     # 0–100，若成立有多重要
CTI（熟度指数）= 10 × (0.60E + 0.40T)                                     # 0–100，现在有多近
```

**果档**（按 ITI）：`💥 地球爆炸果 ≥85 · 🍈 榴莲 ≥77 · 🍉 西瓜 ≥69 · 🍎 苹果 ≥61 · 🍊 橘子 ≥53 · 🍓 草莓 ≥45 · 🍒 樱桃 ≥37 · 🍏 小青果 ≥29 · 🍃 嫩叶 ≥21 · 🌱 种子 <21`
**状态**（独立）：`已熟`=Experimentally supported · `转色中`=Being tested · `青果`=未验证
**行动优先级**：`P0 立刻抢收`（supported 且 ITI≥55，或 ITI≥65 且 CTI≥72）· `P1 优先验证`（ITI≥57，或 ITI≥50 且 CTI≥62）· `P2 跟踪观察`（ITI≥42）· `P3 归档备查`（其余）

---

## 4. 标准执行流水线

### 步骤 0 · 定对象与口径
- 明确评分单元：**一条猜想 = 一个独立主张**；不要把同一篇论文的多个主张混成一条，也不要把同一条拆成多个重复条目。
- 确认每条至少有：`id`、标题/主张、原文或摘要、**当前验证状态**（supported / testing / open / 未知）。状态未知时按 `open`，E 不得给 10。
- 告知用户：这是 **“如果成立”的条件重要性** 评估，不是“它为真的概率”，也不是期刊分区或资助判决。

### 步骤 1 · 单条快速评分（≤5 条）
1. 读 `rubric_8d.md` 与 `anchor_items.md`。
2. 逐条按 8 维各给一个整数分，并写一句 `why`（≤50 字，点出拉高/拉低的关键维度）。
3. 用 `score.py` 或手算合成 ITI/CTI、果档与优先级，按 `templates/quick_card.md` 输出。

### 步骤 2 · 大批量多智能体评分（建议 >30 条时必用）
严格按 [`references/multi_agent_protocol.md`](./references/multi_agent_protocol.md)：
1. **切片**：按 id 顺序切成每批 40–50 条，生成 `batches/batch_k.json`（含 id、标题、一句话解读、状态、主题、证据摘录、是否锚点）。
2. **并行评分**：每批一个评分智能体，只读本批 + rubric + anchors；**锚点条目分数强制锁定**；输出 `scores/batch_k.json`。
3. **校验**：`score.py --anchors` 检查完整性、0–10 整数、锚点一致、E 与状态规则。
4. **审计**：另派独立审计智能体复核 Top 20 / Bottom 10 / 跨批均值漂移 / 极端值（ITI 高但 E 很低、S 与 N 明显背离等），给出修正清单；人工或主控智能体决定采纳。
5. **合并发布**：重新运行 `score.py` 导出 `scores.csv`、`scores_computed.json` 与榜单页。

### 步骤 3 · 输出与口径
每次输出必须包含：
1. **版本页眉**：Skill 版本、评分规范版本、基准日、评分者/批次、是否多智能体。
2. **八维分数表**（每维附一句理由或维度注记）+ ITI/CTI + 果档 + 状态 + 优先级。
3. **一段话结论**：如果成立会改变什么、最大的不确定性在哪、下一步最值得做的一个验证动作。
4. **强制免责声明**（取自 `references/legal_disclaimers.md`）。

---

## 5. 打分纪律（最容易犯错的地方）

- **条件重要性 ≠ 证据强度**：E 低不能让 S/N 自动降档；E=10 也不能让 S/A 自动升档。
- **有义/终止密码子重编码、新 SMC 环、核小体桥接**这类可给 S=8–10；**单个基序、单个位点、单条序列注释**通常 S≤3。
- **“已在测试”不是“已证实”**：`testing` 的 E 取 6–9（通常 7–8），只有 `supported` 才能 E=10。
- **普遍性 P 看分类跨度**：单一物种/单株/单细胞系 = 1–3；一个门以上 = 5–6；全动物/全真核/跨界 = 8–10。不要把“只在细菌里”误当作低科学意义。
- **应用 A 与健康 H 分开**：农业增产、工业酶、环境修复可给 A 高但 H 低；只有临床/疾病直接相关才给 H 高。
- **不要配额**：允许整个批次没有 9 分，也允许出现多个 10 分；分布由锚点拉出来。
- **理由可审计**：`why` 必须提到至少一个具体维度，禁止“有趣”“重要”这类空话。

---

## 6. 已评分示范：Genome Gazing 270 条

仓库内 `data/scores_genome_gazing.csv` 是本 Skill 对 Claude Conjectures 首期目录 270 条猜想的完整八维评分；`leaderboard.html` 是交互榜单；`docs/scoring_report.md` 是方法、分布与 Top 榜解读。重跑：

```bash
python skills/qingguo-kuangzhai/scripts/score.py \
  --items skills/qingguo-kuangzhai/data/genome_gazing_270_items.json \
  --scores skills/qingguo-kuangzhai/data/scores_genome_gazing.json \
  --out-csv docs/scores_genome_gazing.csv \
  --out-json docs/scores_computed.json --anchors
```

---

## 7. 免责声明（强制）

本 Skill 的分数是 **编辑性、启发式的条件重要性估计**，不是事实验证、不是同行评审、不是资助/录用/投资/医疗建议，也不预测任何猜想为真。权重与锚点是公开约定的判断，不是自然常数。引用官网内容时请以原文为准。完整口径见 [`references/legal_disclaimers.md`](./references/legal_disclaimers.md)。
