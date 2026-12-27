"""配布ページ（index.html）と操作マニュアル（manual/index.html）を作る。
画面写真は中に埋め込み、1枚のHTMLで読めるようにする。
使い方：pip install qrcode pillow && python3 build/build.py
"""
import base64
import io
import re
from pathlib import Path

import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'img'
VERSION = '第1版（2026-12-24）'
SITE = 'https://chro05.github.io/kakomon-enshu-kit/'
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLScc8aeD2O2WllbiL-9x0CGONno0zWmZpktqu58d9pOdCABObQ/viewform'
YOUTUBE = 'Mq6Xfc0Y2s8'  # 紹介動画のID。YouTubeに上げたら入れて、作り直す
NEWS = 'https://www.ipa.go.jp/shiken/syllabus/henkou/2026/20261222.html'
IPNEWS = 'https://www.ipa.go.jp/news/2026/shiken_20261224.html'
# ITパスポートの新しい申込サイト（2027-01-07に開く予定）。開いたら「問題PDFの場所」の文字をリンクに戻す
# https://itee.ipa.go.jp/exam/user/public/
SHEET = 'https://docs.google.com/spreadsheets/d/'
EXAMS = [
    dict(k='IP', name='ITパスポート', id='1dPPGGHTCJyFriaewMqnN9QljSjWGY9RSU8vhs0w-tkg', kai='令和3〜8年度の6回', n=600, extra=''),
    dict(k='FE', name='基本情報', id='1T8uoUgV5Bbz5cKyV9rx8LSdQgHQ_ti5K2FawxhKnXpU', kai='令和5〜8年度の4回', n=104, extra='科目A・科目Bの公開問題'),
    dict(k='AP', name='応用情報', id='16rJdhD7HhogH9qRrYaYA7j7zrWQz-uN7xocRprAO0oI', kai='令和3年春〜令和7年秋の10回', n=800, extra='科目B（午後）は自己採点で記録'),
]
TOTAL = sum(e['n'] for e in EXAMS)
assert TOTAL == 1504

BADGE = ('<div class="jbadge" role="img" aria-label="学習教材コンテンツ事務局"><svg class="jbadge-ic" viewBox="0 0 24 20" aria-hidden="true">'
         '<path d="M1 3c3-1.6 6.5-1.6 10 .6V19c-3.5-2.2-7-2.2-10-.6z M13 3.6c3.5-2.2 7-2.2 10-.6v15.4c-3-1.6-6.5-1.6-10 .6z" fill="currentColor"/></svg>'
         '<span class="jbadge-bar" aria-hidden="true"></span><span class="jbadge-text" aria-hidden="true">学習教材コンテンツ事務局</span></div>')

