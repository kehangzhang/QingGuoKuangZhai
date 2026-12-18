# -*- coding: utf-8 -*-
"""生成青果狂摘 · Genome Gazing 榜单页（单文件 HTML）。"""
import json, os, html, math
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
comp = json.load(open(os.path.join(ROOT, 'docs', 'scores_computed.json'), encoding='utf-8'))
rows = comp['rows']; summ = comp['summary']
TIERS = json.load(open(os.path.join(ROOT, 'skills', 'qingguo-kuangzhai', 'data', 'tier_legend.json'), encoding='utf-8'))
THEME_ZH = {'protein': '蛋白质与细胞生理', 'mobile': '移动元件', 'rna': 'RNA 编辑与修饰', 'code': '遗传密码', 'crispr': 'RNA 引导与防御', 'chrom': '染色体与复制', 'splice': '剪接与加工', 'immune': '免疫与受体', 'epi': 'DNA 修饰', 'virus': '病毒与噬菌体', 'organelle': '细胞器与内共生', 'other': '其他'}
DIMS = ['S', 'A', 'P', 'N', 'E', 'T', 'L', 'H']
DIM_ZH = {'S': '科学意义', 'A': '应用转化', 'P': '普遍性', 'N': '新颖性', 'E': '证据强度', 'T': '可验证性', 'L': '杠杆效应', 'H': '健康相关性'}
DIM_FULL = {'S': '科学意义 Scientific significance', 'A': '应用转化价值 Application value', 'P': '普遍性 Generality', 'N': '新颖性 / 意外度 Novelty', 'E': '证据强度 Evidence', 'T': '可验证性 / 成本 Testability', 'L': '杠杆效应 Leverage', 'H': '人类健康直接相关性 Human health'}
TIER_COLOR = {'tier-10': '#E4572E', 'tier-09': '#B8860B', 'tier-08': '#2E8B57', 'tier-07': '#C73E4A', 'tier-06': '#E08A1E', 'tier-05': '#D94F70', 'tier-04': '#9B2335', 'tier-03': '#7FA650', 'tier-02': '#8FB569', 'tier-01': '#A89B7C'}
TIER_LABEL = {t['code']: t for t in TIERS}
STATUS_COLOR = {'supported': '#2F7D5B', 'testing': '#D9A441', 'open': '#6E8B8A'}
PRI_COLOR = {'P0': '#B23A48', 'P1': '#C08A2E', 'P2': '#4B7F8C', 'P3': '#8A8578'}

def e(s): return html.escape(str(s), quote=True)

top = rows[0]
tcount = Counter(r['tier_code'] for r in rows)
pcount = Counter(r['priority'] for r in rows)
scount = Counter(r['status'] for r in rows)

def tier_bars_svg():
    maxn = max(tcount.values())
    W, row_h = 430, 34
    H = 20 + len(TIERS) * row_h
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="果档分布">']
    for i, t in enumerate(TIERS):
        n = tcount.get(t['code'], 0)
        y = 8 + i * row_h
        w = max(4, 240 * n / maxn)
        col = TIER_COLOR[t['code']]
        out.append(f'<text x="0" y="{y+16}" font-size="13" font-family="Microsoft YaHei,PingFang SC,sans-serif" fill="#2C3A33">{t["emoji"]} {e(t["name"])}</text>')
        out.append(f'<rect x="108" y="{y+3}" width="240" height="15" rx="4" fill="#EEE7D7"/>')
        out.append(f'<rect x="108" y="{y+3}" width="{w:.1f}" height="15" rx="4" fill="{col}"/>')
        out.append(f'<text x="{108+w+8:.1f}" y="{y+16}" font-size="13" font-weight="700" font-family="Georgia,serif" fill="{col}">{n}</text>')
    out.append('</svg>')
    return ''.join(out)

def dim_means_svg():
    means = summ['dim_means']
    W, row_h = 430, 32
    H = 14 + 8 * row_h + 16
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="八维均值">']
    for i, d in enumerate(DIMS):
        y = 8 + i * row_h
        v = means[d]
        w = 250 * v / 10
        col = '#2F7D5B' if d in 'SAPNLH' else '#4B7F8C'
        out.append(f'<text x="0" y="{y+16}" font-size="13" font-family="Microsoft YaHei,PingFang SC,sans-serif" fill="#2C3A33"><tspan font-weight="700">{d}</tspan>  {e(DIM_ZH[d])}</text>')
        out.append(f'<rect x="116" y="{y+4}" width="250" height="14" rx="4" fill="#EEE7D7"/>')
        out.append(f'<rect x="116" y="{y+4}" width="{w:.1f}" height="14" rx="4" fill="{col}"/>')
        out.append(f'<text x="{116+w+8:.1f}" y="{y+16}" font-size="13" font-weight="700" font-family="Georgia,serif" fill="#2C3A33">{v:.1f}</text>')
    out.append('</svg>')
    return ''.join(out)

