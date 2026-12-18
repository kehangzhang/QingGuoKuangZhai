# 🍏 青果狂摘（QingGuoKuangZhai）

> **生物猜想“如果验证”重要性评估 Agent Skill** ｜ **版本** `v1.0.0` ｜ **评分规范** `Rubric 8D v1.0` ｜ **基准日** `2026-12-18`

**青果狂摘**是一套面向**尚未被实验证实或刚被提出的生物学猜想 / 候选发现 / 预印本主张 / 科研选题**的跨平台 Agent Skill。它只问两个问题：

1. **如果这条猜想明天被独立实验证实，它有多重要？** → 青果指数 **ITI**（0–100）
2. **现在离证实有多近、值不值得先做？** → 熟度指数 **CTI**（0–100）

外衣是轻松的水果档位（🌱 种子果 → 💥 地球爆炸果），内核是八维锚定评分、公开权重、多智能体并行评分与独立审计。**评分对象是“条件重要性”，不是“它为真的概率”。**

> **致谢**：体例、果档趣味外壳、版本页眉 + 强制免责声明的输出纪律，以及跨平台 Skill 的安装约定，均受 [`CappuChira/XiaoGuoKuangZhai`](https://github.com/CappuChira/XiaoGuoKuangZhai)（《小果狂摘》）启发。原版面向**已完成的数学/工程成果**评估实际增量；青果狂摘的内核为**未验证生物学猜想**重新设计，两套分数不可互相换算。详见 [`NOTICE`](./NOTICE)。

---

## 1. 八维评分（每条 0–10 整数）

| 代码 | 维度 | 回答的问题 | 类型 |
|---|---|---|---|
| **S** | 科学意义 | 若成立，对教科书/领域共识的改变有多大？（10 颠覆 ↔ 1 小修正） | 条件重要性 |
| **A** | 应用转化价值 | 若成立，能治疗重大疾病 / 改善农牧业产量 / 造平台工具吗？ | 条件重要性 |
| **P** | 普遍性 | 若成立，是普适规律还是单一类群特例？（真核、高等到低等动物均保守 = 9–10） | 条件重要性 |
| **N** | 新颖性 / 意外度 | 若成立，现有共识觉得有多意外？ | 条件重要性 |
| **L** | 杠杆效应 | 若成立，能打开多少新工具、新方向、新产业？ | 条件重要性 |
| **H** | 人类健康直接相关性 | 若成立，离人类疾病/临床有多近？ | 条件重要性 |
| **E** | 证据强度 | 当下公共证据有多硬？（已实验支持=10；在测≤9） | 可信度 |
| **T** | 可验证性 / 成本 | 现在验证有多快、多便宜？（越高越容易） | 可行性 |

### 两个合成指数

```
ITI（青果指数）= 10 × (0.28·S + 0.20·A + 0.15·P + 0.15·N + 0.12·L + 0.10·H)   # 如果成立有多重要
CTI（熟度指数）= 10 × (0.60·E + 0.40·T)                                       # 现在离摘到有多近
```

- **S、A 是两条主轴**（合计 48%）：科学意义 + 应用转化价值（覆盖“治疗重大疾病”到“改善农牧业产量/造工具”）。
- **P 普遍性**单独计分，不因“只在微生物里”压低科学意义 S。
- **CTI 不进入 ITI**：一条“很重要但做不了”的猜想 ITI 高、CTI 低；一条“已支持的小修正”ITI 低、CTI 高。

### 果档（按 ITI）

| 果档 | ITI | 定位 |
|---|---|---|
| 💥 地球爆炸果 | 85–100 | 改写教科书/学科范式 |
| 🍈 榴莲果 | 77–84 | 跨领域突破，影响持久 |
| 🍉 西瓜果 | 69–76 | 分支里程碑 |
| 🍎 苹果果 | 61–68 | 领域级重要成果 |
| 🍊 橘子果 | 53–60 | 优质专业成果 |
| 🍓 草莓果 | 45–52 | 值得关注的专门发现 |
| 🍒 樱桃果 | 37–44 | 小而完整的专门贡献 |
| 🍏 小青果 | 29–36 | 小修正 / 新成员 |
| 🍃 嫩叶果 | 21–28 | 很小的扩展 |
| 🌱 种子果 | 0–20 | 注释级观察 / 趣闻 |

**状态（独立于果档）**：`已熟` = Experimentally supported（4 条）｜`转色中` = Being tested（18 条）｜`青果` = 未验证（248 条）。

**行动优先级**：`P0 立刻抢收`（已熟且 ITI≥55，或 ITI≥65 且 CTI≥72）→ `P1 优先验证`（ITI≥57，或 ITI≥50 且 CTI≥62）→ `P2 跟踪观察`（ITI≥42）→ `P3 归档备查`。

---

## 2. 安装（适配四大 Agent Harness）

纯 Python 标准库，无需第三方依赖，Windows / macOS / Linux 通用：

```bash
git clone https://github.com/kehangzhang/QingGuoKuangZhai.git
cd QingGuoKuangZhai

# 默认安装到全部 4 个平台的用户目录（复制模式，Windows 无需管理员权限）
python scripts/install.py --target all

# 或指定平台 / 安装到项目工作区 / 开发者软链接
python scripts/install.py --target claude,codex
python scripts/install.py --target all --workspace /path/to/your/project
python scripts/install.py --target all --mode symlink
```

| 平台 | 用户级默认路径 | 工作区路径（`--workspace`） |
|---|---|---|
| Antigravity (`agy`) | `~/.gemini/config/skills/qingguo-kuangzhai` | `<ws>/.agents/skills/qingguo-kuangzhai` |
| Claude Code (`claude`) | `~/.claude/skills/qingguo-kuangzhai` | `<ws>/.claude/skills/qingguo-kuangzhai` |
| OpenAI Codex (`codex`) | `~/.codex/skills/qingguo-kuangzhai` | `<ws>/.agents/skills/qingguo-kuangzhai` |
| DeepSeek Harness (`dsh`) | `~/.agents/skills/qingguo-kuangzhai` | `<ws>/.agents/skills/qingguo-kuangzhai` |

---

## 3. 使用

安装后，在对话里直接说：

- `青果狂摘一下这条猜想：<标题/摘要/链接>`
- `给这 30 条生物猜想按“如果验证重要性”打分并排序`
- `这条预印本主张值不值得做？用青果狂摘评一下`
- `/qingguo <project or list>` ｜ `/qingguo-kuangzhai`

Skill 会按「定对象 → 读 Rubric/锚点 → 逐条八维打分 → 合成 ITI/CTI、果档、优先级 → 输出带强制免责声明的评分卡」执行。**超过 30 条时自动进入多智能体协议**：按 45 条一批分给评分智能体并行打分，锚点锁定，脚本校验，再由独立审计智能体复核 Top/Bottom 与批间漂移。

单条快速输出示例（节选）：

```
🍏 青果狂摘 · 快速评分卡
对象：#4 某些土壤细菌可能把谷氨酸密码子 GAA 读作第 23 种氨基酸
S 10 · A 5 · P 5 · N 10 · E 7 · T 8 · L 9 · H 1
ITI 72.3 / 100（🍉 西瓜果）· CTI 74.0 / 100 · 状态：青果 · 优先级：P0 立刻抢收
一句话：若成立，遗传密码教科书要加一行；但只影响土壤细菌，离临床很远。
```

---

## 4. 仓库结构

```
QingGuoKuangZhai/
├─ README.md                     ← 本文件
├─ LICENSE / NOTICE / VERSION    ← MIT；致谢与借鉴边界
├─ leaderboard.html              ← 【示范】Genome Gazing 270 条交互榜单（可排序/筛选）
├─ docs/
│   ├─ scoring_report.md         ← 【示范】方法、分布、Top 榜与审计记录
│   ├─ scores_genome_gazing.csv  ← 270 条 × 8 维 + ITI/CTI/果档/优先级
│   ├─ scores_computed.json      ← 含排名的完整结果
│   ├─ audit_report.md           ← 深度审计 + 快速复核 + 主控裁定
│   └─ audit_changes.json        ← 最终采纳的修改记录
├─ scripts/
│   ├─ install.py                ← 四大平台安装脚本
│   └─ build_leaderboard.py      ← 由评分结果生成 leaderboard.html
└─ skills/qingguo-kuangzhai/
    ├─ SKILL.md                  ← Skill 主入口（frontmatter + 执行流水线）
    ├─ references/
    │   ├─ rubric_8d.md          ← 八维评分细则与 0–10 锚点
    │   ├─ anchor_items.md       ← 12 条强制校准锚点（Genome Gazing）
    │   ├─ tier_scale.md         ← ITI/CTI 公式、果档、优先级
    │   ├─ multi_agent_protocol.md ← 批量评分 + 审计协议
    │   └─ legal_disclaimers.md  ← 强制免责声明与口径
    ├─ templates/
    │   ├─ quick_card.md         ← 单条快速评分卡
    │   └─ full_scorecard.md     ← 单条完整评分单
    ├─ scripts/score.py          ← 校验 + 合成 + 导出
    └─ data/
        ├─ genome_gazing_270_items.json ← 270 条题目（中英标题、一句话、状态、主题、链接）
        ├─ scores_genome_gazing.json    ← 270 条八维原始分 + why
        └─ tier_legend.json             ← 果档图例
```

---

## 5. 复算与自检

```bash
python skills/qingguo-kuangzhai/scripts/score.py \
  --items skills/qingguo-kuangzhai/data/genome_gazing_270_items.json \
  --scores skills/qingguo-kuangzhai/data/scores_genome_gazing.json \
  --out-csv docs/scores_genome_gazing.csv \
  --out-json docs/scores_computed.json --anchors

python scripts/build_leaderboard.py   # 生成 leaderboard.html
```

`score.py --anchors` 会强制检查：270/270 覆盖、无重复、八维为 0–10 整数、12 条锚点逐维一致、`supported → E=10`、`testing → E≤9`、非 supported 不得 `E=10`。

---

## 6. 示范：Claude Conjectures · Genome Gazing 270 条

数据来源：[conjectures.claude.com/genome-gazing](https://conjectures.claude.com/genome-gazing)（抓取于 2026-12-18；4 条 Experimentally supported、18 条 Being tested、248 条开放）。**6 个评分智能体 × 45 条并行评分 + 1 个独立审计智能体复核**，`score.py --anchors` 全量校验通过。

### 结果速览

- **270 条全部完成八维评分**：青果指数 ITI 均值 **48.1**、中位 **47.5**、区间 **19.3–77.9**；熟度指数 CTI 均值 **55.4**。
- **果档**：🍈 榴莲果 2 · 🍉 西瓜果 4 · 🍎 苹果果 10 · 🍊 橘子果 59 · 🍓 草莓果 89 · 🍒 樱桃果 89 · 🍏 小青果 15 · 🍃 嫩叶果 1 · 🌱 种子果 1；**没有一条达到 💥 地球爆炸果（ITI≥85）**。
- **行动优先级**：P0 立刻抢收 5 条 · P1 优先验证 41 条 · P2 跟踪观察 156 条 · P3 归档备查 68 条。
- **状态与重要性**：已熟 4 条 ITI 均值 55.6、转色中 18 条 49.2、青果 248 条 47.9——官方验证资源并非只押注 ITI 最高的条目（#32 Ebg 底物已熟但 ITI 仅 35.3）。
- **审计**：两轮独立审计（深度审计精读 58 条原文；快速审计只读审计输入），主控共采纳 **3 处**修改——#38 健康相关性 H 8→6、#252 普遍性 P 2→4、#166 普遍性 P 5→6；未采纳 #230 降分与 #14 H 上调（裁定理由见审计报告附录）。审计同时提示 Top 25 边界（ITI 56–59）有 ±2–3 分不确定度、果档阈值附近可能跨档，详见 [`docs/audit_report.md`](./docs/audit_report.md)。

### Top 5

| 排名 | 条目 | 果档 | ITI | CTI | 优先级 | 一句话理由 |
|---:|---|---|---:|---:|---|---|
| 1 | **#31** 噬菌体 FRIDGE 核酸酶：短 RNA 引导切 8 bp 位点（已实验支持） | 🍈 榴莲果 | 77.9 | 96.0 | P0 | 平台型编辑新工具（A10/L10）且已获实验支持（E10） |
| 2 | **#321** 端粒酶 TERT + RNA 模板成对搭乘移动元件 | 🍈 榴莲果 | 77.3 | 64.0 | P1 | 把端粒酶从看家基因变成可水平流动的模块 |
| 3 | **#26** 人细胞把 RNase L 切开的 mRNA 重连并翻译 | 🍉 西瓜果 | 73.0 | 64.0 | P1 | 抗病毒免疫 → 肿瘤新抗原的桥梁（H8/A8） |
| 4 | **#4** 土壤细菌把有义密码子 GAA 读作第 23 种氨基酸 | 🍉 西瓜果 | 72.3 | 74.0 | P0 | 改写遗传密码教科书（S10/N10），但仅土壤细菌 |
| 5 | **#81** 分化 AspRS 使细菌翻译含 11–20 个终止密码子的基因 | 🍉 西瓜果 | 70.1 | 64.0 | P1 | 遗传密码可塑性新机制（S10/N9/L8） |

### 文件

- 交互榜单（可搜索、按果档/状态/优先级/主题筛选、按任一维度排序、点击展开八维详情）：[`leaderboard.html`](./leaderboard.html)
- 完整评分表：[`docs/scores_genome_gazing.csv`](./docs/scores_genome_gazing.csv)
- 方法与解读（分布、Top 20、单项榜首、审计记录）：[`docs/scoring_report.md`](./docs/scoring_report.md)
- 独立审计报告：[`docs/audit_report.md`](./docs/audit_report.md)
- 原始八维分数与理由：[`skills/qingguo-kuangzhai/data/scores_genome_gazing.json`](./skills/qingguo-kuangzhai/data/scores_genome_gazing.json)

> 评分是“如果成立”的启发式条件重要性判断，不是事实验证、不是同行评审、不是资助/投资/医疗建议，也不预测任何猜想为真。完整口径见 [`references/legal_disclaimers.md`](./skills/qingguo-kuangzhai/references/legal_disclaimers.md)。

---

## 7. 致谢与 License

- **原版《小果狂摘》**：[`CappuChira/XiaoGuoKuangZhai`](https://github.com/CappuChira/XiaoGuoKuangZhai)（MIT）。感谢其果档趣味外壳、双轨评审的公开透明精神，以及安装脚本约定。
- 本仓库采用 **MIT License**，保留原仓库版权声明与致谢，详见 [`LICENSE`](./LICENSE) 与 [`NOTICE`](./NOTICE)。
