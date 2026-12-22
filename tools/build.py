#!/usr/bin/env python3
"""Rehber sayfalarını üretir: python3 tools/build.py
Kaynak: ~/isimo/src/data/dict/*.json (kelimeler), ~/lokma/api/src/foods.ts (besin tablosu).
Üretilen klasörler: isim-sehir/, yemek-kalorileri/, carpim-tablosu/, kodlama-etkinligi/, arkadaslarla-oyun/ + sitemap.xml + index.html içindeki sabit liste.
"""
import json, re, html, datetime
from pathlib import Path
from urllib.parse import quote
R = Path(__file__).resolve().parent.parent
H = Path.home()
BASE = "https://ahmetercikan.github.io/uygulamalar/"
TODAY = datetime.date.today().isoformat()
e = html.escape
LET = 'ABCÇDEFGHIİJKLMNOÖPRSŞTUÜVYZ'
SLUG = {'Ç':'c-cedilli','I':'noktasiz-i','Ö':'noktali-o','Ş':'s-cedilli','Ü':'noktali-u','İ':'i'}
slug = lambda l: SLUG.get(l, l.lower()) + '-harfi'
up = lambda c: {'i':'İ','ı':'I'}.get(c, c.upper())
low = lambda s: s.replace('I','ı').replace('İ','i').lower()
CATS = [('isim','İsim'),('sehir','Şehir'),('hayvan','Hayvan'),('bitki','Bitki'),('esya','Eşya'),('ulke','Ülke'),('meslek','Meslek'),('yemek','Yemek'),('renk','Renk'),('spor','Spor ve oyun')]
PROPER = {'isim','sehir','ulke'}
APPS = {
 'isimo': ('İsim Şehir','com.ahmetercikan.isimsehir','id6830780251','isimo.png','Arkadaşlarınla online ya da botlara karşı oyna. Ücretsiz, üyelik istemez.'),
 'calomivo': ('Calomivo','com.ahmetercikan.calomivo','id6845031443','calomivo.png','Yemeğinin fotoğrafını çek, kalorisi hesaplansın. Günde 5 fotoğraf ücretsiz.'),
 'sayio': ('Sayio','com.ahmetercikan.sayio',None,'sayio.png','Çarpım tablosu ve zihinden işlem, sesli anlatımla. Ücretsiz.'),
 'kodbot': ('Kodbot','com.ahmetercikan.alyabotic','id6831996351','kodbot.png','Robotunu bloklarla kodla, Python karşılığını gör. İlk dünya ücretsiz.'),
 'gasstory': ('Gas Story','com.ahmetercikan.gasstory','id6830748718','gasstory.png','1-4 kişilik komik rafting oyunu. Ücretsiz.'),
}
def play(pkg, camp): return f"https://play.google.com/store/apps/details?id={pkg}&referrer=" + quote(f"utm_source=rehber&utm_medium=web&utm_campaign={camp}", safe='')
def card(k, camp, web=None):
    n,p,i,ic,d = APPS[k]
    b = f'<a class="b" href="{e(play(p,camp))}">Google Play</a>'
    if i: b += f'<a class="b" href="https://apps.apple.com/tr/app/{i}">App Store</a>'
    if web: b += f'<a class="b o" href="{web}">Tarayıcıda oyna</a>'
    return f'<aside class="card noprint"><img src="{{root}}icons/{ic}" alt="{n} simgesi" width="64" height="64"><div><strong>{n}</strong><p>{d}</p><div class="bs">{b}</div></div></aside>'
CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#111;font:17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}
.w{max-width:820px;margin:0 auto;padding:0 20px}header{border-bottom:1px solid #e8e8e8}header .w{display:flex;gap:20px;align-items:center;min-height:60px;font-size:.93rem;flex-wrap:wrap}
a{color:#0b5cad}header a{color:#111;text-decoration:none}header a:first-child{font-weight:600;margin-right:auto}h1{font-size:clamp(1.7rem,5vw,2.4rem);line-height:1.2;margin:36px 0 12px;text-wrap:balance}
h2{font-size:1.25rem;margin:36px 0 8px}.lead{font-size:1.08rem;color:#3a3a3a}table{border-collapse:collapse;width:100%;font-size:.95rem}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #e8e8e8;vertical-align:top}th{font-weight:600}
.n{text-align:right;font-variant-numeric:tabular-nums}.scroll{overflow-x:auto}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(56px,1fr));gap:8px;padding:0;list-style:none}
.grid a{display:grid;place-items:center;height:56px;border:1px solid #d8d8d8;border-radius:8px;font-weight:700;font-size:1.2rem;text-decoration:none;color:#111}.grid a:hover,.grid a[aria-current]{background:#111;color:#fff}
.words{columns:2;column-gap:32px;padding-left:20px;margin:8px 0}@media(min-width:640px){.words{columns:3}}.words li{break-inside:avoid}
.card{display:flex;gap:16px;background:#f5f5f5;border-radius:12px;padding:18px;margin:28px 0}.card img{border-radius:14px;flex:none}.card p{margin:2px 0 10px;font-size:.95rem}.bs{display:flex;flex-wrap:wrap;gap:8px}
.b,button{display:inline-flex;align-items:center;min-height:42px;padding:0 15px;border-radius:8px;background:#111;color:#fff;text-decoration:none;font:500 .9rem/1 inherit;font-family:inherit;border:0;cursor:pointer}.b.o{background:#fff;color:#111;border:1px solid #bbb}
input{font:inherit;width:100%;padding:11px 14px;border:1px solid #aaa;border-radius:8px;margin:12px 0}.small,footer{font-size:.87rem;color:#5c5c5c}footer{border-top:1px solid #e8e8e8;margin-top:56px;padding:24px 0 48px}
a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #0b5cad;outline-offset:2px}
.sheet td,.sheet th{border:1px solid #333}.sheet td{height:40px}.mul td,.mul th{text-align:center;border:1px solid #999;padding:7px 2px}
@media print{header,footer,.noprint{display:none!important}body{font-size:11pt}.w{max-width:none;padding:0}h1{margin:0 0 8px;font-size:18pt}@page{margin:12mm}}"""
PAGES = []
def page(path, title, desc, body, faq=None, crumbs=None):
    depth = path.count('/'); root = '../'*depth
    ld = []
    if crumbs: ld.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(crumbs+[(title,path)])]})
    t = f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="article"><meta property="og:locale" content="tr_TR"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}logo-512.png">
<link rel="icon" href="{root}favicon-32.png"><link rel="stylesheet" href="{root}rehber.css">
{''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False)+'</script>' for x in ld)}</head><body>
<header><div class="w"><a href="{root}">KingSmile Studios</a><a href="{root}isim-sehir/">İsim Şehir cevapları</a><a href="{root}yemek-kalorileri/">Yemek kalorileri</a><a href="{root}carpim-tablosu/">Çarpım tablosu</a></div></header>
<main class="w">{body.replace('{root}',root)}</main>
<footer><div class="w">Bu sayfayı KingSmile Studios hazırladı; sayfada tanıtılan uygulamalar bize aittir. <a href="{root}">Tüm uygulamalar</a></div></footer></body></html>'''
    f = R/path/'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding='utf-8'); PAGES.append(path)

# ---------- İsim Şehir ----------
rank = {w:i for i,w in enumerate(json.load(open(H/'isimo/src/data/harf.json'))['top'])}
D = {}
for c,_ in CATS:
    seen = {}
    SKIP = {'sehir': {'Idır'}, 'bitki': {'bitki'}}.get(c, set())
    for w in json.load(open(H/f'isimo/src/data/dict/{c}.json')):
        w = w.strip()
        if w in SKIP: continue
        if c not in PROPER: w = low(w); w = up(w[0]) + w[1:]
        seen.setdefault(low(w), w)
    D[c] = list(seen.values())
def words(c,l): return [w for w in D[c] if up(w[0])==l]
def common(ws): return min(ws, key=lambda w:(rank.get(low(w),10**6), ' ' in w, len(w)))
ILLER = 'İstanbul Ankara İzmir Bursa Antalya Adana Konya Gaziantep Şanlıurfa Kocaeli Mersin Diyarbakır Hatay Manisa Kayseri Samsun Balıkesir Kahramanmaraş Van Aydın Tekirdağ Sakarya Denizli Muğla Eskişehir Mardin Malatya Trabzon Erzurum Ordu Afyonkarahisar Sivas Adıyaman Tokat Zonguldak Elazığ Batman Kütahya Çanakkale Osmaniye Çorum Şırnak Ağrı Giresun Isparta Aksaray Yozgat Edirne Düzce Muş Kastamonu Uşak Kırklareli Niğde Bitlis Rize Amasya Siirt Bolu Nevşehir Yalova Bingöl Kırıkkale Hakkari Kars Burdur Karaman Karabük Kırşehir Erzincan Sinop Bilecik Bartın Iğdır Çankırı Artvin Kilis Gümüşhane Ardahan Tunceli Bayburt Londra Paris Üsküdar Ürgüp Ödemiş Ünye Of Fethiye Finike Foça Lizbon Lefkoşa Pekin Prag Roma Cizre Ceyhan Viyana Venedik Varşova Jakarta Oslo'.split()
ISIMLER = 'Ayşe Burak Can Çağla Deniz Elif Fatma Gamze Hasan Işıl İbrahim Jale Kemal Leyla Mehmet Nur Osman Özlem Pınar Recep Selin Şule Tuğba Umut Ümit Volkan Yusuf Zeynep'.split()
def pick(c, ws):
    if c == 'isim':
        for x in ISIMLER:
            if x in ws: return x
    if c == 'sehir':
        for x in ILLER:
            if x in ws: return x
    return common(ws)
def grid(cur=None, pre=''): return '<ul class="grid">'+''.join(f'<li><a href="{pre}{slug(l)}/"{" aria-current=page" if l==cur else ""}>{l}</a></li>' for l in LET)+'</ul>'
hard = sorted(LET, key=lambda l: sum(len(words(c,l)) for c,_ in CATS))
for l in LET:
    W = {c:words(c,l) for c,_ in CATS}; tot = sum(map(len,W.values()))
    rows = ''.join(f'<tr><th>{n}</th><td>{e(pick(c,W[c])) if W[c] else "Listemizde yok"}</td><td class="n">{len(W[c])}</td></tr>' for c,n in CATS)
    few = sorted([(len(W[c]),n,c) for c,n in CATS if W[c]])[:2]
    tip = ' ve '.join(f'{low(n)} ({k} cevap)' for k,n,_ in few)
    pos = hard.index(l)+1
    lev = f'Bizim listede en az cevabı olan {pos}. harf, yani zor harflerden.' if pos<=8 else ('Cevabı bol, kolay harflerden.' if pos>20 else 'Orta zorlukta bir harf.')
    secs = ''.join(f'<h2 id="{c}">{l} harfi ile {low(n)}</h2><ul class="words">'+''.join(f'<li>{e(w)}</li>' for w in W[c])+'</ul>' for c,n in CATS if W[c])
    ex = ', '.join(pick(c,W[c]) for c in ('sehir','hayvan','bitki') if W[c])
    page(f'isim-sehir/{slug(l)}/', f'{l} Harfi ile İsim Şehir Hayvan Bitki Eşya Cevapları', f'{l} harfiyle başlayan {tot} İsim Şehir cevabı: {ex} ve daha fazlası. İsim, şehir, hayvan, bitki, eşya, ülke, meslek ve yemek listeleri.',
      f'<h1>{l} harfi ile İsim Şehir cevapları</h1><p class="lead">{l} harfiyle başlayan {tot} cevap, {sum(1 for x in W.values() if x)} kategoride. {lev} En çok zorlayan kutular: {tip}.</p>'
      f'<h2>Acelen varsa</h2><div class="scroll"><table><thead><tr><th>Kategori</th><th>Örnek cevap</th><th class="n">Listede</th></tr></thead><tbody>{rows}</tbody></table></div>'
      f'<p>Aynı cevabı başkası da yazarsa 5, tek yazan sensen 10 puan alırsın. Bu yüzden tablodakini değil, aşağıdaki listelerden daha az bilinen birini seçmek kazandırır.</p>'
      + card('isimo','harf','https://ahmetercikan.github.io/isimo/') + secs + f'<h2>Diğer harfler</h2>{grid(l,"../")}', crumbs=[('Uygulamalar',''),('İsim Şehir cevapları','isim-sehir/')])
total = sum(len(v) for v in D.values())
page('isim-sehir/','İsim Şehir Cevapları: Harf Harf Tüm Liste ve Kurallar',f'İsim Şehir Hayvan Bitki Eşya oyunu için A’dan Z’ye {total} cevap, puanlama kuralları ve yazdırılabilir oyun kâğıdı.',
 f'<h1>İsim Şehir cevapları, harf harf</h1><p class="lead">Takıldığın harfi seç. İsim, şehir, hayvan, bitki, eşya ve beş kategori daha: toplam {total} cevap.</p>{grid()}'
 f'<p><a href="kagidi/">Yazdırılabilir İsim Şehir kâğıdı</a></p>' + card('isimo','hub','https://ahmetercikan.github.io/isimo/') +
 '<h2>Nasıl oynanır?</h2><ol><li>Herkes kâğıdına kategorileri yazar.</li><li>Biri içinden alfabeyi sayar, bir başkası “dur” der. Çıkan harfle oynanır.</li><li>Bütün kutuları ilk dolduran turu bitirir. Bizim uygulamada STOP dendikten sonra diğerlerine 10 saniye kalır.</li><li>Cevaplar okunur, puanlar yazılır, yeni harfe geçilir.</li></ol>'
 '<h2>Puanlama</h2><table><tr><th>Cevabı yalnız sen yazdın</th><td class="n">10</td></tr><tr><th>Başkası da aynısını yazdı</th><td class="n">5</td></tr><tr><th>O kutuyu yalnız sen doldurabildin</th><td class="n">20</td></tr><tr><th>Boş ya da yanlış harf</th><td class="n">0</td></tr></table>'
 f'<h2>En zor harfler</h2><p>Listemizde en az cevabı olan harfler sırasıyla {", ".join(hard[:5])}. Ğ ile Türkçe kelime başlamadığı için oyunda kullanılmaz.</p>', crumbs=[('Uygulamalar','')])
hd = ['Harf','İsim','Şehir','Hayvan','Bitki','Eşya','Ülke','Puan']
page('isim-sehir/kagidi/','İsim Şehir Kâğıdı: Ücretsiz Yazdır','Boş İsim Şehir Hayvan Bitki Eşya oyun kâğıdını ücretsiz yazdır. A4 sayfada 20 tur.',
 '<h1>İsim Şehir kâğıdı</h1><p class="noprint lead">A4 sayfada 20 tur. Yazdırırken yatay yönü seçersen kutular genişler. Düğmelerle birlikte bu yazı da kâğıda çıkmaz.</p><p class="noprint"><button onclick="print()">Yazdır ya da PDF kaydet</button></p>'
 '<p>Oyuncu: ______________________________</p><div class="scroll"><table class="sheet"><thead><tr>'+''.join(f'<th>{x}</th>' for x in hd)+'</tr></thead><tbody>'+('<tr>'+'<td></td>'*8+'</tr>')*20+'</tbody></table></div>'
 + card('isimo','kagit','https://ahmetercikan.github.io/isimo/'), crumbs=[('Uygulamalar',''),('İsim Şehir cevapları','isim-sehir/')])

# ---------- Kalori ----------
src = (H/'lokma/api/src/foods.ts').read_text(encoding='utf-8')
sec, foods = 'Diğer', []
start = src.index('const ROWS'); 
for line in src[start:src.index('\n];', start)].splitlines():
    m = re.match(r"\s*// (.+)", line)
    if m: sec = m[1].strip(); continue
    m = re.match(r"\s*\[(['\"])(.+?)\1, (['\"]).*?\3, ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), (['\"])(.+?)\9\]", line)
    if m: foods.append((sec, m[2], float(m[4]), float(m[5]), float(m[6]), float(m[7]), float(m[8]), m[10]))
raw = len(re.findall(r"^\s*\[['\"]", src[start:src.index('\n];', start)], re.M))
assert len(foods)==raw, (len(foods), raw)
g = lambda x: f'{x:g}'.replace('.',',')
body, last = '', None
for s,n,k,p,c,f,gr,pn in foods:
    if s!=last: body += f'</tbody><tbody><tr class="sec"><th colspan="6">{e(s)}</th></tr>'; last=s
    body += f'<tr class="f"><td>{e(n)}</td><td>{e(pn)} ({g(gr)} g)</td><td class="n"><strong>{round(k*gr/100)}</strong></td><td class="n">{g(k)}</td><td class="n">{g(p)}</td><td class="n">{g(c)} / {g(f)}</td></tr>'
F = {x[1]:x for x in foods}
def kc(n): x=F[n]; return round(x[2]*x[6]/100)
page('yemek-kalorileri/','Yemek Kalorileri Tablosu: Porsiyon Başına Kaç Kalori?',f'{len(foods)} Türk ve dünya yemeğinin porsiyon ve 100 gram kalorisi, protein, karbonhidrat ve yağ değerleri tek tabloda.',
 f'<h1>Yemek kalorileri tablosu</h1><p class="lead">{len(foods)} yiyeceğin porsiyon ve 100 gram değerleri. Örneğin 1 simit yaklaşık {kc("Simit")}, 1 kase mercimek çorbası yaklaşık {kc("Mercimek çorbası")} kalori.</p>'
 '<label for="q">Yemek ara</label><input id="q" type="search" placeholder="simit, mantı, pilav" autocomplete="off"><p id="none" hidden>Bu yemek tabloda yok.</p>'
 f'<div class="scroll"><table id="t"><thead><tr><th>Yiyecek</th><th>Porsiyon</th><th class="n">Porsiyon kcal</th><th class="n">100 g kcal</th><th class="n">Protein (g)</th><th class="n">Karb. / yağ (g)</th></tr></thead><tbody>{body}</tbody></table></div>'
 '<p class="small">Protein, karbonhidrat ve yağ 100 gram içindir. Değerler yaklaşık ortalamalardır; tarife, yağ miktarına ve porsiyona göre değişir. Tıbbi tavsiye değildir.</p>' + card('calomivo','kalori') +
 "<script>const q=document.getElementById('q'),f=s=>s.toLocaleLowerCase('tr'),rs=[...document.querySelectorAll('#t .f')],ss=document.querySelectorAll('#t .sec');q.oninput=()=>{const v=f(q.value.trim());let n=0;rs.forEach(r=>{const h=!f(r.cells[0].textContent).includes(v);r.hidden=h;if(!h)n++});ss.forEach(s=>s.hidden=!!v);document.getElementById('none').hidden=n>0}</script>", crumbs=[('Uygulamalar','')])

# ---------- Çarpım tablosu ----------
mt = '<table class="mul"><tr><th>×</th>'+''.join(f'<th>{i}</th>' for i in range(1,11))+'</tr>'+''.join(f'<tr><th>{a}</th>'+''.join(f'<td>{a*b}</td>' for b in range(1,11))+'</tr>' for a in range(1,11))+'</table>'
page('carpim-tablosu/','Çarpım Tablosu: Yazdır ve Ezberlemeden Öğren','Yazdırılabilir 1-10 çarpım tablosu ve her sayı için akılda kalan kolay yollar. 7 × 8, 6 × 7 ve 9’lar için püf noktaları.',
 f'<h1>Çarpım tablosu</h1><p class="noprint"><button onclick="print()">Yazdır ya da PDF kaydet</button></p><div class="scroll">{mt}</div><div class="noprint"><h2>Ezberlemeden: kolay yollar</h2><p>Tabloda 100 kutu var ama 3 × 7 ile 7 × 3 aynı olduğu için öğrenilecek 55 çarpım kalır. 1’leri ve 10’ları da çıkarınca geriye 36 tane kalır.</p>'
 '<table><tr><th>2’ler</th><td>Sayıyı kendisiyle topla. 2 × 7 = 7 + 7 = 14</td></tr><tr><th>4’ler</th><td>İki kere ikiye katla. 4 × 6: 12, sonra 24</td></tr><tr><th>5’ler</th><td>10 katının yarısını al. 5 × 8 = 80 ÷ 2 = 40</td></tr><tr><th>6’lar</th><td>5 katına bir tane daha ekle. 6 × 7 = 35 + 7 = 42</td></tr><tr><th>7’ler</th><td>5 parça ile 2 parçayı topla. 7 × 8 = 40 + 16 = 56</td></tr><tr><th>8’ler</th><td>10 katından 2 katını çıkar. 8 × 9 = 90 − 18 = 72</td></tr><tr><th>9’lar</th><td>10 katından bir tane çıkar. 9 × 6 = 60 − 6 = 54</td></tr></table>'
 '<h2>Evde nasıl çalışılır?</h2><p>Her gün birkaç dakika, birkaç çarpım yeter. Bilinenleri seyrek, takılınanları sık sorun. Süre tutmayın; çocuk cevabı nasıl bulduğunu anlatabiliyorsa yöntem oturmuş demektir.</p></div>' + card('sayio','carpim'), crumbs=[('Uygulamalar','')])

# ---------- Kodlama etkinliği ----------
page('kodlama-etkinligi/','Bilgisayarsız Kodlama Etkinliği: 40 Dakikalık Ders Planı','İlkokul için hazır, bilgisayarsız kodlama etkinliği. Kâğıt ızgara ve oklarla sıralama, döngü ve hata ayıklama; 40 dakikalık ders planı.',
 '<h1>Bilgisayarsız kodlama etkinliği</h1><p class="lead">İlkokul sınıfı için 40 dakikalık hazır plan. Öğrenciler ikişerli çalışır: biri programcı, diğeri robot olur.</p><h2>Malzeme</h2><ul><li>Yere bantla çizilmiş ya da kâğıda basılmış 5 × 5 kare ızgara</li><li>“İleri”, “sağa dön”, “sola dön” ve “tekrarla” yazılı kâğıtlar</li><li>Hedef için bir nesne, engel için birkaç kitap</li></ul>'
 '<h2>Akış</h2><table><tr><th>0-5 dk</th><td>Öğretmen robot olur. Sınıf onu kapıya yürütür; “yürü” gibi belirsiz komutlarda yerinde durur. Komutun net olması gerektiği konuşulur.</td></tr><tr><th>5-15 dk</th><td><b>Sıralama.</b> Programcı komut kâğıtlarını dizer, robot yalnızca yazanı yapar. Amaç hedefe varmak.</td></tr><tr><th>15-25 dk</th><td><b>Hata ayıklama.</b> Engeller eklenir. Robot takılırsa baştan yazmak yerine yanlış adım bulunur ve yalnızca o değiştirilir.</td></tr><tr><th>25-35 dk</th><td><b>Döngü.</b> Art arda gelen “ileri” kâğıtları tek bir “4 kere tekrarla” ile değiştirilir. En kısa programı yazan çift anlatır.</td></tr><tr><th>35-40 dk</th><td>Kapanış: Hangi adım yanlıştı, nasıl buldunuz? Tekrarla ne işe yaradı?</td></tr></table>'
 '<h2>Seviyeyi ayarlamak</h2><p>Küçük sınıflarda dönüş komutlarını çıkarıp yön oklarını kullanın. Büyük sınıflarda “önünde engel varsa sağa dön” kuralını ekleyin; bu, koşul kavramına geçiştir.</p><h2>Ekranda devam</h2><p>Aynı kavramlar Kodbot’ta görev görev ilerler; bloklar aynı anda Python koduna dönüşür. Reklam yok, hesap gerekmez, internetsiz çalışır.</p>' + card('kodbot','ders'), crumbs=[('Uygulamalar','')])

# ---------- Arkadaşlarla ----------
page('arkadaslarla-oyun/','Arkadaşlarla Online Oynanacak Ücretsiz Oyunlar: Oda Kodu ile','İndirmeden, tarayıcıda oda kodu paylaşarak arkadaşlarınla oynayabileceğin iki ücretsiz oyun: İsim Şehir ve Gas Story.',
 '<h1>Arkadaşlarla uzaktan oynanacak iki ücretsiz oyun</h1><p class="lead">İkisi de bizim yaptığımız oyunlar. İkisini de tarayıcıda açıp oda kodunu göndermen yeterli.</p><h2>10 kişiye kadar: İsim Şehir</h2><p>Herkes kendi telefonundan yazar, puanı uygulama hesaplar. Aile grubunda ya da görüntülü konuşurken oynamaya uygun. Aynı odada film bilgi yarışması da açılabilir. Mesajlaşma ve üyelik yok.</p>'
 + card('isimo','arkadas','https://ahmetercikan.github.io/isimo/') + '<h2>4 kişiye kadar: Gas Story</h2><p>Aynı saldasınız ve kürek yok; salı osurarak ya da geğirerek itiyorsunuz. Herkes aynı tarafa giderse sal devrilir. Kısa bölümlü, gürültülü ve aptalca. Bölüm sonlarında reklam var.</p>'
 + card('gasstory','arkadas','https://ahmetercikan.github.io/gasstory/') + '<h2>Hangisi?</h2><p>Kalabalıksanız ve yaş aralığı genişse İsim Şehir, dört kişi gülmek istiyorsanız Gas Story.</p>', crumbs=[('Uygulamalar','')])

(R/'rehber.css').write_text(CSS, encoding='utf-8')
(R/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in ['']+PAGES)+'</urlset>\n', encoding='utf-8')

# ---------- ana sayfa: arama motoru için sabit liste ----------
ix = (R/'index.html').read_text(encoding='utf-8')
apps = re.findall(r'\{ name: "(.+?)", cat: "(.+?)",.*?icon: "(.+?)",\s*desc: "(.+?)",\s*android: (null|"(.*?)"),\s*ios: (null|"(.*?)")', ix, re.S)
st = ''.join(f'<li class="app"><img src="{i}" alt="{n} simgesi" width="72" height="72"><div><h2>{n}</h2><div class="meta">{c}</div><p>{d}</p></div><div class="stores">'+(f'<a class="store" href="{a}">Google Play</a>' if a else '')+(f'<a class="store" href="{o}">App Store</a>' if o else '')+'</div></li>' for n,c,i,d,_,a,_,o in apps)
ix = re.sub(r'(<ul class="apps" id="list">).*?(</ul>)', lambda m: m[1]+st+m[2], ix, count=1, flags=re.S)
(R/'index.html').write_text(ix, encoding='utf-8')
print(len(PAGES),'sayfa,',total,'kelime,',len(foods),'yemek,',len(apps),'uygulama')