def scatter_svg():
    W, H = 900, 430
    L, R, T, B = 62, 30, 26, 52
    pw, ph = W - L - R, H - T - B
    xmin, xmax, ymin, ymax = 20, 82, 20, 100
    def X(v): return L + (v - xmin) / (xmax - xmin) * pw
    def Y(v): return T + (ymax - v) / (ymax - ymin) * ph
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="ITI-CTI 散点图">']
    for gx in range(20, 83, 10):
        out.append(f'<line x1="{X(gx):.1f}" y1="{T}" x2="{X(gx):.1f}" y2="{T+ph}" stroke="#E4DBC8" stroke-width="1"/>')
        out.append(f'<text x="{X(gx):.1f}" y="{T+ph+20}" font-size="11.5" text-anchor="middle" fill="#7A776B" font-family="Georgia,serif">{gx}</text>')
    for gy in range(20, 101, 10):
        out.append(f'<line x1="{L}" y1="{Y(gy):.1f}" x2="{L+pw}" y2="{Y(gy):.1f}" stroke="#E4DBC8" stroke-width="1"/>')
        out.append(f'<text x="{L-9}" y="{Y(gy)+4:.1f}" font-size="11.5" text-anchor="end" fill="#7A776B" font-family="Georgia,serif">{gy}</text>')
    # priority quadrant lines
    out.append(f'<line x1="{X(57):.1f}" y1="{T}" x2="{X(57):.1f}" y2="{T+ph}" stroke="#C9BFA8" stroke-width="1.2" stroke-dasharray="4 5"/>')
    out.append(f'<line x1="{L}" y1="{Y(62):.1f}" x2="{L+pw}" y2="{Y(62):.1f}" stroke="#C9BFA8" stroke-width="1.2" stroke-dasharray="4 5"/>')
    out.append(f'<text x="{L+pw-10:.1f}" y="{T+ph-10}" font-size="11.5" text-anchor="end" fill="#8B8473">高重要性 · 高熟度（P0/P1 核心区）</text>')
    out.append(f'<text x="{L+8}" y="{T+16}" font-size="11.5" fill="#8B8473">高重要性 · 低熟度（长期机会区）</text>')
    out.append(f'<text x="{L+8}" y="{T+ph-10}" font-size="11.5" fill="#8B8473">低重要性 · 低熟度</text>')
    for r in sorted(rows, key=lambda z: z['ITI']):
        cx, cy = X(r['ITI']), Y(r['CTI'])
        col = STATUS_COLOR[r['status']]
        rr = 4.2 + 0.22 * r['A']
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="{col}" fill-opacity=".72" stroke="#fff" stroke-width=".8"><title>#{r["id"]} {e(r["title_cn"])}｜ITI {r["ITI"]} · CTI {r["CTI"]}｜{r["tier_emoji"]}{r["tier_name"]}</title></circle>')
    labels = rows[:8] + [r for r in rows if r['id'] == 290]
    seen = set(); boxes = []
    for r in labels:
        if r['id'] in seen: continue
        seen.add(r['id'])
        cx, cy = X(r['ITI']), Y(r['CTI'])
        txt = f'#{r["id"]} {r["ITI"]:.0f}'
        tw = 7.0 * len(txt) + 4
        placed = False
        for dx, dy, anchor in [(8, -8, 'start'), (8, 14, 'start'), (-8, -8, 'end'), (-8, 14, 'end'), (8, -24, 'start'), (-8, 26, 'end'), (8, 30, 'start'), (-8, -22, 'end')]:
            tx = cx + dx; ty = cy + dy
            x0 = tx if anchor == 'start' else tx - tw
            box = (x0, ty - 11, x0 + tw, ty + 2)
            if box[0] < L or box[2] > L + pw or box[1] < T or box[3] > T + ph: continue
            if any(not (box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3]) for b in boxes): continue
            boxes.append(box); placed = True
            out.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="11.5" text-anchor="{anchor}" fill="#1E2D25" font-family="Microsoft YaHei,PingFang SC,sans-serif" font-weight="600">{txt}</text>')
            break
        if not placed:
            out.append(f'<text x="{cx+8:.1f}" y="{cy-8:.1f}" font-size="11" fill="#1E2D25" font-family="Microsoft YaHei,PingFang SC,sans-serif" font-weight="600">{txt}</text>')
    out.append(f'<text x="{L+pw/2:.1f}" y="{H-10}" text-anchor="middle" font-size="12.5" fill="#4B574F" font-family="Microsoft YaHei,PingFang SC,sans-serif">青果指数 ITI（如果成立有多重要，0–100）→</text>')
    out.append(f'<text transform="translate(17,{T+ph/2:.1f}) rotate(-90)" text-anchor="middle" font-size="12.5" fill="#4B574F" font-family="Microsoft YaHei,PingFang SC,sans-serif">熟度指数 CTI（现在有多近，0–100）→</text>')
    out.append('</svg>')
    return ''.join(out)

def leaders():
    out = []
    for d in DIMS:
        top3 = sorted(rows, key=lambda r: (-r[d], -r['ITI']))[:3]
        items = ''.join(f'<li><span class="lid">#{r["id"]}</span><span class="lt">{e(r["title_cn"])}</span><b>{r[d]}</b></li>' for r in top3)
        out.append(f'<div class="lead-card"><div class="lh"><span class="ld">{d}</span><span class="ln">{e(DIM_ZH[d])}</span></div><ol>{items}</ol></div>')
    return ''.join(out)

def hero_top(r):
    return f'''<div class="hero-top">
      <div class="ht-label">本期果王 · TOP 1</div>
      <div class="ht-emoji">{r["tier_emoji"]}</div>
      <div class="ht-tier">{e(r["tier_name"])} · ITI {r["ITI"]} · CTI {r["CTI"]}</div>
      <div class="ht-title">#{r["id"]} {e(r["title_cn"])}</div>
      <div class="ht-why">{e(r["why"])}</div>
    </div>'''

stats_cards = f'''
  <div class="st"><div class="sk">{len(rows)}</div><div class="stt">条猜想 · 8 维评分</div></div>
  <div class="st"><div class="sk">{summ["iti_mean"]}</div><div class="stt">ITI 均值 · 中位 {summ["iti_median"]}</div></div>
  <div class="st hl"><div class="sk">{summ["iti_max"]}</div><div class="stt">最高青果指数</div></div>
  <div class="st"><div class="sk">{pcount.get("P0",0)} / {pcount.get("P1",0)}</div><div class="stt">P0 立刻抢收 / P1 优先验证</div></div>
  <div class="st"><div class="sk">{scount.get("supported",0)} · {scount.get("testing",0)} · {scount.get("open",0)}</div><div class="stt">已熟 · 转色中 · 青果</div></div>
  <div class="st"><div class="sk">6+1</div><div class="stt">评分智能体 + 审计智能体</div></div>
'''

