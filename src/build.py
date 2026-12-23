#!/usr/bin/env python3
"""まろんグループホーム サイト生成スクリプト
使い方: python3 src/build.py [出力先]   (既定: リポジトリ直下＝公開フォルダ)
- ホーム情報: homes.json
- ブログ: posts/YYYY-MM-DD-slug.md （先頭に title/date/category/images、--- の後に本文）
"""
import json, os, re, sys, html, shutil, glob

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, ".."))
DRAFT = os.environ.get("DRAFT", "")  # 下書き表示用の帯
SITE = "https://maron.aroxjapan.com"
TEL, TEL_RAW = "0476-50-2642", "0476502642"
MAIL = "info.maron@aroxjapan.com"
FORM = json.load(open(os.path.join(SRC, "form.json"))) if os.path.exists(os.path.join(SRC, "form.json")) else {}

e = html.escape
data = json.load(open(os.path.join(SRC, "homes.json")))
HOMES = sorted(data["homes"], key=lambda h: (h["status"] not in ("open","soon"), h["id"]))
STATUS = {"full": "満室", "soon": "空き予定", "open": "空室あり", "planned": "開設予定"}

def md(text):
    out, lst = [], []
    def flush():
        if lst:
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in lst) + "</ul>"); lst.clear()
    for block in text.strip().split("\n"):
        s = block.strip()
        if s.startswith("- "):
            lst.append(s[2:]); continue
        flush()
        if not s: continue
        if s.startswith("## "): out.append(f"<h2>{e(s[3:])}</h2>")
        else: out.append(f"<p>{e(s)}</p>")
    flush()
    return "\n".join(out)

def load_posts():
    posts = []
    for f in sorted(glob.glob(os.path.join(SRC, "posts", "*.md")), reverse=True):
        head, body = open(f, encoding="utf-8").read().split("\n---\n", 1)
        meta = dict(l.split(": ", 1) if ": " in l else (l.rstrip(":"), "") for l in head.strip().split("\n"))
        slug = os.path.basename(f)[:-3]
        imgs = [x.strip() for x in meta.get("images", "").split(",") if x.strip()]
        plain = re.sub(r"^(## |- )", "", body, flags=re.M).replace("\n", " ")
        vids = [x.strip() for x in meta.get("videos", "").split(",") if x.strip()]
        posts.append(dict(slug=slug, title=meta["title"], date=meta["date"], cat=meta.get("category", "お知らせ"),
                          imgs=imgs, vids=vids, body=body, excerpt=plain.strip()[:60] + "…"))
    return posts

