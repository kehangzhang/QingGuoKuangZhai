#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""青果狂摘 · 生物猜想“如果验证”重要性评分核心脚本（QingGuoKuangZhai scoring core）

用法：
  python score.py --items data/genome_gazing_270_items.json \
                  --scores data/scores_genome_gazing.json \
                  --out-csv data/scores_genome_gazing.csv \
                  --out-json data/scores_computed.json \
                  --anchors

仅使用 Python 标准库。输入 scores 为 JSON 数组，每条至少含：
  {"id": 4, "S": 10, "A": 5, "P": 5, "N": 10, "E": 7, "T": 8, "L": 9, "H": 1, "why": "..."}
可选字段：tier_override / note。items 为 JSON 数组，每条含 id/title_cn/gist_cn/status/theme/url。
"""
import argparse, csv, json, os, sys
from collections import Counter, OrderedDict

DIMS = ["S", "A", "P", "N", "E", "T", "L", "H"]
DIM_ZH = {
    "S": "科学意义", "A": "应用转化价值", "P": "普遍性", "N": "新颖性/意外度",
    "E": "证据强度", "T": "可验证性/成本", "L": "杠杆效应", "H": "人类健康相关性",
}
WEIGHTS = {"S": 0.28, "A": 0.20, "P": 0.15, "N": 0.15, "L": 0.12, "H": 0.10}
CTI_W = {"E": 0.60, "T": 0.40}

# 12 条强制锚点（与 references/anchor_items.md 一致）
ANCHORS = {
    4:   dict(S=10, A=5, P=5, N=10, E=7, T=8, L=9, H=1),
    321: dict(S=9, A=8, P=6, N=9, E=6, T=7, L=8, H=4),
    31:  dict(S=8, A=10, P=4, N=9, E=10, T=9, L=10, H=4),
    26:  dict(S=7, A=8, P=5, N=9, E=6, T=7, L=7, H=8),
    290: dict(S=6, A=8, P=1, N=7, E=7, T=9, L=5, H=9),
    262: dict(S=9, A=5, P=6, N=9, E=6, T=7, L=7, H=2),
    103: dict(S=8, A=3, P=6, N=7, E=6, T=6, L=6, H=0),
    32:  dict(S=4, A=3, P=3, N=6, E=10, T=9, L=3, H=1),
    65:  dict(S=2, A=1, P=3, N=4, E=5, T=7, L=1, H=0),
    233: dict(S=4, A=6, P=2, N=8, E=5, T=6, L=3, H=5),
    324: dict(S=5, A=4, P=1, N=7, E=4, T=5, L=2, H=0),
    229: dict(S=8, A=7, P=3, N=8, E=7, T=7, L=6, H=8),
}

# (下界, 代码, 表情, 中文档名, 一句话)
TIERS = [
    (85, "tier-10", "💥", "地球爆炸果", "改写教科书/学科范式"),
    (77, "tier-09", "🍈", "榴莲果", "跨领域突破，影响持久"),
    (69, "tier-08", "🍉", "西瓜果", "分支里程碑，大开大合"),
    (61, "tier-07", "🍎", "苹果果", "领域级重要成果"),
    (53, "tier-06", "🍊", "橘子果", "优质专业成果"),
    (45, "tier-05", "🍓", "草莓果", "值得关注的专门发现"),
    (37, "tier-04", "🍒", "樱桃果", "小而完整的专门贡献"),
    (29, "tier-03", "🍏", "小青果", "小修正 / 新成员"),
    (21, "tier-02", "🍃", "嫩叶果", "很小的扩展"),
    (0,  "tier-01", "🌱", "种子果", "注释级观察 / 趣闻"),
]
STATUS_ZH = {"supported": "已熟", "testing": "转色中", "open": "青果"}
PRIORITY_ZH = {
    "P0": ("立刻抢收", "高价值且已熟/快熟：马上复现、跟进、转化"),
    "P1": ("优先验证", "价值足够高，值得排期做关键实验"),
    "P2": ("跟踪观察", "有价值但证据或可行性不足，先低成本跟踪"),
    "P3": ("归档备查", "供分类学/序列注释参考，暂不投入"),
}


def tier_of(iti):
    for lo, code, emoji, name, desc in TIERS:
        if iti >= lo:
            return dict(code=code, emoji=emoji, name=name, desc=desc, lo=lo)
    return dict(code="tier-01", emoji="🌱", name="种子果", desc="注释级观察 / 趣闻", lo=0)


def priority_of(iti, cti, status):
    if (status == "supported" and iti >= 55) or (iti >= 65 and cti >= 72):
        return "P0"
    if iti >= 57 or (iti >= 50 and cti >= 62):
        return "P1"
    if iti >= 42:
        return "P2"
    return "P3"


def compute(row):
    """输入一条评分（含 8 维与 status），返回补全后的 dict。"""
    r = dict(row)
    iti = 10.0 * sum(WEIGHTS[k] * float(r[k]) for k in WEIGHTS)
    cti = 10.0 * sum(CTI_W[k] * float(r[k]) for k in CTI_W)
    r["ITI"] = round(iti, 1)
    r["CTI"] = round(cti, 1)
    t = tier_of(iti)
    r["tier_code"] = t["code"]; r["tier_emoji"] = t["emoji"]; r["tier_name"] = t["name"]; r["tier_desc"] = t["desc"]
    r["priority"] = priority_of(iti, cti, r.get("status", "open"))
    r["status_zh"] = STATUS_ZH.get(r.get("status", "open"), r.get("status", ""))
    return r


def validate(items, scores, check_anchors=True):
    errs, warns = [], []
    item_ids = [x["id"] for x in items]
    score_ids = [x.get("id") for x in scores]
    if len(set(score_ids)) != len(score_ids):
        dup = [k for k, v in Counter(score_ids).items() if v > 1]
        errs.append(f"重复 id: {dup}")
    miss = sorted(set(item_ids) - set(score_ids))
    extra = sorted(set(score_ids) - set(item_ids))
    if miss: errs.append(f"缺少 id ({len(miss)}): {miss[:30]}")
    if extra: errs.append(f"多余 id ({len(extra)}): {extra[:30]}")
    by_item = {x["id"]: x for x in items}
    for s in scores:
        i = s.get("id")
        for d in DIMS:
            v = s.get(d)
            if not isinstance(v, int) or isinstance(v, bool):
                errs.append(f"#{i} {d}={v!r} 不是整数")
            elif not (0 <= v <= 10):
                errs.append(f"#{i} {d}={v} 超出 0–10")
        if not s.get("why"): warns.append(f"#{i} 缺少 why")
        st = by_item.get(i, {}).get("status", "open")
        if st == "supported" and s.get("E") != 10:
            errs.append(f"#{i} 已实验支持但 E={s.get('E')}（应为 10）")
        if st != "supported" and s.get("E") == 10:
            errs.append(f"#{i} 未获实验支持却 E=10（status={st}）")
        if st == "testing" and s.get("E", 0) > 9:
            errs.append(f"#{i} testing 但 E={s.get('E')}（应 ≤9）")
        if check_anchors and i in ANCHORS:
            for d, v in ANCHORS[i].items():
                if s.get(d) != v:
                    errs.append(f"#{i} 锚点 {d}={s.get(d)} 应为 {v}")
    return errs, warns


def rank_all(rows):
    """按 ITI 降序标准竞赛排名（1,2,2,4）。"""
    rows.sort(key=lambda r: (-r["ITI"], -r["CTI"], r["id"]))
    prev, prev_rank = None, 0
    for idx, r in enumerate(rows, 1):
        if r["ITI"] != prev:
            prev_rank = idx; prev = r["ITI"]
        r["rank"] = prev_rank
    return rows


def summarize(rows):
    n = len(rows)
    tiers = Counter(r["tier_name"] for r in rows)
    prs = Counter(r["priority"] for r in rows)
    sts = Counter(r["status"] for r in rows)
    dims = {d: round(sum(r[d] for r in rows) / n, 2) for d in DIMS}
    out = OrderedDict(
        n=n,
        iti_mean=round(sum(r["ITI"] for r in rows) / n, 1),
        iti_median=sorted(r["ITI"] for r in rows)[n // 2],
        iti_max=max(r["ITI"] for r in rows), iti_min=min(r["ITI"] for r in rows),
        cti_mean=round(sum(r["CTI"] for r in rows) / n, 1),
        dim_means=dims,
        tiers={t[3]: tiers.get(t[3], 0) for t in TIERS},
        priorities=dict(prs), statuses=dict(sts),
    )
    return out


def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--items", default=os.path.join(here, "..", "data", "genome_gazing_270_items.json"))
    ap.add_argument("--scores", default=os.path.join(here, "..", "data", "scores_genome_gazing.json"))
    ap.add_argument("--out-csv", default="")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--anchors", action="store_true", help="强制检查锚点与 E 规则")
    a = ap.parse_args()

    items = json.load(open(a.items, encoding="utf-8"))
    scores = json.load(open(a.scores, encoding="utf-8"))
    errs, warns = validate(items, scores, check_anchors=a.anchors)
    if errs:
        print("VALIDATION FAILED:")
        for e in errs: print("  -", e)
        sys.exit(1)
    for w in warns[:10]: print("warn:", w)

    by_item = {x["id"]: x for x in items}
    rows = []
    for s in scores:
        base = dict(by_item.get(s["id"], {}))
        base.update(s)
        rows.append(compute(base))
    rows = rank_all(rows)
    summ = summarize(rows)

    if a.out_json:
        json.dump(dict(summary=summ, rows=rows), open(a.out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.out_csv:
        cols = ["rank", "id", "title_cn", "gist_cn", "status", "status_zh", "theme", "nrefs"] + DIMS + ["ITI", "CTI", "tier_code", "tier_emoji", "tier_name", "priority", "why", "url"]
        with open(a.out_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in rows: w.writerow(r)

    print(f"OK {summ['n']} 条 | ITI 均值 {summ['iti_mean']} 中位 {summ['iti_median']} 区间 {summ['iti_min']}–{summ['iti_max']} | CTI 均值 {summ['cti_mean']}")
    print("果档:", " · ".join(f"{k}{v}" for k, v in summ["tiers"].items() if v))
    print("优先级:", summ["priorities"], "| 状态:", summ["statuses"])
    print("\nTOP 15:")
    for r in rows[:15]:
        print(f"  #{r['rank']:>2} #{r['id']:<3} ITI {r['ITI']:>5} CTI {r['CTI']:>5} {r['tier_emoji']}{r['tier_name']} {r['priority']} | {r['title_cn'][:34]}")


if __name__ == "__main__":
    main()