DATA_JS = json.dumps([dict(id=r['id'], rank=r['rank'], title=r['title_cn'], gist=r['gist_cn'], status=r['status'], status_zh=r['status_zh'], theme=r['theme'], theme_zh=THEME_ZH.get(r['theme'], r['theme']), S=r['S'], A=r['A'], P=r['P'], N=r['N'], E=r['E'], T=r['T'], L=r['L'], H=r['H'], ITI=r['ITI'], CTI=r['CTI'], tier=r['tier_code'], emoji=r['tier_emoji'], tier_name=r['tier_name'], tier_desc=r['tier_desc'], priority=r['priority'], why=r['why'], url=r['url'], nrefs=r['nrefs']) for r in rows], ensure_ascii=False)

tier_opts = ''.join(f'<option value="{t["code"]}">{t["emoji"]} {t["name"]}（{tcount.get(t["code"],0)}）</option>' for t in TIERS if tcount.get(t['code'], 0))
theme_opts = ''.join(f'<option value="{k}">{e(v)}（{sum(1 for r in rows if r["theme"]==k)}）</option>' for k, v in THEME_ZH.items() if any(r['theme'] == k for r in rows))

CSS = r'''
:root{--paper:#F5F0E4;--card:#FFFDF7;--ink:#15241D;--ink2:#3B4B42;--muted:#75776B;--line:#DED4BF;--line2:#ECE5D5;--accent:#C24A2C;--green:#1F6F5C;--gold:#B9822A;--serif:"Source Han Serif SC","Noto Serif SC","Songti SC","STSong","SimSun",serif;--sans:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;--mono:"Cascadia Mono","Consolas",monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1160px;margin:0 auto;padding:0 30px}
.hero{position:relative;background:#12251C;color:#F4EFDF;overflow:hidden}
.hero:before{content:"";position:absolute;inset:0;background:radial-gradient(820px 480px at 88% 12%,rgba(224,164,88,.26),transparent 62%),radial-gradient(700px 500px at 2% 100%,rgba(47,125,91,.38),transparent 60%)}
.hero .deco{position:absolute;font-size:120px;opacity:.06;filter:grayscale(.2);user-select:none}
.d1{top:-14px;left:42%}.d2{bottom:-26px;right:6%;font-size:170px}.d3{top:34%;left:-10px;font-size:84px}
.hero-in{position:relative;max-width:1160px;margin:0 auto;padding:58px 30px 70px;display:grid;grid-template-columns:1.2fr .8fr;gap:40px;align-items:center}
.eyebrow{display:inline-flex;align-items:center;gap:9px;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:#D9C9A8;font-weight:700}
.eyebrow i{width:7px;height:7px;border-radius:50%;background:#E7B268;box-shadow:0 0 0 5px rgba(231,178,104,.16)}
.hero h1{font-family:var(--serif);font-size:72px;line-height:1.08;margin:18px 0 8px;letter-spacing:.02em}
.hero h1 .hl{color:#E7B268}
.hero .sub{font-family:var(--serif);font-style:italic;font-size:21px;color:#EADFC6;margin-bottom:16px}
.hero p.lede{font-size:15.5px;color:#D3CEBD;max-width:640px;margin:0 0 20px;line-height:1.85}
.hero p.lede b{color:#FBF7EC}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips span{font-size:11.5px;color:#D5D0BF;border:1px solid rgba(244,239,223,.22);border-radius:999px;padding:4px 12px;background:rgba(255,255,255,.03)}
.chips b{color:#FBF7EC}
.hero-top{background:rgba(255,253,247,.97);color:var(--ink);border-radius:18px;padding:20px 22px 18px;box-shadow:0 26px 60px -28px rgba(0,0,0,.6);border-top:4px solid #E7B268;text-align:center;transform:rotate(.6deg)}
.ht-label{font-size:10.5px;letter-spacing:.2em;color:#B9822A;font-weight:700}
.ht-emoji{font-size:88px;line-height:1.15;margin:4px 0 2px}
.ht-tier{font-family:var(--serif);font-weight:700;font-size:17px;color:#15241D}
.ht-title{font-family:var(--serif);font-size:17px;line-height:1.5;margin:7px 0 6px;font-weight:700}
.ht-why{font-size:12px;color:var(--muted);line-height:1.65}
.stats{max-width:1160px;margin:-38px auto 0;position:relative;z-index:2;padding:0 30px}
.stats-in{display:grid;grid-template-columns:repeat(6,1fr);background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:0 18px 40px -26px rgba(24,35,29,.45);overflow:hidden}
.st{padding:18px 16px 15px;border-left:1px solid var(--line2)}.st:first-child{border-left:0}
.st .sk{font-family:var(--serif);font-size:29px;font-weight:700;line-height:1.15}.st.hl .sk{color:var(--accent)}
.st .stt{font-size:11.5px;color:var(--muted);margin-top:4px;line-height:1.5}
nav.toc{position:sticky;top:0;z-index:20;background:rgba(245,240,228,.93);backdrop-filter:blur(10px);border-bottom:1px solid rgba(222,212,191,.8)}
nav.toc .in{max-width:1160px;margin:0 auto;padding:10px 30px;display:flex;gap:4px;overflow-x:auto;white-space:nowrap;align-items:center}
nav.toc .brand{font-family:var(--serif);font-weight:700;font-size:13.5px;margin-right:12px}
nav.toc a{font-size:12.5px;padding:5px 10px;border-radius:999px;color:var(--ink2)}nav.toc a:hover{background:#E8E0CE}
.sec{max-width:1160px;margin:0 auto;padding:66px 30px 0}
.sec-head{display:flex;gap:18px;align-items:flex-start;margin-bottom:22px}
.num{font-family:var(--serif);font-size:52px;font-weight:700;color:#CDBFA3;line-height:.95}
.kicker{font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--accent);font-weight:700;margin-bottom:5px}
.sec h2{font-family:var(--serif);font-size:32px;line-height:1.25;margin:0 0 6px}
.sec h2 em{font-style:normal;color:var(--accent)}
.sec .intro{color:var(--ink2);max-width:850px;margin:0;font-size:14.5px}
.small-note{font-size:12px;color:var(--muted);line-height:1.7}
.panels{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:14px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.panel h4{font-family:var(--serif);font-size:16px;margin:0 0 8px}
.panel p{font-size:12.5px;color:var(--ink2);margin:0;line-height:1.7}
.formula{font-family:var(--mono);font-size:12.5px;background:#F1EADB;border-radius:8px;padding:9px 10px;margin:6px 0 8px;line-height:1.65;color:#2C3A33}
.landscape{display:grid;grid-template-columns:1.05fr 1fr;gap:14px;margin-top:4px}
.landscape .panel svg{width:100%;height:auto;display:block}
.scatter{grid-column:1/-1}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin-top:6px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
.leaders{display:grid;grid-template-columns:repeat(4,1fr);gap:11px}
.lead-card{background:var(--card);border:1px solid var(--line);border-radius:13px;padding:13px 14px}
.lh{display:flex;align-items:center;gap:8px;margin-bottom:7px}
.ld{width:26px;height:26px;border-radius:8px;background:#1B2E27;color:#F3EEE0;font-family:var(--serif);font-weight:700;display:flex;align-items:center;justify-content:center;font-size:14px}
.ln{font-size:12px;color:var(--muted)}
.lead-card ol{list-style:none;margin:0;padding:0}
.lead-card li{display:flex;align-items:baseline;gap:6px;font-size:12px;padding:4px 0;border-top:1px dashed var(--line2);line-height:1.55}
.lead-card li:first-child{border-top:0}
.lid{font-family:var(--mono);font-size:10.5px;color:var(--muted);flex:none}
.lt{flex:1;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.lead-card b{font-family:var(--serif);font-size:17px;color:var(--accent);flex:none}
.controls{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;display:flex;flex-wrap:wrap;gap:9px 12px;align-items:center;margin-bottom:10px}
.search{flex:1;min-width:230px;position:relative}
.search input{width:100%;border:1px solid var(--line);background:#FAF6EC;border-radius:9px;padding:9px 12px;font-family:var(--sans);font-size:13px;outline:none}
.search input:focus{background:#fff;border-color:#B9A98A}
select{border:1px solid var(--line);background:#FAF6EC;border-radius:9px;padding:8px 10px;font-family:var(--sans);font-size:12.5px;color:var(--ink2);max-width:190px}
.btn-grp{display:flex;gap:5px;flex-wrap:wrap}
.btn-grp button{border:1px solid var(--line);background:transparent;border-radius:999px;padding:5px 11px;font-family:var(--sans);font-size:12px;color:var(--ink2);cursor:pointer;white-space:nowrap}
.btn-grp button.on{background:var(--ink);border-color:var(--ink);color:#F8F4E8}
.count{font-size:12px;color:var(--muted);margin:0 0 8px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
.tablewrap{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.tscroll{max-height:820px;overflow:auto}
table.lb{width:100%;border-collapse:collapse;table-layout:fixed}
table.lb thead th{position:sticky;top:0;z-index:3;background:#F8F3E7;font-size:10px;letter-spacing:.04em;color:var(--muted);text-transform:uppercase;text-align:center;padding:9px 2px;border-bottom:1px solid var(--line);white-space:nowrap}
table.lb thead th.l{text-align:left;padding-left:12px}
table.lb th.sortable{cursor:pointer}table.lb th.sortable:hover{color:var(--accent)}
table.lb td{padding:9px 5px;border-bottom:1px solid var(--line2);text-align:center;vertical-align:middle;font-size:12.5px}
table.lb tr.row{cursor:pointer}table.lb tr.row:hover td{background:#FBF7EA}
table.lb td.st{width:46px}
table.lb td.rk{font-family:var(--serif);font-weight:700;font-size:14px;color:#6B675A;padding-left:8px}
table.lb td.fr{font-size:10.5px;line-height:1.3;white-space:nowrap;overflow:hidden}
table.lb td.fr .fe{font-size:22px;display:block;line-height:1.15}
table.lb td.title{text-align:left;padding-left:4px;overflow:hidden}
table.lb .tid{font-family:var(--mono);font-size:10.5px;color:#9A917D;margin-right:5px}
table.lb .tt{font-weight:600;font-size:13px;line-height:1.5;color:var(--ink)}
table.lb .tg{display:block;font-size:11px;color:var(--muted);line-height:1.55;margin-top:1px}
table.lb td.sc{font-family:Georgia,serif;font-weight:700;font-size:12px;padding:9px 2px}
table.lb td.iti{font-family:Georgia,serif;font-weight:700;font-size:14px}
table.lb td.iti .b{display:block;height:4px;border-radius:2px;background:#E8E0CF;margin-top:3px;overflow:hidden}
table.lb td.iti .b i{display:block;height:100%;background:var(--accent)}
table.lb td.cti{font-family:Georgia,serif;font-size:12px;color:#4B5B52}
table.lb td.pr{padding:9px 2px}
.prb{display:inline-block;font-size:9.5px;font-weight:700;color:#fff;border-radius:5px;padding:1px 5px;white-space:nowrap}
.mbadge{display:inline-block;font-size:9.5px;font-weight:700;border-radius:999px;padding:2px 5px;white-space:nowrap;line-height:1.5}
.empty{padding:36px;text-align:center;color:var(--muted);font-size:13px;display:none}
.modal{position:fixed;inset:0;background:rgba(14,24,19,.55);display:none;align-items:center;justify-content:center;z-index:100;padding:20px}
.modal.on{display:flex}
.mbox{background:var(--card);border-radius:18px;max-width:680px;width:100%;max-height:88vh;overflow:auto;padding:24px 26px;box-shadow:0 30px 80px -20px rgba(0,0,0,.5);position:relative}
.mclose{position:absolute;right:14px;top:12px;border:0;background:#F0E9D9;border-radius:50%;width:30px;height:30px;cursor:pointer;font-size:15px;color:var(--ink2)}
.mtop{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}
.mbadge{font-size:11px;font-weight:700;border-radius:999px;padding:2px 9px}
.mbox h3{font-family:var(--serif);font-size:22px;line-height:1.45;margin:4px 0 6px}
.mbox .mg{font-size:13.5px;color:var(--ink2);margin:0 0 14px;line-height:1.75}
.mgrid{display:grid;grid-template-columns:1fr 1fr;gap:6px 14px;margin:12px 0}
.mrow{display:flex;align-items:center;gap:8px;font-size:12px}
.mrow .mn{width:132px;color:var(--ink2);flex:none}.mrow .mv{width:22px;font-family:Georgia,serif;font-weight:700;text-align:right;flex:none}
.mrow .mb{flex:1;height:7px;border-radius:4px;background:#EDE6D6;overflow:hidden}.mrow .mb i{display:block;height:100%;border-radius:4px}
.mwhy{background:#F6F0E2;border-left:3px solid var(--accent);border-radius:0 8px 8px 0;padding:9px 12px;font-size:13px;line-height:1.7;color:var(--ink2);margin:10px 0}
.mfoot{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;font-size:12px;color:var(--muted);margin-top:10px}
.mfoot a{color:var(--accent);font-weight:600}
.audit{display:grid;grid-template-columns:1.1fr .9fr;gap:14px}
.audit .panel{padding:18px 20px}
.audit ul{margin:0;padding-left:18px}.audit li{font-size:12.5px;color:var(--ink2);line-height:1.8}
.credit{background:#1B2E27;color:#D8D3C2;border-radius:16px;padding:22px 26px;margin-top:16px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:center}
.credit b{color:#FBF7EC;font-family:var(--serif);font-size:17px;display:block;margin-bottom:3px}
.credit p{margin:0;font-size:12.5px;line-height:1.75;max-width:720px}
.credit a{color:#E7B268;font-weight:600}
footer{margin-top:60px;background:#12251C;color:#B8B3A1;padding:26px 0 32px;font-size:12px}
footer .in{max-width:1160px;margin:0 auto;padding:0 30px;display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}
@media(max-width:980px){.hero-in{grid-template-columns:1fr}.hero h1{font-size:54px}.stats-in{grid-template-columns:repeat(3,1fr)}.st:nth-child(4){border-left:0}.st:nth-child(n+4){border-top:1px solid var(--line2)}.panels,.leaders{grid-template-columns:1fr 1fr}.landscape{grid-template-columns:1fr}.scatter{grid-column:auto}.audit{grid-template-columns:1fr}table.lb td.sc{width:24px}}
@media(max-width:640px){.panels,.leaders{grid-template-columns:1fr}.hero h1{font-size:42px}.stats-in{grid-template-columns:repeat(2,1fr)}.sec{padding:48px 18px 0}.wrap,.hero-in,.stats,nav.toc .in{padding-left:18px;padding-right:18px}.mgrid{grid-template-columns:1fr}}
@media print{body{background:#fff}.hero{border-radius:12px}nav.toc,.controls,.modal,.count{display:none!important}.tscroll{max-height:none;overflow:visible}table.lb tr{break-inside:avoid}.sec{padding-top:26px}}
'''