def page(title, desc, body, depth=0, canonical=""):
    p = "../" * depth
    full = title if title.startswith("まろん") else f"{title}｜まろんグループホーム（千葉県印西市）"
    draft = f'<div class="draft">{e(DRAFT)}</div>' if DRAFT else ""
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:image" content="{SITE}/img/gh5-living.jpg">
{f'<link rel="canonical" href="{SITE}/{canonical}">' if canonical is not None else ''}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}style.css">
<link rel="icon" href="{p}img/favicon.png" type="image/png"><link rel="apple-touch-icon" href="{p}img/apple-touch-icon.png">
</head><body>
{draft}
<header class="top"><div class="wrap">
<a class="logo" href="{p}index.html">{logo(p,40)}まろんグループホーム</a>
<button class="menu-btn" aria-expanded="false" aria-controls="gnav">メニュー</button>
<nav class="gnav" id="gnav" aria-label="メニュー">
<a href="{p}index.html#homes">ホーム一覧</a><a href="{p}blog/index.html">ブログ</a><a href="{p}index.html#about">私たちについて</a><a href="{p}index.html#cost">費用</a><a href="{p}index.html#faq">よくある質問</a><a href="{p}recruit.html">職員募集</a><a href="{p}contact.html">お問い合わせ</a>
</nav></div></header>
<main>{body}</main>
<footer><div class="wrap">
<nav><a href="{p}index.html">トップ</a><a href="{p}index.html#homes">ホーム一覧</a><a href="{p}blog/index.html">ブログ</a><a href="{p}contact.html">お問い合わせ</a><a href="{p}recruit.html">職員募集</a><a href="https://www.aroxjapan.com/">運営会社</a></nav>
<p>まろんグループホーム（障がい者グループホーム／共同生活援助）<br>運営：AROXジャパン合同会社　〒270-1318 千葉県印西市小林3357-11　TEL {TEL}</p>
<p>© Maron Grouphome since 2021 / AROX JAPAN</p>
</div></footer>
<div class="actbar"><a class="btn brown" href="tel:{TEL_RAW}">電話する</a><a class="btn" href="{p}contact.html">見学・相談を申し込む</a></div>
<script>{{const b=document.querySelector('.menu-btn'),n=document.getElementById('gnav');b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
document.querySelectorAll('[data-rail]').forEach(w=>{{const r=document.getElementById(w.dataset.rail);w.querySelectorAll('button').forEach(x=>x.addEventListener('click',()=>r.scrollBy({{left:(x.dataset.d==='1'?1:-1)*r.clientWidth*0.85,behavior:'smooth'}})))}});}}</script>
</body></html>"""

LOGO = '<svg width="38" height="39" viewBox="18 30 164 168" aria-hidden="true"><defs><pattern id="dots" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.6" fill="#fff" opacity=".85"/><circle cx="8" cy="8" r="1.1" fill="#e46f88" opacity=".6"/></pattern></defs><path d="M54 60 C30 66 20 100 24 128 C20 140 26 150 30 156 C30 168 40 176 48 172 C56 176 64 166 62 156 C68 146 64 138 68 128 C74 108 72 78 66 64 Z" fill="#1f1916"/><path d="M146 60 C170 66 180 100 176 128 C180 140 174 150 170 156 C170 168 160 176 152 172 C144 176 136 166 138 156 C132 146 136 138 132 128 C126 108 128 78 134 64 Z" fill="#1f1916"/><path d="M40 100 C36 120 38 140 44 156" stroke="#3d302a" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M160 100 C164 120 162 140 156 156" stroke="#3d302a" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M100 36 C136 36 152 62 152 92 C152 128 130 156 100 156 C70 156 48 128 48 92 C48 62 64 36 100 36 Z" fill="#231c18"/><path d="M70 118 C70 100 84 96 100 100 C116 96 130 100 130 118 C130 140 116 152 100 152 C84 152 70 140 70 118 Z" fill="#c47a3a"/><ellipse cx="66" cy="112" rx="9" ry="7" fill="#c47a3a"/><ellipse cx="134" cy="112" rx="9" ry="7" fill="#c47a3a"/><ellipse cx="80" cy="68" rx="7.5" ry="5" fill="#c47a3a"/><ellipse cx="120" cy="68" rx="7.5" ry="5" fill="#c47a3a"/><ellipse cx="81" cy="86" rx="13" ry="14" fill="#43342b"/><ellipse cx="119" cy="86" rx="13" ry="14" fill="#43342b"/><ellipse cx="81" cy="86" rx="10" ry="11" fill="#0f0b09"/><ellipse cx="119" cy="86" rx="10" ry="11" fill="#0f0b09"/><circle cx="84.5" cy="82" r="3.6" fill="#fff"/><circle cx="122.5" cy="82" r="3.6" fill="#fff"/><circle cx="78" cy="91" r="1.6" fill="#fff" opacity=".8"/><circle cx="116" cy="91" r="1.6" fill="#fff" opacity=".8"/><path d="M89 108 C89 102 111 102 111 108 C111 115 104 119 100 119 C96 119 89 115 89 108 Z" fill="#120d0b"/><ellipse cx="96" cy="106" rx="4" ry="2" fill="#fff" opacity=".45"/><path d="M100 119 L100 126 M100 126 C96 132 88 132 85 127 M100 126 C104 132 112 132 115 127" stroke="#3a2418" stroke-width="2.4" fill="none" stroke-linecap="round"/><path d="M92 130 C92 146 108 146 108 130 C105 133 95 133 92 130 Z" fill="#f07c8f"/><path d="M100 132 L100 141" stroke="#d8556d" stroke-width="1.6" stroke-linecap="round"/><ellipse cx="77" cy="126" rx="6" ry="3.5" fill="#f08a9b" opacity=".6"/><ellipse cx="123" cy="126" rx="6" ry="3.5" fill="#f08a9b" opacity=".6"/><path d="M62 150 C80 160 120 160 138 150 L132 162 L100 196 L68 162 Z" fill="#f2a2b2"/><path d="M62 150 C80 160 120 160 138 150 L132 162 L100 196 L68 162 Z" fill="url(#dots)"/></svg>'
PAW = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><g fill="#c9813e"><ellipse cx="12" cy="16" rx="5.5" ry="4.5"/><circle cx="5.5" cy="10" r="2.4"/><circle cx="9.5" cy="6" r="2.4"/><circle cx="14.5" cy="6" r="2.4"/><circle cx="18.5" cy="10" r="2.4"/></g></svg>'

def logo(p, h):
    w = round(h*262/321)
    return f'<img class="mlogo" src="{p}img/maron.png" alt="" width="{w}" height="{h}" style="display:inline-block;width:{w}px!important;height:{h}px!important;object-fit:contain!important;opacity:1!important;aspect-ratio:auto!important">'

def home_card(h, p=""):
    st = h["status"]
    img = h["photos"][0][0]
    return f"""<a class="card" href="{p}homes/{h['id']}.html">
<div class="ph"><img src="{p}img/{img}" alt="まろんグループホーム{e(h['name'])}の{e(h['photos'][0][1])}" loading="lazy"><span class="badge {st}">{STATUS[st]}</span></div>
<div class="body"><h3>まろんグループホーム{e(h['name'])}</h3>
<div class="meta"><span>{e(h['target'])}</span><span>定員{h['capacity']}名</span><span>{e(h['station'].split('「')[1].replace('」',' ') if '「' in h['station'] else h['station'])}</span></div>
<p class="note" style="margin:4px 0 0">{e(' ／ '.join(h['features'][:2]))}</p>
<span class="go">写真・間取りを見る →</span></div></a>"""

def planned_card():
    pl = data["planned"]
    return f"""<div class="card"><div class="ph"><div class="planned-ph">NEW<br>{e(pl['when'])}</div><span class="badge planned">開設予定</span></div>
<div class="body"><h3>まろんグループホーム{e(pl['name'])}</h3>
<div class="meta"><span>定員{pl['capacity']}名</span><span>{e(pl['station'].replace('JR成田線',''))}</span></div>
<p class="note" style="margin:4px 0 0">入居のご相談を受け付けています。</p>
<a class="go" href="contact.html">入居の相談をする →</a></div></div>"""

def post_card(po, p=""):
    ph = f'<img src="{p}img/blog/{po["imgs"][0]}" alt="" loading="lazy">' if po["imgs"] else f'<div class="noimg">{logo(p,74)}{e(po["cat"])}<small>{po["date"][:7].replace("-","年")}月</small></div>'
    return f"""<a class="card post" href="{p}blog/{po['slug']}.html"><div class="ph">{ph}</div>