CSS = """
:root{--bg:#E9EFF2;--paper:#fff;--ink:#14283A;--sub:#4A5D6C;--line:#C3D0D8;--accent:#0B5CAD;--on:#fff;--soft:#DCE7EE;--ng:#C62828;
--font:"BIZ UDPGothic","UD デジタル 教科書体 NK-R","Hiragino Sans","Meiryo",sans-serif}
@media (prefers-color-scheme:dark){:root{--bg:#0F1A23;--paper:#1A2935;--ink:#EAF1F5;--sub:#A9BBC8;--line:#35495A;--accent:#7DB9F5;--on:#0F1A23;--soft:#24384A;--ng:#FF9A90}}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);font-size:17px;line-height:1.7;letter-spacing:.03em}
main{max-width:860px;margin:0 auto;padding:16px}
h1{font-size:28px;line-height:1.35;margin:16px 0 6px}
h2{font-size:21px;margin:38px 0 10px;padding-top:12px;border-top:2px solid var(--line)}
h3{font-size:18px;margin:0 0 6px}
p{margin:0 0 10px}a{color:var(--accent)}
a:focus-visible,.btn:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:3px;border-radius:6px}
.lead{font-size:19px;margin-bottom:14px}
.muted{color:var(--sub);font-size:15px}
.url{overflow-wrap:anywhere}
.card{background:var(--paper);border:1.5px solid var(--line);border-radius:12px;padding:16px;margin:12px 0}
.exams{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0}
.exam{background:var(--paper);border:1.5px solid var(--line);border-radius:12px;padding:16px;display:flex;flex-direction:column}
.exam .k{font-weight:bold;color:var(--accent);font-size:15px}
.exam h3{font-size:20px;margin:0 0 4px}
.exam .n{font-size:15px;margin:0}
.exam .sp{flex:1;min-height:12px}
.btn{display:block;text-align:center;background:var(--accent);color:var(--on);font-weight:bold;text-decoration:none;border-radius:10px;padding:12px 10px;min-height:48px;line-height:1.4}
.sub-a{display:block;text-align:center;font-size:15px;margin-top:8px;padding:6px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0;padding:0;list-style:none}
.steps li{background:var(--paper);border:1.5px solid var(--line);border-radius:12px;padding:14px}
.steps b{display:block;color:var(--accent)}
.shot{margin:12px 0;border:1.5px solid var(--line);border-radius:12px;overflow-x:auto;background:#fff}
.shot img{display:block;width:100%;height:auto}
.shot.fit{width:fit-content;max-width:100%}.shot.fit img{width:auto;max-width:100%}
.cap{font-size:15px;color:var(--sub);margin:0 0 12px}
.nums{list-style:none;margin:0 0 14px;padding:0;display:flex;flex-direction:column;gap:8px}
.nums li{display:flex;gap:10px;align-items:flex-start}
.n1{flex:none;width:26px;height:26px;border-radius:50%;background:#C62828;color:#fff;font-weight:bold;font-size:15px;line-height:26px;text-align:center;letter-spacing:0;margin-top:2px}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--paper);font-size:15px}
th,td{border:1.5px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
thead th{background:var(--soft)}
.toc{columns:2;font-size:15px;margin:0;padding-left:1.6em}
.note{background:var(--soft);border-radius:10px;padding:12px 14px;font-size:15px}
.hero{display:grid;grid-template-columns:150px 1fr;gap:16px;align-items:center}
.hero svg{width:150px;height:150px;background:#fff;border-radius:8px}
.yt{position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;background:#000}
.yt iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.jbadge{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--ink);background:var(--paper);color:var(--ink);border-radius:12px;padding:6px 10px}
.jbadge-ic{width:22px;height:18px}.jbadge-bar{width:1.5px;height:18px;background:var(--ink)}.jbadge-text{font-weight:bold;font-size:13px;white-space:nowrap}
footer{margin:40px 0 20px;padding-top:12px;border-top:2px solid var(--line)}
@media (max-width:680px){.exams,.steps{grid-template-columns:1fr}.toc{columns:1}.hero{grid-template-columns:1fr}.hero svg{margin:0 auto}.shot.wide img{min-width:620px}h1{font-size:25px}}
.move{position:fixed;right:calc(12px + env(safe-area-inset-right));bottom:calc(12px + env(safe-area-inset-bottom));display:flex;gap:6px;padding:6px;background:var(--paper);border:1.5px solid var(--line);border-radius:14px;box-shadow:0 2px 10px rgba(0,0,0,.25);z-index:10}
.move[hidden]{display:none}
.move button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;width:56px;height:52px;padding:0;border:0;border-radius:10px;background:var(--soft);color:var(--ink);font:bold 15px/1.2 var(--font);cursor:pointer;touch-action:manipulation}
.move svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.move .up{background:var(--accent);color:var(--on)}
.move [aria-disabled=true]{opacity:.4;cursor:default}
.move button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.has-move{padding-bottom:92px}
@media print{body{background:#fff}.shot,.nums,.exam{break-inside:avoid}.move{display:none}}
"""

# 画面の右下に出す「戻る・進む・上へ」のボタン。下へ動かすと出る。
# 戻る・進むは、ブラウザの戻る・進むと同じ動き。行き先がないときは薄くして押せなくする
MOVE = """<nav class="move" id="move" aria-label="画面の移動" hidden>
<button type="button" id="mv-back"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>戻る</button>
<button type="button" id="mv-fwd"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>進む</button>
<button type="button" id="mv-up" class="up" aria-label="上へ（ページの一番上に戻る）"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg>上へ</button></nav>
<script>
(function(){
  var $=function(i){return document.getElementById(i)},bar=$('move'),back=$('mv-back'),fwd=$('mv-fwd'),nav=window.navigation;
  function can(b){return nav?(b===back?nav.canGoBack:nav.canGoForward):(b===fwd||history.length>1)}
  function draw(){
    back.setAttribute('aria-disabled',!can(back));fwd.setAttribute('aria-disabled',!can(fwd));
    bar.hidden=!(window.scrollY>200||(nav&&nav.canGoForward));
  }
  back.onclick=function(){if(can(back))history.back()};
  fwd.onclick=function(){if(can(fwd))history.forward()};
  $('mv-up').onclick=function(){
    window.scrollTo(0,0);
    var h=document.querySelector('h1');h.tabIndex=-1;h.style.outline='none';h.focus({preventScroll:true});
  };
  window.addEventListener('scroll',draw,{passive:true});
  ['pageshow','popstate','hashchange'].forEach(function(e){window.addEventListener(e,draw)});
  if(nav)nav.addEventListener('currententrychange',draw);
  draw();
})();
</script>"""