JS = r'''
const DATA = __DATA__;
const DIMS = ['S','A','P','N','E','T','L','H'];
const TIER_ORDER = ['tier-10','tier-09','tier-08','tier-07','tier-06','tier-05','tier-04','tier-03','tier-02','tier-01'];
const TCOLOR = {'tier-10':'#E4572E','tier-09':'#B8860B','tier-08':'#2E8B57','tier-07':'#C73E4A','tier-06':'#E08A1E','tier-05':'#D94F70','tier-04':'#9B2335','tier-03':'#7FA650','tier-02':'#8FB569','tier-01':'#A89B7C'};
const PCOLOR = {'P0':'#B23A48','P1':'#C08A2E','P2':'#4B7F8C','P3':'#8A8578'};
const SCOLOR = {supported:['#E1F0E8','#1F6F4F'],testing:['#F7EBD3','#8F6315'],open:['#ECE7DA','#6F6A5C']};
const state = {q:'',tier:'all',status:'all',pri:'all',theme:'all',sort:'ITI'};
const tbody = document.getElementById('tbody');
const cntEl = document.getElementById('cnt');
const emptyEl = document.getElementById('empty');

function heat(v, kind){
  // conditional dims warm; E/T cool
  const warm = kind === 'cond';
  const a = 0.08 + 0.72 * (v/10);
  return warm ? `rgba(194,74,44,${a.toFixed(2)})` : `rgba(47,125,111,${a.toFixed(2)})`;
}
function fmtWhy(s){ return (s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
function render(){
  const q = state.q.trim().toLowerCase();
  let list = DATA.filter(r=>{
    if(state.tier!=='all' && r.tier!==state.tier) return false;
    if(state.status!=='all' && r.status!==state.status) return false;
    if(state.pri!=='all' && r.priority!==state.pri) return false;
    if(state.theme!=='all' && r.theme!==state.theme) return false;
    if(q){ const s = (r.id+' '+r.title+' '+r.gist+' '+r.why+' '+r.theme_zh).toLowerCase(); if(s.indexOf(q)===-1) return false; }
    return true;
  });
  const key = state.sort;
  list.sort((a,b)=>{
    if(key==='rank') return a.rank-b.rank;
    if(key==='ITI') return b.ITI-a.ITI || b.CTI-a.CTI || a.id-b.id;
    if(key==='CTI') return b.CTI-a.CTI || b.ITI-a.ITI;
    return b[key]-a[key] || b.ITI-a.ITI;
  });
  let html='';
  list.forEach((r,idx)=>{
    const sc = DIMS.map(d=>{
      const col = (d==='E'||d==='T') ? '#fff' : '#fff';
      return `<td class="sc" style="background:${heat(r[d], (d==='E'||d==='T')?'ev':'cond')};color:${r[d]>=6?'#fff':'#3B2A24'}" title="${d} ${r[d]}/10">${r[d]}</td>`;
    }).join('');
    const st = SCOLOR[r.status];
    html += `<tr class="row" data-id="${r.id}">
      <td class="rk">${idx+1}</td>
      <td class="fr" style="color:${TCOLOR[r.tier]}"><span class="fe">${r.emoji}</span>${r.tier_name}</td>
      <td class="title"><span class="tid">#${r.id}</span><span class="tt">${r.title.replace(/</g,'&lt;')}</span><span class="tg">${r.gist.replace(/</g,'&lt;')}</span></td>
      ${sc}
      <td class="iti" style="color:${TCOLOR[r.tier]}">${r.ITI.toFixed(1)}<span class="b"><i style="width:${Math.min(100,r.ITI)}%;background:${TCOLOR[r.tier]}"></i></span></td>
      <td class="cti">${r.CTI.toFixed(1)}</td>
      <td class="pr"><span class="prb" style="background:${PCOLOR[r.priority]}">${r.priority}</span></td>
      <td class="st"><span class="mbadge" style="background:${st[0]};color:${st[1]}">${r.status_zh}</span></td>
    </tr>`;
  });
  tbody.innerHTML = html;
  cntEl.textContent = list.length;
  emptyEl.style.display = list.length ? 'none' : 'block';
  document.querySelectorAll('table.lb thead th.sortable').forEach(th=>{ th.textContent = th.textContent.replace(/ [▲▼]$/,''); });
  const active = document.querySelector(`table.lb thead th[data-sort="${key}"]`);
  if(active) active.textContent = active.textContent + (key==='rank'||key==='CTI' ? ' ▼' : ' ▼');
}

function openModal(id){
  const r = DATA.find(x=>x.id===+id); if(!r) return;
  const st = SCOLOR[r.status];
  const rows = DIMS.map(d=>{
    const c = (d==='E'||d==='T') ? '#2F7D6B' : '#C24A2C';
    return `<div class="mrow"><span class="mn"><b>${d}</b> ${DIMZH[d]}</span><span class="mv">${r[d]}</span><span class="mb"><i style="width:${r[d]*10}%;background:${c}"></i></span></div>`;
  }).join('');
  document.getElementById('mbox').innerHTML = `
    <button class="mclose" onclick="closeModal()">✕</button>
    <div class="mtop"><span class="badge" style="background:#F1EBDB;color:#6B6558">${r.emoji} ${r.tier_name}</span>
      <span class="mbadge" style="background:${st[0]};color:${st[1]}">${r.status_zh}</span>
      <span class="prb" style="background:${PCOLOR[r.priority]}">${r.priority} ${PRIZH[r.priority]}</span>
      <span class="badge" style="background:#F1EBDB;color:#6B6558">排名 ${r.rank} / 270</span></div>
    <h3>#${r.id} ${r.title}</h3>
    <p class="mg">${r.gist}</p>
    <div class="mgrid">${rows}</div>
    <div class="mwhy"><b>计分理由：</b>${r.why}</div>
    <div class="mfoot"><span>ITI <b>${r.ITI.toFixed(1)}</b> · CTI <b>${r.CTI.toFixed(1)}</b> · ${r.theme_zh} · 引用 ${r.nrefs} 篇</span><a href="${r.url}" target="_blank" rel="noopener">查看原文 #${r.id} ↗</a></div>`;
  document.getElementById('modal').classList.add('on');
}
function closeModal(){ document.getElementById('modal').classList.remove('on'); }
const DIMZH = {S:'科学意义',A:'应用转化价值',P:'普遍性',N:'新颖性/意外度',E:'证据强度',T:'可验证性/成本',L:'杠杆效应',H:'人类健康相关性'};
const PRIZH = {P0:'立刻抢收',P1:'优先验证',P2:'跟踪观察',P3:'归档备查'};

document.getElementById('q').addEventListener('input', e=>{ state.q=e.target.value; render(); });
document.getElementById('ftier').addEventListener('change', e=>{ state.tier=e.target.value; render(); });
document.getElementById('fstatus').addEventListener('change', e=>{ state.status=e.target.value; render(); });
document.getElementById('fpri').addEventListener('change', e=>{ state.pri=e.target.value; render(); });
document.getElementById('ftheme').addEventListener('change', e=>{ state.theme=e.target.value; render(); });
document.getElementById('fsort').addEventListener('change', e=>{ state.sort=e.target.value; render(); });
document.querySelectorAll('table.lb thead th.sortable').forEach(th=>{ th.addEventListener('click', ()=>{ state.sort = th.dataset.sort; document.getElementById('fsort').value = state.sort; render(); }); });
tbody.addEventListener('click', e=>{ const tr=e.target.closest('tr.row'); if(tr) openModal(tr.dataset.id); });
document.getElementById('modal').addEventListener('click', e=>{ if(e.target.id==='modal') closeModal(); });
document.addEventListener('keydown', e=>{ if(e.key==='Escape') closeModal(); });
render();
'''

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>青果狂摘 · Genome Gazing 270 条猜想「如果验证」重要性榜单</title>
<meta name="description" content="青果狂摘：对 Claude Conjectures Genome Gazing 全部 270 条生物学猜想进行八维评分（科学意义、应用转化、普遍性、新颖性、证据强度、可验证性、杠杆效应、人类健康相关性），给出青果指数、果档与行动优先级。">
<style>__CSS__</style>
</head>
<body>
<header class="hero">
  <div class="deco d1">🍏</div><div class="deco d2">🍉</div><div class="deco d3">🍈</div>
  <div class="hero-in">
    <div>
      <div class="eyebrow"><i></i>QingGuoKuangZhai · 青果狂摘 · 生物猜想版</div>
      <h1>如果这些猜想<span class="hl">熟了</span></h1>
      <div class="sub">Genome Gazing 270 条 · “如果验证”重要性榜单</div>
      <p class="lede">青果是还没熟的果。<b>青果狂摘</b>不问“它现在有多少证据”，而问：<b>如果明天被独立实验证实，它有多重要？现在又离证实有多近？</b> 270 条猜想 × 8 个维度 × 6 个评分智能体并行评分 + 1 个独立审计智能体。</p>
      <div class="chips"><span>Rubric 8D <b>v1.0</b></span><span>评分规范 <b>2026-12-18</b></span><span>数据源 <b>Claude Conjectures</b></span><span>致谢体例 <b>小果狂摘</b></span><span>交互榜单 <b>可排序 / 可筛选</b></span></div>
    </div>
    __HERO_TOP__
  </div>