<div class="body"><span class="cat">{e(po['cat'])}{' ・動画あり' if po['vids'] else ''}</span><h3 style="font-size:17px">{e(po['title'])}</h3>
<time datetime="{po['date']}">{po['date'].replace('-','.')}</time></div></a>"""

def rail(id_, items, cls=""):
    return f'<div class="rail {cls}" id="{id_}" tabindex="0">{"".join(items)}</div>'

def railnav(id_):
    return f'<div class="rail-nav" data-rail="{id_}"><button type="button" data-d="0" aria-label="前へ">‹</button><button type="button" data-d="1" aria-label="次へ">›</button></div>'

def build():
    if os.path.exists(OUT):
        for x in os.listdir(OUT):
            if x not in ("img", "video", ".git", "CNAME", "README.md", "src", ".nojekyll", "HOWTO.md"):
                pth = os.path.join(OUT, x); shutil.rmtree(pth) if os.path.isdir(pth) else os.remove(pth)
    os.makedirs(os.path.join(OUT, "homes"), exist_ok=True); os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)
    shutil.copy(os.path.join(SRC, "style.css"), OUT)
    posts = load_posts()
    cap = sum(h["capacity"] for h in HOMES)
    vac = [h for h in HOMES if h["status"] in ("soon", "open")]
    vac_txt = "、".join(f"第{h['name'][1:]}（{STATUS[h['status']]}）" for h in vac) or "現在は満室です"

    # ---------- index ----------
    faq = [("グループホームにお休みはありますか？", "いいえ。365日スタッフがおります。夜間も各ホームにスタッフが入ります。"),
           ("金銭管理はしてもらえますか？", "はい。必要なサポートをさせていただきます。"),
           ("服薬のお手伝いはしてもらえますか？", "はい。服薬管理のお手伝いをします。"),
           ("介助はどの程度してもらえますか？", "個別の支援を大事にしており、必要な場合はトイレ・お風呂を含めて介助させていただきます。ご本人にとってどのようなサポートが必要か、ご相談ください。"),
           ("たばこは吸えますか？", "基本的には屋外になりますが、ホームによってルールが異なりますのでご相談ください。"),
           ("門限はありますか？", "基本は22時ですが、ホームによって若干ルールが異なります。遅くなるときは事前にご連絡ください。"),
           ("見学や体験利用はできますか？", "はい。見学だけ、食事だけ、1泊だけの体験利用など、どんなご要望にも対応します。お気軽にご相談ください。")]
    HERO = [("gh5-living.jpg","明るい光が入る第5グループホームのリビング"),
            ("blog/2026-07-09-birthday-july-04.jpg","お誕生日会でケーキを囲んで"),
            ("blog/2024-06-16-bbq-08.jpg","公園でのバーベキュー大会"),
            ("blog/2025-09-29-bowling-07.jpg","ボウリング大会のあとの食事"),
            ("gh4-living.jpg","広々とした第4グループホームのリビング"),
            ("blog/2024-06-20-birthday-june-01.jpg","みんなでお祝いしたお誕生日会"),
            ("blog/2025-09-29-bowling-08.jpg","ボウリング大会のあとにひと休み"),
            ("gh1-garden.jpg","第1グループホームの家庭菜園")]
    body = f"""
<section class="hero"><div class="wrap"><div class="hero-card">
<div class="hero-slides" id="hslides">{''.join(f'<img src="img/{f}" alt="{e(a)}"{" class=on fetchpriority=high" if i==0 else " loading=lazy"}>' for i,(f,a) in enumerate(HERO))}</div>
<div class="hero-dots" id="hdots" aria-hidden="true"></div>
<div class="hero-dog">{logo('',96)}</div><div class="hero-txt"><h1>ただいま、と言える家。</h1>
<p>千葉県印西市の障がい者グループホーム。一軒家で少人数、365日スタッフがいる、あたたかい暮らしの場です。</p>
<div class="btns"><a class="btn" href="contact.html">見学・体験を申し込む</a><a class="btn ghost" href="#homes" style="background:rgba(255,255,255,.92)">ホームを見る</a><a class="btn brown" href="recruit.html">職員に応募する（未経験OK）</a></div></div>
</div>
<ul class="chips"><li>印西市内に{len(HOMES)}棟・定員{cap + 9}名</li><li>365日スタッフ常駐</li><li>見学・1泊体験OK</li><li>空き：{e(vac_txt)}</li></ul>
</div></section>
<script>{{const w=document.getElementById('hslides'),im=[...w.querySelectorAll('img')],d=document.getElementById('hdots');if(im.length>1){{
const o=im.map((_,i)=>i);for(let i=o.length-1;i>0;i--){{const j=Math.floor(Math.random()*(i+1));[o[i],o[j]]=[o[j],o[i]]}}
let k=0;const show=n=>{{k=(n+o.length)%o.length;const t=im[o[k]];t.loading='eager';im.forEach(x=>x.classList.toggle('on',x===t));[...d.children].forEach((b,i)=>b.classList.toggle('on',i===k))}};
o.forEach((_,i)=>{{const b=document.createElement('span');d.appendChild(b)}});im.forEach(x=>x.style.transition='none');show(0);requestAnimationFrame(()=>requestAnimationFrame(()=>im.forEach(x=>x.style.transition='')));
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)setInterval(()=>{{const nx=im[o[(k+1)%o.length]];nx.loading='eager';if(nx.complete)show(k+1);else nx.addEventListener('load',()=>show(k+1),{{once:true}})}},5000)}}}}</script>

<section class="band" id="blog"><div class="wrap">
<div class="sec-head"><h2>まろんの毎日</h2>{railnav('postRail')}</div>
<p class="eyelead">お誕生日会やイベント、ホームでのできごとを綴っています。</p>
{rail('postRail', [post_card(po) for po in posts[:8]])}
<a class="more" href="blog/index.html">ブログをもっと見る →</a>
</div></section>