def font(size):
    for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 'C:/Windows/Fonts/BIZ-UDGothicB.ttc'):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def shot(name, alt, box=None, marks=()):
    """画面写真を切り取り、赤い番号を付けて埋め込む。marks＝[(番号, x, y)]（切り取った後の位置）"""
    assert len(alt) <= 80, (name, len(alt))
    im = Image.open(IMG / name).convert('RGB')
    if box:
        im = im.crop(box)
    d = ImageDraw.Draw(im)
    for n, x, y in marks:
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill='#C62828', outline='white', width=2)
        d.text((x, y), str(n), font=font(17), fill='white', anchor='mm')
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=88, method=6)
    src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    cls = 'wide' if im.width > 650 else 'fit'
    return f'<figure class="shot {cls}"><img src="{src}" width="{im.width}" height="{im.height}" alt="{alt}" loading="lazy"></figure>'


def nums(items):
    return '<ol class="nums">' + ''.join(f'<li><span class="n1">{i}</span><span>{t}</span></li>' for i, t in enumerate(items, 1)) + '</ol>'


def qr_svg(url, label):
    svg = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2).to_string(encoding='unicode')
    return svg.replace('<svg ', f'<svg role="img" aria-label="{label}" ', 1)


def a(url, text=None):
    return f'<a class="url" href="{url}">{text or url}</a>'


def page(title, desc, body):
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><style>{CSS}</style></head><body><main class="has-move">{body}</main>{MOVE}</body></html>'''


DASH = shot('dash_left.png', 'ダッシュボードの左側。総解答数1,200、正答率57.8％、強みTOP3と弱みTOP3の表。', (0, 0, 739, 530),
            [(1, 27, 105), (2, 262, 159), (3, 262, 255), (4, 262, 351), (5, 262, 453)])
CHARTS = shot('dash_charts.png', '分野別の正答率の棒グラフ。23の分野が並び、低い分野がひと目で分かる。', (36, 6, 556, 404))
FOOT = f'''<footer><p class="muted">配布元：学習教材コンテンツ事務局　制作：個人開発　無料　{VERSION}</p>
<p class="muted">過去問題はIPA（独立行政法人 情報処理推進機構）が公開しているものです。問題文は載せていません。このキットは、IPAが作成・承認・推薦したものではありません。</p></footer>'''
SRC = f'''<ul class="muted">
<li>IPA「過去問題」{a('https://www.ipa.go.jp/shiken/mondai-kaiotu/index.html')}</li>
<li>IPA「試験要綱 Ver.1.5.7」（合格基準・分野の一覧）{a('https://www.ipa.go.jp/shiken/syllabus/dbu78f0000005u03-att/youkou_ver1_5_7.pdf')}</li>
<li>IPA「シラバス」IP Ver.1.6.5／FE Ver.1.9.2／AP Ver.1.7.2 {a('https://www.ipa.go.jp/shiken/syllabus/gaiyou.html')}</li>
<li>IPA「2027年度以降の試験制度について」（2026-12-22）{a(NEWS)}</li>
<li>IPA「ITパスポート試験専用サイト終了のお知らせ」（2026-12-24）{a(IPNEWS)}</li></ul>'''


def index():
    cards = ''.join(f'''<section class="exam"><span class="k">{e['k']}</span><h3>{e['name']}</h3>
<p class="n">{e['kai']}・{e['n']}問</p><p class="muted">{e['extra'] or '&nbsp;'}</p><div class="sp"></div>
<a class="btn" href="{SHEET}{e['id']}/copy" target="_blank" rel="noopener">コピーを作成</a>
<a class="sub-a" href="{SHEET}{e['id']}/preview" target="_blank" rel="noopener">先に中を見る</a></section>''' for e in EXAMS)
    video = (f'<h2 id="video">紹介動画</h2><div class="yt"><iframe src="https://www.youtube-nocookie.com/embed/{YOUTUBE}" title="過去問演習キットの紹介動画" allow="encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
             if YOUTUBE else '')
    body = f'''<header>{BADGE}<h1>過去問演習キット</h1>