</header>
<div class="stats"><div class="stats-in">__STATS__</div></div>
<nav class="toc"><div class="in"><span class="brand">🍏 青果狂摘</span><a href="#method">怎么读</a><a href="#landscape">全景</a><a href="#leaders">单项榜首</a><a href="#board">完整榜单</a><a href="#audit">方法 · 审计 · 致谢</a><span style="flex:1"></span><a href="#board" style="color:#C24A2C;font-weight:700">直达 270 条 ↓</a></div></nav>
<main>
<section class="sec" id="method">
  <div class="sec-head"><div class="num">01</div><div><div class="kicker">How to read</div><h2>怎么读这张榜：<em>条件重要性 ≠ 它为真的概率</em></h2></div></div>
  <div class="panels">
    <div class="panel"><h4>青果指数 ITI · 如果成立有多重要</h4><div class="formula">ITI = 10 × (0.28·S + 0.20·A + 0.15·P + 0.15·N + 0.12·L + 0.10·H)</div><p>六个“条件重要性”维度：科学意义 S、应用转化 A、普遍性 P、新颖性 N、杠杆效应 L、人类健康 H。只问“若成立”，不因证据弱而扣分。</p></div>
    <div class="panel"><h4>熟度指数 CTI · 现在离摘到有多近</h4><div class="formula">CTI = 10 × (0.60·E + 0.40·T)</div><p>证据强度 E（已实验支持=10，在测≤9）与可验证性/成本 T（越高越省事）。CTI 不进入 ITI，只决定行动优先级。</p></div>
    <div class="panel"><h4>果档与优先级</h4><p><b>果档</b>按 ITI 分 10 档：💥 地球爆炸果 ≥85 · 🍈 榴莲 ≥77 · 🍉 西瓜 ≥69 · 🍎 苹果 ≥61 · 🍊 橘子 ≥53 · 🍓 草莓 ≥45 · 🍒 樱桃 ≥37 · 🍏 小青果 ≥29 · 🍃 嫩叶 ≥21 · 🌱 种子 &lt;21。</p><p style="margin-top:6px"><b>P0 立刻抢收</b>：已熟且 ITI≥55，或 ITI≥65 且 CTI≥72；<b>P1 优先验证</b>：ITI≥57 或 ITI≥50 且 CTI≥62；<b>P2 跟踪</b>：ITI≥42；其余 P3 归档。</p></div>
  </div>
  <p class="small-note">青果 ≠ 错误，已熟 ≠ 定论。评分是对“如果成立”的启发式编辑判断，不是事实验证、同行评审、资助或医疗建议。中文标题为编译改写。</p>