<section class="band soft" id="homes"><div class="wrap">
<div class="sec-head"><h2>ホーム一覧</h2>{railnav('homeRail')}</div>
<p class="eyelead">すべて印西市内の一軒家です。横にスワイプして見比べられます。各ホームの写真・間取りは「写真・間取りを見る」から。</p>
{rail('homeRail', [home_card(h) for h in HOMES] + [planned_card()], 'homes')}
<p class="note">このほか、ひとり暮らしに近い形の「サテライト型住居」（印西市内・9室）もあります。空き状況は変わることがありますので、最新の状況はお問い合わせください。</p>
</div></section>

<section class="band" id="about"><div class="wrap">
<h2>私たちについて</h2>
<div class="origin">{logo('',140)}<div><b>「まろん」の名前の由来</b><p>「まろん」は、代表が家族として一緒に暮らしていた愛犬、ミニチュアダックスフンド（ブラック＆タン）の名前です。いつもそばにいて家族を笑顔にしてくれたまろんのように、ここで暮らす皆さんにとって、ほっとできる「おうち」でありたい。そんな思いを込めて名づけました。</p></div></div>
<div class="two" style="margin-top:14px"><div>
<p>グループホームは、一軒家などで数名が一緒に暮らす「生活の場」です。常駐するスタッフが、食事・お風呂・睡眠など、毎日の暮らしを支援します。</p>
<p>まろんグループホームでは、管理的ではなく、アットホームで楽しく過ごせる雰囲気づくりを大切にしています。</p>
<p style="font-family:'Zen Maru Gothic';font-weight:700;font-size:19px;color:var(--kuri)">できないことは支援して「できるように」。<br>できることは、どんどん「伸ばして」いく。</p>
</div>
<img src="img/blog/2024-06-20-birthday-june-01.jpg" alt="ホームでの誕生日会の様子" style="border-radius:var(--r);width:100%;aspect-ratio:4/3;object-fit:cover" loading="lazy"></div>
<div class="feat">
<div><b>365日スタッフ常駐</b><p>平日・休日・夜間も、各ホームにスタッフがいます。</p></div>
<div><b>鍵付きの個室</b><p>プライベートな時間も大切に。エアコン・インターネット完備です。</p></div>
<div><b>暮らしのサポート</b><p>食事（朝・夕）、金銭管理、服薬管理、必要に応じた介助を行います。</p></div>
<div><b>季節のイベント</b><p>誕生日会、BBQ、ボーリング、クリスマス会など。</p></div>
</div></div></section>

<section class="band soft" id="day"><div class="wrap two">
<div><h2>グループホームの一日</h2>
<p class="eyelead">平日はお仕事や日中活動へ。土日はご実家に帰る方も、ホームで過ごす方もいて、過ごし方はさまざまです。</p>
<img src="img/gh3-dining.jpg" alt="みんなで食卓を囲むダイニング" style="border-radius:var(--r);width:100%;aspect-ratio:3/2;object-fit:cover" loading="lazy"></div>
<ol class="day">
<li><time>7:00</time><span>起床・朝食</span></li>
<li><time>9:00</time><span>お仕事・日中活動へ（昼食は仕事先で）</span></li>
<li><time>16:30</time><span>ホームに帰宅</span></li>
<li><time>夕方</time><span>入浴、夕食、みんなで団らん</span></li>
<li><time>21:00</time><span>21時〜22時ごろ就寝</span></li>
</ol></div></section>

<section class="band" id="cost"><div class="wrap two">
<div><h2>費用のめやす（月額）</h2>
<p class="eyelead">家賃はホーム・お部屋によって異なります。各ホームのページもご覧ください。</p>
<div class="costbox"><b>家賃</b>　22,000円〜37,000円（お部屋による）
<ul>{''.join(f'<li>{e(a)}：{e(b)}</li>' for a,b in data['common_costs'])}</ul></div>
<p class="note" style="margin-top:10px">{e(data['cost_note'])}</p>
<div class="pension"><b>障害年金の範囲で暮らせる料金です</b>
<p>家賃補助を差し引いた毎月のお支払いは、<strong>月約5万4千円〜</strong>。ほとんどのお部屋で、障害基礎年金2級（月額約7万円）の範囲に収まります。お仕事の給料は、おこづかいや貯金にまわせます。グループホームの福祉サービス利用料は、住民税非課税の方は0円です。</p>
<p class="note" style="margin:0">例）家賃30,000円のお部屋：30,000円 −国の補助10,000円 −市の補助6,000円 ＋食費29,000円 ＋水道光熱費15,000円 ＋日用品費6,000円 ＝ 月64,000円<br>※市の補助額はお住まいの市町村、家賃はお部屋によって異なります。携帯電話代やおこづかいなどは別になります。障害年金2級は令和8年度の金額です。</p></div></div>
<div><h2>入居までの流れ</h2><ol class="steps">
<li><b>お問い合わせ・ご相談</b><br>お電話・フォームからご連絡ください。空き状況やサービス内容をご説明します。</li>
<li><b>見学・体験</b><br>実際のホームをご覧いただけます。食事体験・1泊の体験利用もできます。</li>
<li><b>お申し込み・ご契約</b><br>必要な書類をご準備いただき、契約手続きを行います。</li>
<li><b>ご入居</b><br>スタッフ一同、心を込めてお迎えします。</li></ol></div>
</div></section>