<p class="lead">ITパスポート・基本情報・応用情報の過去問を、くり返し解いて記録するGoogleスプレッドシートです。同じ回を10周まで記録でき、弱い分野が分かります。</p></header>
<h2 id="get" style="margin-top:20px">試験を選ぶ</h2>
<div class="exams">{cards}</div>
<p class="muted">無料です。使うのはGoogleアカウントだけ。記録は自分のGoogleドライブに残り、配布元には届きません。画面が広いパソコンが使いやすいです。</p>
<h2 id="how">使い方</h2><ol class="steps">
<li><b>① 写す</b>「コピーを作成」を押す。自分のドライブに入る</li>
<li><b>② 解く</b>回のシートのリンクから問題を開き、答えを一覧から選ぶ</li>
<li><b>③ 見る</b>ダッシュボードで弱い分野を見て、次の周で解き直す</li></ol>
<p style="margin-top:12px">{a('manual/', '操作マニュアル（画面つき）を読む')}</p>
<h2 id="see">できること</h2>{CHARTS}<p class="cap">分野ごとの正答率。画面の数字は見本です。</p>
<ul><li>20回分・{TOTAL:,}問の正解と分野が入っている。答えを選ぶと、その場で色が付く</li>
<li>周ごとの正答率と、合格ライン60％に届いたかが出る</li>
<li>23の分野から、強みTOP3・弱みTOP3が自動で出る</li>
<li>引っかかった問題は、躓きノートに自分の言葉でまとめられる</li></ul>
{video}
<h2 id="pdf">問題PDFの場所</h2>
<p>シートの中の「問題PDF」が開けないときは、ここから開いてください。</p>
<div class="tw"><table><thead><tr><th scope="col">試験</th><th scope="col">IPAの公開ページ</th></tr></thead><tbody>
<tr><th scope="row">IP</th><td>2027年1月28日 19:00まで：{a('https://www3.jitec.ipa.go.jp/JitesCbt/html/openinfo/questions.html', 'ITパスポート試験の専用サイト')}<br>2027年1月7日から（予定）：新しい申込サイト</td></tr>
<tr><th scope="row">FE</th><td>{a('https://www.ipa.go.jp/shiken/mondai-kaiotu/sg_fe/koukai/index.html', '基本情報技術者試験の公開問題')}</td></tr>
<tr><th scope="row">AP</th><td>{a('https://www.ipa.go.jp/shiken/mondai-kaiotu/index.html', '過去問題（年度ごと）')}</td></tr></tbody></table></div>
<p class="note" style="margin-top:12px"><b>ITパスポートを使う人へ</b><br>専用サイトは、2026年12月28日 18:00〜2027年1月5日 10:00にメンテナンスで止まり、2027年1月28日 19:00に終わります（{a(IPNEWS, 'IPAの発表')}）。その後は、シートのリンクから問題が開けなくなります。新しい場所が分かったら、このページを直します。</p>
<h2 id="news">試験の変更について</h2>
<ul><li>応用情報技術者試験は2026年度で終了します。後継の試験は2027年秋以降の開始予定です</li>
<li>ITパスポート試験と基本情報技術者試験は、2027年4月から新しい制度に変わる予定です</li>
<li>このキットは、2026年度までの試験の分野で作っています（{a(NEWS, 'IPAの発表')}）</li></ul>
<h2 id="form">誤りの報告・感想</h2>
<p>正解や分野の誤り、感想、要望は、{a(FORM, '誤りの報告・感想フォーム')}から送ってください。1〜2分で終わります。名前は要りません。</p>
<p class="note">問題ごとの分野は、IPAのシラバスに照らしてAIが付けました。IPA公式の分類ではありません。正解はIPAの解答例から写しています。</p>
<h2 id="src">出典</h2>{SRC}{FOOT}'''
    return page('過去問演習キット｜ITパスポート・基本情報・応用情報', 'ITパスポート・基本情報・応用情報の過去問を10周まで記録し、弱い分野を見つけるGoogleスプレッドシート。無料。', body)


def manual():
    toc = [('start', 'はじめに：3つだけ'), ('copy', '自分のドライブに写す'), ('solve', '解いて、答えを選ぶ'), ('ans', '正解を出す・隠す'),
           ('b', '科目Bの記録（AP）'), ('note', '躓きノート'), ('dash', 'ダッシュボードを見る'), ('loop', '10周の回し方'),
           ('rule', '触らない所・元に戻す'), ('faq', '困ったとき'), ('src', '出典')]
    s = [f'''<header>{BADGE}<h1>過去問演習キット 操作マニュアル</h1>