</section>

<section class="sec" id="landscape">
  <div class="sec-head"><div class="num">02</div><div><div class="kicker">Landscape</div><h2>全景：<em>重要性与成熟度并不同步</em></h2></div></div>
  <div class="landscape">
    <div class="panel scatter"><h4>270 条猜想在“重要性 × 熟度”平面上的位置</h4>__SCATTER__<div class="legend"><span><i style="background:#2F7D5B"></i>已熟（已实验支持 4）</span><span><i style="background:#D9A441"></i>转色中（在测 18）</span><span><i style="background:#6E8B8A"></i>青果（未验证 248）</span><span>圆点越大：应用转化价值 A 越高</span></div></div>
    <div class="panel"><h4>果档分布（按 ITI）</h4>__TIERBARS__</div>
    <div class="panel"><h4>八维均值：证据与可行性明显偏低</h4>__DIMMEANS__<p class="small-note" style="margin-top:6px">S/A/P/N/L/H 为条件重要性维度；E/T 为当下可信度与可行性维度。</p></div>
  </div>
</section>

<section class="sec" id="leaders">
  <div class="sec-head"><div class="num">03</div><div><div class="kicker">Dimension Leaders</div><h2>各维度单项榜首：<em>谁在哪个维度最突出</em></h2></div></div>
  <div class="leaders">__LEADERS__</div>