<section class="band soft faq" id="faq"><div class="wrap"><h2 style="margin-bottom:16px">よくある質問</h2>
{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in faq)}
</div></section>
<section class="band soft"><div class="wrap two" style="align-items:center">
<div><h2>世話人さん（職員）募集中</h2><p>利用者さんの毎日の暮らしを、一緒に支えてくれる仲間を募集しています。勤務日数・時間帯はご相談に応じます。<b>未経験でも応募できます。</b></p>
<a class="btn" href="recruit.html">募集内容・応募フォーム</a></div>
{contact_band()}
"""
    w("index.html", page("まろんグループホーム｜千葉県印西市の障がい者グループホーム",
        "千葉県印西市（小林駅・木下駅）の障がい者グループホーム「まろんグループホーム」。一軒家で少人数、365日スタッフ常駐。ホームの写真・間取り・空き状況、日々の暮らしのブログを掲載しています。見学・体験利用のご相談はお気軽に。", body, 0, ""))

    # ---------- homes ----------
    for h in HOMES:
        st = h["status"]
        gal = "".join(f'<figure><img src="../img/{f}" alt="{e(c)}" loading="lazy"><figcaption>{e(c)}</figcaption></figure>' for f, c in h["photos"])
        th = "".join(f'<button type="button" data-i="{i}" aria-label="{e(c)}"><img src="../img/{f}" alt=""></button>' for i, (f, c) in enumerate(h["photos"])) if len(h["photos"]) > 1 else ""
        plans = "".join(f'<figure><a href="../img/{f}"><img src="../img/{f}" alt="{e(h["name"])} {e(c)}" loading="lazy"></a><figcaption>{e(c)}（タップで拡大）</figcaption></figure>' for f, c in h["plans"])
        maps = "https://www.google.com/maps/search/?api=1&query=" + re.sub(r"〒\S+\s", "", h["address"])
        others = "".join(home_card(o, "../") for o in HOMES if o["id"] != h["id"])
        body = f"""<div class="wrap"><p class="crumb"><a href="../index.html">トップ</a> ＞ <a href="../index.html#homes">ホーム一覧</a> ＞ 第{h['name'][1:]}</p></div>
<section class="band" style="padding-top:12px"><div class="wrap two">
<div><div class="gallery" id="gal">{gal}</div><div class="thumbs" id="thumbs">{th}</div></div>
<div><span class="status-line {st}">{STATUS[st]}</span>
<h1 style="font-size:clamp(26px,6vw,36px);color:var(--kuri-d);margin:10px 0 6px">まろんグループホーム{e(h['name'])}</h1>
<p>{e('。'.join(h['features']))}。</p>
<table class="info"><tbody>
<tr><th>空き状況</th><td>{STATUS[st]}</td></tr>
<tr><th>対象</th><td>{e(h['target'])}</td></tr>
<tr><th>定員</th><td>{h['capacity']}名</td></tr>
<tr><th>お部屋</th><td>{e(h['rooms'])}</td></tr>
<tr><th>最寄り駅</th><td>{e(h['station'])}</td></tr>
<tr><th>所在地</th><td>{e(h['address'])}<br><a href="{e(maps)}">Googleマップで見る</a></td></tr>
<tr><th>家賃</th><td>{e(h['rent'])}（お部屋による）</td></tr>
<tr><th>その他費用</th><td>{'<br>'.join(f'{e(a)} {e(b)}' for a,b in data['common_costs'])}</td></tr>
</tbody></table>
<p class="note" style="margin-top:8px">{e(data['cost_note'])}</p>
<div class="btns" style="margin-top:14px"><a class="btn" href="../contact.html?home={h['id']}">このホームの見学を申し込む</a><a class="btn ghost" href="tel:{TEL_RAW}">電話 {TEL}</a></div>
</div></div></section>
<section class="band soft"><div class="wrap"><h2 style="margin-bottom:14px">間取り</h2><div class="plans">{plans}</div></div></section>
<section class="band"><div class="wrap"><div class="sec-head"><h2>ほかのホーム</h2>{railnav('otherRail')}</div>{rail('otherRail',[others],'homes')}</div></section>
<script>{{const g=document.getElementById('gal'),t=[...document.querySelectorAll('#thumbs button')];const on=()=>{{const i=Math.round(g.scrollLeft/g.clientWidth);t.forEach((b,j)=>b.classList.toggle('on',i===j))}};
t.forEach(b=>b.addEventListener('click',()=>g.scrollTo({{left:g.clientWidth*b.dataset.i,behavior:'smooth'}})));g.addEventListener('scroll',on,{{passive:true}});on();}}</script>"""
        w(f"homes/{h['id']}.html", page(f"まろんグループホーム{h['name']}（{h['station'].split('「')[1].split('」')[0] if '「' in h['station'] else ''}）",
            f"まろんグループホーム{h['name']}：{h['address']}。{h['station']}。{h['target']}・定員{h['capacity']}名。写真・間取り・空き状況・費用のご案内。", body, 1, f"homes/{h['id']}.html"))

    # ---------- blog ----------
    body = f"""<section class="band"><div class="wrap"><h1 style="font-size:clamp(26px,6vw,36px);color:var(--kuri-d)">まろんの毎日（ブログ）</h1>
<p class="eyelead">利用者さんの生活や、日々の活動を掲載しています。</p><div class="grid-posts">{''.join(post_card(po,'../') for po in posts)}</div></div></section>"""
    w("blog/index.html", page("ブログ「まろんの毎日」", "まろんグループホームの日々の暮らし、お誕生日会やイベントの様子をお届けします。", body, 1, "blog/index.html"))
    for i, po in enumerate(posts):
        pics = f'<img src="../img/blog/{po["imgs"][0]}" alt="" loading="lazy">' if po["imgs"] else ""
        more = "".join(f'<a href="../img/blog/{x}"><img src="../img/blog/{x}" alt="" loading="lazy"></a>' for x in po["imgs"][1:])
        newer = posts[i-1] if i > 0 else None; older = posts[i+1] if i + 1 < len(posts) else None
        pager = (f'<a href="{older["slug"]}.html">← {e(older["title"])}</a>' if older else "<span></span>") + (f'<a href="{newer["slug"]}.html">{e(newer["title"])} →</a>' if newer else "")
        body = f"""<div class="wrap"><p class="crumb"><a href="../index.html">トップ</a> ＞ <a href="index.html">ブログ</a></p></div>