<p class="muted">{VERSION}　対象：ITパスポート・基本情報・応用情報を受ける人、過去問で学び直す人</p></header>
<div class="card hero">{qr_svg(SITE, '配布ページを開くQRコード（URLは右に書いてあります）')}<div><p><b>スマホのカメラで読むと、配布ページが開きます</b></p>
<p>{a(SITE)}</p><p class="muted">無料。記録は自分のGoogleドライブに残り、配布元には届きません。</p></div></div>
<nav class="card" aria-label="目次"><h3>目次</h3><ol class="toc">''' + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + '</ol></nav>']
    s.append('''<h2 id="start">1. はじめに：3つだけ</h2><ol class="steps">
<li><b>① 写す</b>配布ページで試験を選び、「コピーを作成」を押す</li>
<li><b>② 解く</b>回のシートを開いて解き、答えを一覧から選ぶ</li>
<li><b>③ 見る</b>ダッシュボードで、弱い分野を確かめる</li></ol>
<p class="muted" style="margin-top:12px">赤い番号は、写真の中の場所と、下の説明の番号が対応しています。画面はAP（応用情報）のもので、数字は見本です。IP・FEも同じ作りです。スマホで写真が切れているときは、写真を横に動かしてください。</p>''')
    s.append('<h2 id="copy">2. 自分のドライブに写す</h2>' + shot('copy.png', 'Googleスプレッドシートのコピー画面。「コピーを作成」の青いボタンがある。', None, [(1, 100, 185)]) + nums([
        '「コピーを作成」を押す。自分のGoogleドライブに、同じシートが1つできます。次からは、そのシートを開いて使います'])
        + '<p class="muted">Googleにログインしていないときは、先にログインの画面が出ます。コピーした後のシートは、ほかの人からは見えません（自分で共有したときを除く）。</p>')
    s.append('<h2 id="solve">3. 解いて、答えを選ぶ</h2><p>下に並ぶシートの名前が、試験の回です（例：10_A_R7秋＝令和7年度 秋期）。</p>' + shot('answer.png', '解答用紙。上に実施日・正答率・判定、下に問題ごとの答え。正解は緑、不正解は赤。', (0, 0, 982, 440), [
        (1, 446, 30), (2, 255, 62), (3, 255, 190), (4, 255, 110), (5, 926, 201)]) + nums([
        '「問題PDF」を押す。IPAの公式サイトの問題が開きます',
        '実施日を入れる（例：2026/10/4）',
        '答えを一覧から選ぶ。正解は緑、不正解は赤になります。黄色のセルだけに入れます',
        '正答率と判定が、その場で出ます。60％（APは80問中48問）に届くと「合格ライン以上」、届かないときは「あと○問」',
        '引っかかった問題は「躓き」で☑を選ぶ。躓きノートの一覧に出ます']))
    s.append('<h2 id="ans">4. 正解を出す・隠す</h2>' + shot('answer_shown.png', '「正解を表示」に☑を入れた解答用紙。正解の列にア〜エが並んで見える。', (0, 88, 660, 345), [(1, 255, 32), (2, 226, 98)]) + nums([
        '「正解を表示」の☑を押すと、正解の列が出ます。もう一度押すと隠れます',
        '正解の列。解いている間は隠しておきます']))
    s.append('''<h2 id="b">5. 科目Bの記録（AP）</h2>