</section>

<section class="sec" id="board">
  <div class="sec-head"><div class="num">04</div><div><div class="kicker">Leaderboard</div><h2>完整榜单：<em>270 条，可按任一维度排序</em></h2></div></div>
  <div class="controls">
    <div class="search"><input id="q" type="search" placeholder="搜索编号、基因、物种或关键词…" autocomplete="off"></div>
    <select id="ftier"><option value="all">全部果档</option>__TIER_OPTS__</select>
    <select id="fstatus"><option value="all">全部状态</option><option value="supported">已熟（4）</option><option value="testing">转色中（18）</option><option value="open">青果（248）</option></select>
    <select id="fpri"><option value="all">全部优先级</option><option value="P0">P0 立刻抢收</option><option value="P1">P1 优先验证</option><option value="P2">P2 跟踪观察</option><option value="P3">P3 归档备查</option></select>
    <select id="ftheme"><option value="all">全部主题</option>__THEME_OPTS__</select>
    <select id="fsort"><option value="ITI">排序：青果指数 ITI</option><option value="CTI">排序：熟度指数 CTI</option><option value="S">排序：科学意义 S</option><option value="A">排序：应用转化 A</option><option value="P">排序：普遍性 P</option><option value="N">排序：新颖性 N</option><option value="E">排序：证据强度 E</option><option value="T">排序：可验证性 T</option><option value="L">排序：杠杆效应 L</option><option value="H">排序：健康相关性 H</option><option value="rank">排序：原始名次</option></select>
  </div>
  <div class="count"><span>显示 <b id="cnt">270</b> / 270 条 · 点击任意行查看八维详情与计分理由</span><span>数字颜色越深＝该维分越高（E/T 为绿色系）</span></div>
  <div class="tablewrap"><div class="tscroll"><table class="lb">
    <colgroup><col style="width:34px"><col style="width:62px"><col><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:27px"><col style="width:62px"><col style="width:44px"><col style="width:42px"><col style="width:48px"></colgroup>
    <thead><tr>
      <th class="l">#</th><th class="l">果档</th><th class="l">猜想（中文编译）</th>
      <th class="sortable" data-sort="S" title="科学意义">S</th><th class="sortable" data-sort="A" title="应用转化">A</th><th class="sortable" data-sort="P" title="普遍性">P</th><th class="sortable" data-sort="N" title="新颖性">N</th><th class="sortable" data-sort="E" title="证据强度">E</th><th class="sortable" data-sort="T" title="可验证性">T</th><th class="sortable" data-sort="L" title="杠杆效应">L</th><th class="sortable" data-sort="H" title="健康相关性">H</th>
      <th class="sortable" data-sort="ITI" title="青果指数">ITI</th><th class="sortable" data-sort="CTI" title="熟度指数">CTI</th><th>优先级</th><th>状态</th>
    </tr></thead>
    <tbody id="tbody"></tbody>
  </table></div><div class="empty" id="empty">没有匹配的猜想，换个关键词或清除筛选。</div></div>