<article class="band" style="padding-top:8px"><div class="wrap"><div class="article">
<span class="cat">{e(po['cat'])}</span><h1>{e(po['title'])}</h1><time class="note" datetime="{po['date']}">{po['date'].replace('-','.')}</time>
{f'<div class="pics">{pics}</div>' if pics else ''}
{md(po['body'])}
{''.join(f'<video class="pvideo" controls playsinline preload="none" poster="../video/{v[:-4]}.jpg" src="../video/{v}"></video>' for v in po['vids'])}
{f'<div class="morepics">{more}</div>' if more else ''}
<div class="pager">{pager}</div>
<div class="costbox" style="margin-top:28px">まろんグループホームでは、見学・1泊の体験利用を受け付けています。<div class="btns" style="margin-top:10px"><a class="btn" href="../contact.html">見学・相談を申し込む</a><a class="btn ghost" href="../index.html#homes">ホーム一覧</a></div></div>
</div></div></article>"""
        w(f"blog/{po['slug']}.html", page(po["title"], po["excerpt"], body, 1, f"blog/{po['slug']}.html"))

    # ---------- contact ----------
    opts = "".join(f'<option value="第{h["name"][1:]}">まろんグループホーム{e(h["name"])}</option>' for h in HOMES)
    body = f"""<section class="band"><div class="wrap two">
<div><h1 style="font-size:clamp(26px,6vw,36px);color:var(--kuri-d)">見学・お問い合わせ</h1>
<p class="eyelead">1分ほどで送れます。内容を確認して、担当者から2営業日以内にご連絡します。</p>
<form class="form" id="cform" novalidate>
<fieldset class="field"><legend>ご用件<span class="req">必須</span></legend><div class="pick">
{''.join(f'<label><input type="radio" name="kind" value="{k}" {"checked" if i==0 else ""}><span>{k}</span></label>' for i,k in enumerate(["見学したい","体験利用したい","入居の相談","空き状況を知りたい","その他"]))}
</div></fieldset>
<div class="field"><label for="f-name">お名前<span class="req">必須</span></label><input id="f-name" name="name" autocomplete="name" required></div>
<fieldset class="field"><legend>ご関係</legend><div class="pick">
{''.join(f'<label><input type="radio" name="rel" value="{k}" {"checked" if i==0 else ""}><span>{k}</span></label>' for i,k in enumerate(["ご本人","ご家族","相談支援専門員","その他"]))}
</div></fieldset>
<div class="field"><label for="f-tel">電話番号<span class="req">どちらか必須</span></label><input id="f-tel" name="tel" type="tel" autocomplete="tel" inputmode="tel"></div>
<div class="field"><label for="f-mail">メールアドレス</label><input id="f-mail" name="mail" type="email" autocomplete="email"></div>
<div class="field"><label for="f-home">気になるホーム</label><select id="f-home" name="home"><option value="">特になし・おまかせ</option>{opts}<option value="第6（新設）">第6（2027年4月開設予定）</option><option value="サテライト型住居">サテライト型住居</option></select></div>
<div class="field"><label for="f-date">見学・体験のご希望日時</label><input id="f-date" name="date" placeholder="例：12月の平日午後"></div>
<div class="field"><label for="f-msg">ご質問・ご要望</label><textarea id="f-msg" name="msg" placeholder="障がいの状況、ご希望の入居時期など、わかる範囲でどうぞ"></textarea></div>
<div class="hpot" aria-hidden="true"><label>ご記入不要<input name="website" tabindex="-1" autocomplete="off"></label></div>
<p class="note">※営業・勧誘・広告のご案内はお断りしています。</p>
<p class="note" id="f-err" role="alert" style="color:#b3261e"></p>
<button class="btn" type="submit" style="width:100%">この内容で送信する</button>
</form>
<div class="done" id="done" role="status"><b>送信しました。</b><br>お問い合わせありがとうございます。担当者よりご連絡いたします。お急ぎの場合はお電話（{TEL}）でもどうぞ。</div>
</div>
<div class="costbox"><h2 style="font-size:22px">お電話でも受け付けています</h2>
<a class="tel" href="tel:{TEL_RAW}" style="color:var(--kuri)">{TEL}</a><p class="note">受付 9:00〜18:00</p>
<dl class="co" style="color:var(--ink)"><dt>メール</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd><dt>FAX</dt><dd>050-3457-9531</dd><dt>所在地</dt><dd>〒270-1318 千葉県印西市小林3357-11</dd><dt>運営</dt><dd>AROXジャパン合同会社</dd></dl></div>
</div></section>
<script>{{const F={json.dumps(FORM)};const f=document.getElementById('cform');const T0=Date.now(),SP=d=>{{const t=[d.get('name'),d.get('msg'),d.get('org')].join(' ');return !!(d.get('website')||Date.now()-T0<4000||(!/[\u3040-\u30ff\u3400-\u9fff]/.test(t)&&/[A-Za-z]{{12,}}/.test(t)))}};
try{{const h=new URLSearchParams(location.search).get('home');if(h){{const m={{gh1:'第1',gh2:'第2',gh3:'第3',gh4:'第4',gh5:'第5'}}[h];if(m)document.getElementById('f-home').value=m}}}}catch(_){{}}
f.addEventListener('submit',async ev=>{{ev.preventDefault();const d=new FormData(f),err=document.getElementById('f-err');if(SP(d)){{f.style.display='none';document.getElementById('done').style.display='block';return}}
if(!d.get('name').trim()){{err.textContent='お名前を入力してください。';return}}
if(!d.get('tel').trim()&&!d.get('mail').trim()){{err.textContent='電話番号かメールアドレスのどちらかを入力してください。';return}}
err.textContent='';
if(F.action){{const L={{kind:'ご用件',name:'お名前',rel:'ご関係',tel:'電話番号',mail:'メール',home:'気になるホーム',date:'希望日時',msg:'ご質問・ご要望'}};const lines=[];for(const k in L){{const v=d.getAll(k).join('、');if(v)lines.push(L[k]+'：'+v)}}
const b=new URLSearchParams();b.append(F.kind,'【お問い合わせ】'+(d.get('kind')||''));b.append(F.name,d.get('name'));b.append(F.tel,d.get('tel')||'');b.append(F.body,lines.join('\\n'));if(F.code)b.append(F.code,F.codeval);
try{{await fetch(F.action,{{method:'POST',mode:'no-cors',body:b}})}}catch(_){{err.textContent='送信できませんでした。お手数ですがお電話でご連絡ください。';return}}}}
f.style.display='none';const dn=document.getElementById('done');dn.style.display='block';if(!F.action)dn.insertAdjacentHTML('beforeend','<p class="note">（プレビューのため、実際には送信されていません）</p>');dn.scrollIntoView({{block:'center'}})}});}}</script>"""
    w("contact.html", page("見学・お問い合わせ", "まろんグループホームへの見学・体験利用・入居のご相談はこちらから。お電話（0476-50-2642）でも受け付けています。", body, 0, "contact.html"))

    # ---------- recruit ----------
    RF = FORM
    def picks(name, items, kind="radio", first=True):
        return "".join(f'<label><input type="{kind}" name="{name}" value="{k}" {"checked" if (first and i==0 and kind=="radio") else ""}><span>{k}</span></label>' for i,k in enumerate(items))
    body = f"""<section class="band"><div class="wrap">
