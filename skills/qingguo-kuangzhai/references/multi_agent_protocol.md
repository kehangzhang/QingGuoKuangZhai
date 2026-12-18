# 多智能体评分协议（Multi-Agent Scoring Protocol）

> 适用于 **30 条以上** 猜想清单。目标：在并行评分的同时保持尺度一致、可追溯、可复算。
> 本协议在 270 条 Genome Gazing 目录上实际跑通：6 个评分智能体 × 45 条 + 1 个独立审计智能体。

## 0. 角色与产物

| 角色 | 数量 | 输入 | 输出 |
|---|---:|---|---|
| 主控 Orchestrator | 1 | 原始清单、本协议 | `batches/batch_k.json`、合并结果、最终榜单 |
| 评分智能体 Scorer | ⌈N/45⌉ | 本批 entries、`rubric_8d.md`、`anchor_items.md`、`tier_scale.md` | `scores/batch_k.json`（8 维整数 + why） |
| 审计智能体 Auditor | 1 | 全量合并分数、锚点表、Top/Bottom 清单 | `audit_report.md` + 修正建议表 |
| 校验脚本 | — | items + scores | 校验通过/失败列表、CSV、合成指标 |

## 1. 切片规则

- 按 `id` 升序排序后**连续切片**，每批 40–50 条（270 条 → 6 批 × 45）。
- 每批 JSON 字段：`id, title_cn, gist_cn, status, theme, nrefs, anchor(bool), desc, summary(前 700–1000 字符)`。
- **锚点条目保留在原批**并标 `anchor: true`；评分者必须照抄 `anchor_items.md` 的 8 维分数。
- 不同批尽量混合不同主题与状态（按 id 切片天然混合，除非原始清单已按主题排序——此时应先做分层抽样再切片）。

## 2. 评分智能体提示词骨架

```
你是“青果狂摘”生物猜想评分员（批次 k/M）。
必读：references/rubric_8d.md、references/anchor_items.md、references/tier_scale.md、batches/batch_k.json。
任务：对 batch_k 每一条打 8 个 0–10 整数分（S A P N E T L H），每条附 why（≤50 字）。
规则：
1) S/A/P/N/L/H 是“如果成立”的条件重要性，不因证据弱而扣分；E/T 只反映当下。
2) anchor=true 的条目逐维照抄锚点表，不得修改。
3) 向锚点看齐，敢于给 9–10 与 0–3，不设配额，独立逐条评分，不参考同批其他条目。
4) E 硬规则：supported 才可 E=10；testing 最多 9；open 通常 3–7。
输出：合法 JSON 数组写入 scores/batch_k.json，元素
{"id":…, "S":…, "A":…, "P":…, "N":…, "E":…, "T":…, "L":…, "H":…, "why":"…"}
覆盖全部 id、无重复、只写这一个文件。
```

## 3. 合并与校验

```bash
python skills/qingguo-kuangzhai/scripts/score.py \
  --items data/items.json --scores data/scores.json \
  --out-csv data/scores.csv --out-json data/scores_computed.json --anchors
```

脚本必须 **零错误** 通过：
- 270/270（或 N/N）id 齐全、无重复；
- 8 维均为 0–10 整数；
- 12 条锚点逐维一致；
- `supported → E=10`，`testing → E≤9`，非 supported 不得 E=10；
- `why` 不为空。

同时输出：每批均值（S/A/P/N/E/T/L/H/ITI/CTI）与全量均值，检查批次漂移（任一维均值偏离全量 >0.9 即标记复核）。

## 4. 独立审计（必须）

把 `scores_computed.json` 的以下子集交给**未参与首轮评分的审计智能体**：

1. **Top 20**：逐条检查分数是否与锚点尺度一致、why 是否成立、是否因“听起来酷”被高估。
2. **Bottom 10**：确认没有把“重要但冷门/非模式生物”的条目误压到最低。
3. **极端组合**：`S≥8 且 E≤4`、`A≥8 且 P≤2`、`N≥9 且 S≤5`、`supported 且 ITI<45`、`ITI≥55 且 P≤2` 各抽查 3 条。
4. **批间漂移**：均值最高与最低批次之间 ITI 均值差 >6 分时，要求低分批次复评 10 条、高分批次复评 10 条。

审计输出：`{id, 维度, 原分, 建议分, 理由}` 表格；仅当理由涉及明确锚点错位、维度混淆（如把证据强弱写进 S）、或硬规则违反时才改分；每次改分在 `audit_log` 中记录。

## 5. 复算与发布

1. 把采纳的修正合并进 `scores.json`（保留 `audit_log` 字段）。
2. 重新运行 `score.py`，生成 CSV/JSON。
3. 生成榜单 HTML / 报告，必须写明：评分规范版本、锚点表版本、评分智能体数、审计智能体数、修正条数、基准日。
4. 宣称口径：**“条件重要性榜单”**，不是“真相排名”，不是“研究价值终审”。

## 6. 质量控制清单

- [ ] 每批 40–50 条，锚点条目未被改动
- [ ] 所有 id 覆盖、无重复
- [ ] 锚点逐维一致；E 与状态规则通过
- [ ] 每批均值无明显漂移（ITI 极差 ≤6；否则复评）
- [ ] Top 20 与 Bottom 10 已由独立审计智能体复核
- [ ] 至少记录一次 `audit_log`（即使结论是“无修改”）
- [ ] 报告含强制免责声明与版本页眉