</section>

<section class="sec" id="audit">
  <div class="sec-head"><div class="num">05</div><div><div class="kicker">Method · Audit · Credit</div><h2>方法、审计与<em>致谢</em></h2></div></div>
  <div class="audit">
    <div class="panel"><h4>多智能体评分流程</h4><ul>
      <li><b>切片</b>：270 条按编号切成 6 批 × 45 条，每批含标题、一句话解读、状态与原文摘要。</li>
      <li><b>并行评分</b>：6 个评分智能体独立读 Rubric 8D，按 8 维各给 0–10 整数分并写计分理由；<b>12 条锚点分数强制锁定</b>。</li>
      <li><b>校验</b>：脚本检查 270/270 覆盖、整数范围、锚点一致、E 与验证状态规则（supported→E=10；testing→E≤9）。</li>
      <li><b>独立审计</b>：1 个未参与首轮评分的审计智能体复核 Top 20、Bottom 10、极端组合与批间漂移，提出修正并记录。</li>
      <li><b>合成</b>：按公开权重计算 ITI/CTI、果档、P0–P3；全部分数与理由可下载复算。</li>
    </ul></div>
    <div class="panel"><h4>边界与免责</h4><ul>
      <li><b>条件重要性</b>是“如果成立”的编辑判断，不是“它为真的概率”。</li>
      <li>官网原文由 AI 生成、经科学家修订但未同行评审；部分猜想可能已是已知现象。</li>
      <li>S/A/P/N/L/H 与 E/T 分开看：高 ITI 低 CTI 是“长期机会”，低 ITI 高 CTI 是“已熟的小果子”。</li>
      <li>权重、锚点与果档是公开约定的尺度；欢迎改权重后自行复算。</li>
      <li>本榜单不构成科研立项、资助、投资或医疗建议。</li>
    </ul></div>
  </div>
  <div class="credit"><div><b>致谢 · 原版《小果狂摘》</b><p>体例与“果档”趣味外壳受 <a href="https://github.com/CappuChira/XiaoGuoKuangZhai" target="_blank" rel="noopener">CappuChira/XiaoGuoKuangZhai</a> 启发；原版面向已完成数学/工程成果的实际增量，本仓库（青果狂摘 v1.0.0）将内核重构为面向未验证生物学猜想的八维条件评分。原仓库与本文均采用 MIT License。</p></div><a href="https://github.com/CappuChira/XiaoGuoKuangZhai" target="_blank" rel="noopener" style="background:#E7B268;color:#1B2E27;font-weight:700;padding:10px 16px;border-radius:999px;font-size:12.5px;white-space:nowrap">查看原版小果狂摘 ↗</a></div>
</section>
</main>
<div class="modal" id="modal"><div class="mbox" id="mbox"></div></div>
<footer><div class="in"><div><b>青果狂摘 QingGuoKuangZhai</b> 生物猜想“如果验证”重要性评估 · Skill v1.0.0 · Rubric 8D v1.0</div><div>数据源：Claude Conjectures · Genome Gazing ｜ 评分日 2026-12-18 ｜ 致谢 CappuChira/XiaoGuoKuangZhai</div></div></footer>
<script>__JS__</script>
</body>
</html>'''

html_doc = (HTML.replace('__CSS__', CSS).replace('__HERO_TOP__', hero_top(top)).replace('__STATS__', stats_cards)
            .replace('__SCATTER__', scatter_svg()).replace('__TIERBARS__', tier_bars_svg()).replace('__DIMMEANS__', dim_means_svg())
            .replace('__LEADERS__', leaders()).replace('__TIER_OPTS__', tier_opts).replace('__THEME_OPTS__', theme_opts)
            .replace('__JS__', JS.replace('__DATA__', DATA_JS)))
out = os.path.join(ROOT, 'leaderboard.html')
open(out, 'w', encoding='utf-8').write(html_doc)
print('written', out, len(html_doc))