<h1 style="font-size:clamp(26px,6vw,36px);color:var(--kuri-d)">世話人さん（職員）募集</h1>
<p class="eyelead">まろんグループホームでは、利用者さんの毎日の暮らしを一緒に支えてくれる世話人さんを随時募集しています。</p>
<p style="display:inline-block;background:var(--kuri);color:#fff;font-weight:700;border-radius:999px;padding:8px 18px;margin:0 0 8px">未経験でも応募できます</p>
<div class="two" style="align-items:start">
<div>
<h2 style="font-size:22px">どんなお仕事？</h2>
<p>グループホームで暮らす利用者さんの「おうちの暮らし」を支えるお仕事です。</p>
<ul class="chips"><li>夕食・朝食づくり</li><li>お掃除・洗濯の声かけ</li><li>服薬や体調の見守り</li><li>お話し相手・相談</li><li>夜間の見守り（夜勤）</li><li>誕生日会やBBQなどのイベント</li></ul>
<p style="margin-top:16px">勤務するホームは、印西市小林エリアの第1〜第5グループホームです。勤務日数・時間帯はご相談に応じます。給与・勤務条件は面接でくわしくご説明します。</p>
</div>
<img src="img/gh1-dining.jpg" alt="ホームのダイニング" style="border-radius:var(--r);width:100%;aspect-ratio:4/3;object-fit:cover" loading="lazy">
</div></div></section>
<section class="band soft"><div class="wrap two">
<div><h2 style="font-size:24px">応募フォーム</h2>
<p class="eyelead">3分ほどで送れます。内容を確認して、担当者からご連絡します。福祉の仕事が初めての方も歓迎です。「まずは話を聞いてみたい」でも大丈夫です。</p>
<form class="form" id="rform" novalidate>
<fieldset class="field"><legend>ご用件<span class="req">必須</span></legend><div class="pick">{picks("kind",["応募したい","まずは話を聞きたい・見学したい"])}</div></fieldset>
<div class="field"><label for="r-name">お名前<span class="req">必須</span></label><input id="r-name" name="name" autocomplete="name" required></div>
<div class="field"><label for="r-kana">ふりがな</label><input id="r-kana" name="kana"></div>
<div class="field"><label for="r-age">年齢</label><input id="r-age" name="age" inputmode="numeric" placeholder="例：45"></div>
<div class="field"><label for="r-tel">電話番号<span class="req">必須</span></label><input id="r-tel" name="tel" type="tel" autocomplete="tel" inputmode="tel"></div>
<div class="field"><label for="r-mail">メールアドレス</label><input id="r-mail" name="mail" type="email" autocomplete="email"></div>
<div class="field"><label for="r-addr">お住まい（市区町村まで）</label><input id="r-addr" name="addr" placeholder="例：印西市"></div>
<fieldset class="field"><legend>希望する勤務帯（いくつでも）</legend><div class="pick">{picks("shift",["朝","日中","夕方〜夜","夜勤","土日祝"],"checkbox")}</div></fieldset>
<div class="field"><label for="r-days">希望の勤務日数</label><select id="r-days" name="days"><option value="">相談したい</option><option>週1〜2日</option><option>週3〜4日</option><option>週5日以上</option><option>月数回</option></select></div>
<fieldset class="field"><legend>お持ちの資格（いくつでも）</legend><div class="pick">{picks("qual",["介護福祉士","実務者研修","初任者研修","社会福祉士","精神保健福祉士","看護師","普通自動車免許","特になし"],"checkbox")}</div></fieldset>
<div class="field"><label for="r-exp">福祉・介護の経験</label><select id="r-exp" name="exp"><option value="">選択してください</option><option>未経験</option><option>1年未満</option><option>1〜3年</option><option>3年以上</option></select></div>
<div class="field"><label for="r-start">働き始められる時期</label><input id="r-start" name="start" placeholder="例：すぐ／来年1月から"></div>
<div class="field"><label for="r-msg">志望動機・ご質問など</label><textarea id="r-msg" name="msg" placeholder="面接の希望日時や、気になることがあればどうぞ"></textarea></div>
<div class="hpot" aria-hidden="true"><label>ご記入不要<input name="website" tabindex="-1" autocomplete="off"></label></div>
<p class="note">※営業・勧誘・広告のご案内はお断りしています。</p>
<p class="note" id="r-err" role="alert" style="color:#b3261e"></p>
<button class="btn" type="submit" style="width:100%">この内容で応募する</button>
</form>
<div class="done" id="rdone" role="status"><b>送信しました。</b><br>ご応募ありがとうございます。担当者よりお電話またはメールでご連絡いたします。</div>
</div>
<div class="costbox"><h2 style="font-size:22px">お電話での応募もどうぞ</h2>
<p>「求人を見た」とお伝えください。</p>
<a class="tel" href="tel:{TEL_RAW}" style="color:var(--kuri)">{TEL}</a><p class="note">受付 9:00〜18:00</p>
<dl class="co" style="color:var(--ink)"><dt>メール</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd><dt>運営</dt><dd>AROXジャパン合同会社</dd></dl></div>
</div></section>
<script>{{const F={json.dumps(RF)};const f=document.getElementById('rform');const T0=Date.now(),SP=d=>{{const t=[d.get('name'),d.get('msg'),d.get('org')].join(' ');return !!(d.get('website')||Date.now()-T0<4000||(!/[\u3040-\u30ff\u3400-\u9fff]/.test(t)&&/[A-Za-z]{{12,}}/.test(t)))}};
f.addEventListener('submit',async ev=>{{ev.preventDefault();const d=new FormData(f),err=document.getElementById('r-err');if(SP(d)){{f.style.display='none';document.getElementById('rdone').style.display='block';return}}
if(!d.get('name').trim()){{err.textContent='お名前を入力してください。';return}}
if(!d.get('tel').trim()){{err.textContent='電話番号を入力してください。';return}}
err.textContent='';
if(F.action){{const L={{kind:'ご用件',name:'お名前',kana:'ふりがな',age:'年齢',tel:'電話番号',mail:'メール',addr:'お住まい',shift:'希望勤務帯',days:'勤務日数',qual:'資格',exp:'経験',start:'開始時期',msg:'志望動機・質問'}};const lines=[];for(const k in L){{const v=d.getAll(k).join('、');if(v)lines.push(L[k]+'：'+v)}}
const b=new URLSearchParams();b.append(F.kind,'【職員応募】'+(d.get('kind')||''));b.append(F.name,d.get('name'));b.append(F.tel,d.get('tel')||'');b.append(F.body,lines.join('\\n'));if(F.code)b.append(F.code,F.codeval);
try{{await fetch(F.action,{{method:'POST',mode:'no-cors',body:b}})}}catch(_){{err.textContent='送信できませんでした。お手数ですがお電話でご連絡ください。';return}}}}
f.style.display='none';const dn=document.getElementById('rdone');dn.style.display='block';if(!F.action)dn.insertAdjacentHTML('beforeend','<p class="note">（プレビューのため、実際には送信されていません）</p>');dn.scrollIntoView({{block:'center'}})}});}}</script>"""
    w("recruit.html", page("世話人さん（職員）募集", "まろんグループホーム（千葉県印西市）では世話人さん（職員）を随時募集しています。応募フォームまたはお電話でどうぞ。", body, 0, "recruit.html"))

    # sitemap / robots / 404
    urls = ["", "contact.html", "recruit.html", "blog/index.html"] + [f"homes/{h['id']}.html" for h in HOMES] + [f"blog/{p['slug']}.html" for p in posts]
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls) + "</urlset>")
    w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    w("404.html", page("ページが見つかりません", "", '<section class="band"><div class="wrap"><h1>ページが見つかりません</h1><p>お探しのページは移動した可能性があります。</p><a class="btn" href="/index.html">トップへ</a></div></section>', 0, None))
    print(f"built {len(posts)} posts, {len(HOMES)} homes -> {OUT}")

def contact_band():
    return f"""<section class="band contact-band"><div class="wrap two">
<div><h2>まずは、見学してみませんか</h2>
<p>「とりあえず見学だけ」「食事だけ食べてみたい」「1泊だけ泊まってみたい」——どんなご要望でも大丈夫です。</p>
<a class="btn" href="contact.html">見学・相談を申し込む</a></div>
<div><p style="margin:0;opacity:.8">お電話（9:00〜18:00）</p><a class="tel" href="tel:{TEL_RAW}">{TEL}</a>
<dl class="co"><dt>メール</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd><dt>FAX</dt><dd>050-3457-9531</dd><dt>所在地</dt><dd>〒270-1318 千葉県印西市小林3357-11</dd><dt>運営</dt><dd><a href="https://www.aroxjapan.com/">AROXジャパン合同会社</a></dd></dl></div>
</div></section>"""

def w(rel, s):
    with open(os.path.join(OUT, rel), "w", encoding="utf-8") as f: f.write(s)

if __name__ == "__main__":
    build()