<p>APの科目B（午後）は文章で答える問題なので、自分で採点した点を記録します。「20_B_科目B」のシートで、選んだ問に☑を入れ、周ごとに 0・25・50・75・100％ から選びます。解答例のリンクは、行ごとにあります。</p>
<p class="muted">FEの科目Bは選ぶ問題なので、科目Aと同じシートで記録します。</p>''')
    s.append('<h2 id="note">6. 躓きノート</h2>' + shot('note_pick.png', '躓きノートの「試験・回・問」の一覧。☑を付けた問2、問8、問14、問28が並ぶ。', (0, 0, 960, 209), [(1, 196, 103)])
             + shot('note.png', '躓きノートの記入例。問、中分類、躓いた理由、調べた結果、出典URL、理解度の列。', (0, 0, 1059, 182), [(2, 326, 76), (3, 424, 76), (4, 762, 76), (5, 1040, 76)]) + nums([
        '「試験・回・問」を一覧から選ぶ。☑を付けた問が出ます。一覧が空のときは、閉じてもう一度開いてください',
        '中分類（分野）は自動で入ります',
        '躓いた理由を選ぶ：用語を知らない／計算・手順／問題文の読み違い／2択で迷った／その他',
        '調べた結果を、自分の言葉で1〜2行書く。調べたページのURLも残しておくと、見返すときに役立ちます',
        '理解度を選ぶ：◎ 説明できる／○ 解ける／△ あいまい／× まだ']))
    s.append('<h2 id="dash">7. ダッシュボードを見る</h2>' + DASH + nums([
        'これまでの解答の数、正答率、合格ライン60％との差、躓きノートの件数',
        '強みTOP3。正答率60％以上の分野から出ます',
        '弱みTOP3。60％未満の分野から出ます。次に解き直すのはここです',
        '3つの系（テクノロジ・マネジメント・ストラテジ）ごとの正答率',
        '1周目から10周目まで、正答率がどう変わったか'])
        + '<p class="muted">強み・弱みは、10問以上解いた分野だけで決めています。解いた数が少ないうちは出ません。</p>'
        + CHARTS + '<p class="cap">分野別の正答率。短い棒が、苦手な分野です。</p>'
        + shot('dash_mid.png', '回と周の一覧表。令和7年度秋期は1周目53％から6周目86％まで、色が濃くなっている。', (0, 203, 662, 393)) + '<p class="cap">回×周の一覧。色が濃いほど、正答率が高い回です。</p>')
    s.append('''<h2 id="loop">8. 10周の回し方</h2>
<ol><li>1周目：全部解く。引っかかった問題に☑を付ける</li><li>躓きノートに、☑の問題を調べて書く</li><li>ダッシュボードで弱い分野を見る</li><li>日を空けて、同じ回をもう1周する</li></ol>
<p class="muted">右端の「正答回数」が少ない問題は、くり返し間違えている問題です。</p>''')
    s.append('''<h2 id="rule">9. 触らない所・元に戻す</h2>
<ul><li>入れてよいのは黄色のセルと、「正解を表示」の☑だけです。ほかのセルを変えようとすると、確認の画面が出ます。そのときは「キャンセル」を押してください</li>
<li>間違えて変えたときは、メニューの「ファイル」→「変更履歴」→「変更履歴を表示」で、前の状態に戻せます</li></ul>''')
    s.append(f'''<h2 id="faq">10. 困ったとき</h2><div class="tw"><table><thead><tr><th scope="col">こんなとき</th><th scope="col">やること</th></tr></thead><tbody>
<tr><td>入力できない</td><td>配布元のシートを開いています。配布ページの「コピーを作成」から、自分のシートを作ってください</td></tr>
<tr><td>問題PDFが開けない</td><td>配布ページの{a(SITE + '#pdf', '「問題PDFの場所」')}から開いてください。ITパスポートは、専用サイトの終了で2027年1月28日 19:00に場所が変わります</td></tr>
<tr><td>強み・弱みが「まだなし」と出る</td><td>10問以上解いた分野が出てから表示します。まず1回分を解いてください。基本情報は1回が26問と少ないので、2回分か2周目から出ます</td></tr>
<tr><td>躓きノートの一覧が空</td><td>解答用紙の「躓き」に☑があるか確かめ、一覧を閉じてもう一度開いてください</td></tr>
<tr><td>最初からやり直したい</td><td>配布ページで、もう一度「コピーを作成」を押すと、記録のない新しいシートができます</td></tr>
<tr><td>正解や分野の誤りを見つけた。感想を伝えたい</td><td>{a(FORM, '誤りの報告・感想フォーム')}から送ってください</td></tr></tbody></table></div>''')
    s.append(f'''<h2 id="src">11. 出典</h2><p class="note">正解はIPAの解答例から写しました。問題ごとの分野は、IPAのシラバスに照らしてAIが付けたもので、IPA公式の分類ではありません。APは2026年度で終了し、IP・FEは2027年4月から新しい制度に変わる予定です。このキットは2026年度までの分野で作っています。</p>{SRC}{FOOT}''')
    return page('過去問演習キット 操作マニュアル', '過去問演習キット（IP・FE・AP）の使い方。画面つき。', ''.join(s))


for path, html in (('index.html', index()), ('manual/index.html', manual())):
    out = ROOT / path
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print(path, round(len(html.encode()) / 1024), 'KB')
