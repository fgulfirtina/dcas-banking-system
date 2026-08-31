# -*- coding: utf-8 -*-
"""
DCAS_tam_taslak_TR.docx üretici betiği.

Tam Türkçe taslak: §1-§10 + Ek A + Ek B.
Kaynak paket: results/, preregistration/, figures/ (bkz. results/EVIDENCE_INDEX.md).

Bu betik paper/build_taslak_TR.py'den BAĞIMSIZDIR ve ona dokunmaz.

Kullanım:  python paper/build_tam_taslak_TR.py
Çıktı:     paper/DCAS_tam_taslak_TR.docx
"""

import os
import re
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DCAS_tam_taslak_TR.docx")

doc = Document()

# ---------------------------------------------------------------- stil
_n = doc.styles["Normal"]
_n.font.name = "Calibri"
_n.font.size = Pt(11)
_n.paragraph_format.space_after = Pt(8)
_n.paragraph_format.line_spacing = 1.15

for _s, _sz in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
    st = doc.styles[_s]
    st.font.name = "Calibri"
    st.font.size = Pt(_sz)
    st.paragraph_format.space_before = Pt(14)
    st.paragraph_format.space_after = Pt(6)

SEC = []            # (bölüm etiketi, kelime sayısı)
CURRENT = ["ön"]
EQ_COUNT = [0]
NOSRC = []


def _count(text, countit=True):
    if not countit:
        return
    clean = re.sub(r"\[[^\]]*\]", " ", text)
    SEC.append((CURRENT[0], len(clean.split())))
    if "[KAYNAK YOK]" in text:
        NOSRC.append((CURRENT[0], text[:90]))


def sec(label):
    CURRENT[0] = label


def h1(t):
    doc.add_heading(t, level=1)
    _count(t)


def h2(t):
    doc.add_heading(t, level=2)
    _count(t)


def h3(t):
    doc.add_heading(t, level=3)
    _count(t)


def p(t, italic=False, countit=True):
    par = doc.add_paragraph()
    r = par.add_run(t)
    r.italic = italic
    _count(t, countit)
    return par


def bullet(t):
    par = doc.add_paragraph(style="List Bullet")
    par.add_run(t)
    _count(t)
    return par


def eq(body):
    """Numaralı denklem: ayrı satır, sağda (n)."""
    EQ_COUNT[0] += 1
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.left_indent = Cm(1.0)
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.tab_stops.add_tab_stop(Cm(15.3), WD_TAB_ALIGNMENT.RIGHT)
    r = par.add_run(body)
    r.italic = True
    par.add_run("\t(%d)" % EQ_COUNT[0])
    _count(body)
    return EQ_COUNT[0]


def caption(t):
    par = doc.add_paragraph()
    r = par.add_run(t)
    r.italic = True
    r.font.size = Pt(9.5)
    par.paragraph_format.space_after = Pt(10)
    _count(t)


def figure(num, fname, cap):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = par.add_run("[ŞEKİL %d BURAYA — %s]" % (num, fname))
    r.bold = True
    caption(cap)


def table(headers, rows, cap=None, src=None):
    if cap:
        par = doc.add_paragraph()
        r = par.add_run(cap)
        r.bold = True
        r.font.size = Pt(10)
        par.paragraph_format.space_after = Pt(4)
        _count(cap)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        _count(h)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9)
            _count(str(v))
    if src:
        par = doc.add_paragraph()
        r = par.add_run(src)
        r.italic = True
        r.font.size = Pt(9)
        par.paragraph_format.space_after = Pt(10)
        _count(src)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return t


# ================================================================ BAŞLIK
sec("başlık")
ttl = doc.add_heading("DCAS: Bir çok faktörlü kimlik doğrulama şemasının ön-kayıtlı ölçümü", level=0)
for r in ttl.runs:
    r.font.size = Pt(20)

p("Türkçe tam taslak — §1'den §10'a, Ek A ve Ek B ile birlikte. İngilizceye çeviri için hazırlanmıştır.",
  italic=True, countit=False)
p("Çevirmen notu: metindeki her sayının yanında köşeli parantez içinde kaynak dosyası verilmiştir "
  "(ör. [b_sweep.csv, B=1]). Bu işaretler çeviri sırasında tek tek doğrulanmak ve sonra silinmek "
  "üzere bırakılmıştır. Kaynağı bulunamayan hiçbir sayı yazılmamıştır; bulunamadığı yerlerde "
  "[KAYNAK YOK] ibaresi durmaktadır. Şekiller için metinde yer tutucular vardır; şekil dosyaları "
  "figures/ dizinindedir.", italic=True, countit=False)

# ================================================================ §1
sec("§1 Giriş")
h1("1. Giriş")

p("Çevrimiçi bankacılıkta yüksek riskli işlemleri korumak için yaygın olarak kullanılan bir tasarım "
  "kalıbı, kullanıcının ezberlediği statik bir sırdan yalnızca birkaç karakteri, zaman tabanlı bir "
  "tek kullanımlık koddan (TOTP) alınan birkaç haneyle aynı cevapta birleştirmektir. Bu çalışmanın "
  "konusu olan DCAS bu kalıbın bir örneğidir: sunucu her yüksek riskli işlemde rastgele bir "
  "challenge kuralı üretir, kural kullanıcıya HTTP yanıtında değil e-posta ile bant dışı iletilir ve "
  "kullanıcı, işlem güvenlik kelimesi (TSW) adı verilen statik sırrından m karakter ile TOTP "
  "kodundan 6 − m haneyi zihninde birleştirip tek bir cevap gönderir. Şemanın güvenlik iddiası tek "
  "bir yapısal özelliğe dayanır: HTTPS kanalını ele geçirmiş ama posta kutusuna erişemeyen bir "
  "saldırgan, hangi karakterlerin istendiğini bilemez.")

p("Bu iddianın ne kadarı, çalışan bir gerçeklenmede ayakta kalır? Sorunun analitik cevabı ile "
  "ölçülen cevabı arasında, ölçmeden önce görülemeyen farklar bulduk. Şemanın analitik tanımı "
  "challenge uzayının büyüklüğünü 140 olarak verirken sevk edilen konfigürasyonda gerçeklenen değer "
  "24'tür [design_space.csv, PREFIX_SUFFIX/6/agg satırı]. \"Dinamik sorgu\" fikrinin — yani her "
  "işlemde farklı karakterlerin istenmesinin — entropi katkısı tam olarak 3.00 bittir "
  "[fig2_entropy_budget.png, alt çubuğun ayrışımı]. Savunma tarafında ise şemanın taşıdığı deneme "
  "kilitlemesi, bu şemanın en doğal saldırganına karşı yapısal olarak devreye giremiyor; çünkü o "
  "saldırgan hiç cevap göndermiyor.")

p("Bu nedenle şemayı tartışmak yerine ölçtük. Gerçeklenmiş prototipe ayrı bir koşum takımı bağlayıp "
  "dört saldırı türünü ve üç savunma mekanizmasını üç farklı teslim ortamında çalıştırdık. "
  "Çalışmanın ayrıştırıcı yanı ölçülen sayılar değil, sayıların hangi sırayla üretildiğidir: her "
  "öngörü, ilgili gözlem var olmadan önce yazıldı ve kayda geçirildi; sonra koşuldu; sonra "
  "karşılaştırıldı. Bu disiplinin bir bedeli vardır ve ödenmiştir: dört ön-kayıtlı model tutmadı ve "
  "dördü de burada raporlanmaktadır.")

p("Katkılar. Bu makale bir şema önermiyor; bir şemayı ölçüyor. Altı katkı iddiası taşıyoruz:")

bullet("K1 — Kısmi statik bir sırrın zaman-değişken bir TOTP ile kompozisyonunda, saldırganın sırrın "
       "erişilebilir pozisyon kümesini kurtarması için gereken beklenen gözlem sayısı E[k], canlı bir "
       "gerçeklenmede, savunma mekanizmaları kapalıyken ölçülmüştür.")
bullet("K2 — Issuance muhasebesi, deneme kilitlemesinden ayrı bir kontroldür. Shopping saldırganı hiç "
       "cevap göndermediği için kilitleme yapısal olarak devreye giremez. Kilit λ = 3'te sabitken "
       "issuance bütçesi B tek başına sonucu belirliyor: B = 1'de 0.0392, B = 10'da 0.3507 "
       "[b_sweep.csv, B=1 ve B=10].")
bullet("K3 — Saldırganın tazelik penceresinde elde ettiği örnekleme sayısı teslim gecikmesinden "
       "türetilemez ve koşumlar arası 2.26 kat oynar [deviations.md R8, ikinci çalışma noktası]. "
       "Ölçülen sayıdan başarı oranı öngörmek de yetersizdir. Öngörücü bir model önermiyoruz.")
bullet("K4 — Prefix/suffix segment politikasında L > 2·m_max olan TSW karakterleri hiçbir challenge'da "
       "istenmez: sıfır güvenlik katkısı, tam kullanılabilirlik maliyeti. Maliyetin büyüklüğü "
       "ölçülmemiştir.")
bullet("K5 — Sır rotasyon periyodunun uygulanabilirliği segment politikasına bağlıdır: saldırgan "
       "başarısını %10'un altında tutan en büyük periyot prefix/suffix altında r = 2, contiguous ve "
       "arbitrary altında (L = 10) r = 5'tir [m2_viability.csv, ilgili politika satırları]. Kullanıcı "
       "açısından kabul edilebilirlik ölçülmemiştir.")
bullet("K6 — Öngörüler gözlemlerden önce kaydedildi. Dört ön-kayıtlı model tutmadı; dördü de nedeni "
       "tespit edilerek raporlanıyor. Sonuncusu yöntemin gerektirmediği gönüllü bir tekrar koşumunda "
       "bulundu ve kendi iddiamızı zayıflattı.")

p("Makalenin yapısı. §2 ilgili çalışmaları aile aile konumlandırır ve her katkı için farkı tek "
  "cümlede yazar. §3 şemayı ve tehdit modelini verir. §4 formal modeli, saldırgan ve saldırı "
  "tanımlarını, savunmaları ve ölçüm düzeneğini kurar. §5 tasarım uzayının analitik sonuçlarını, §6 "
  "ampirik sonuçları verir. §7 tasarım uzayı çıkarımlarını, §8 tartışmayı, §9 sınırlamaları toplar; "
  "§10 sonuçtur. Ek A ön-kayıt zinciri ile sapma kaydını, Ek B tam kalibrasyon tablosunu taşır.")

# ================================================================ §2
sec("§2 İlgili çalışmalar")
h1("2. İlgili çalışmalar")

p("İlgili literatürü on iki aileye ayırdık; her aile bu makalenin bir veya birkaç katkısına "
  "dokunuyor. Öncelik kontrolünü önce atıf grafiği üzerinden, sonra aile içi anahtar kelime "
  "taramasıyla iki aşamada yaptık ve verdictleri başlıktan ya da özetten değil tam metinden "
  "çıkardık. Şu uyarıyı baştan koyuyoruz: bu bir kanıt-yokluğu taramasıdır; \"bulamadık\", \"kimse "
  "yapmamış\" demek değildir.")

h2("2.1 Kısmi kimlik bilgisi ve insan-hesaplanabilir kimlik doğrulama")

p("Statik bir sırrın yalnızca birkaç pozisyonunun sorulması, çevrimiçi bankacılıkta uzun süreli bir "
  "pratiktir ve güvenlik analizi de eskidir. Aspinall ve Just (2013) kısmi parola gerçeklenmelerini "
  "banka banka inceleyip \"kayıt saldırısı\"nı tanımlar: birden fazla oturum kaydedildikçe "
  "saldırganın cevaplayabildiği challenge sayısı artar ve pozisyonların öğrenilme hızını veren bir "
  "rekürans kurulur. Just ve Aspinall (2012) aynı ailede çift kimlik bilgisinin kısmi sorgulanmasını, "
  "yani TSW+TOTP kompozisyonunun doğrudan atasını inceler. Mourouzis ve diğerleri (2016) challenge "
  "uzayını iadeli ve iadesiz olarak açıkça sayar; Sheil ve Malone (2022) aynı çerçeveyi kısmi PIN "
  "tahminine taşır. İnsan-hesaplanabilir kimlik doğrulama protokollerinin kanonik teorik "
  "formülasyonu Hopper ve Blum (2001), zayıflıkları Golle ve Wagner (2007) ile Asghar ve diğerleri "
  "(2015), sızıntı-dirençli giriş ailesi ise Yan ve diğerleri (2014) ve bu ailenin 2026'daki halkası "
  "olan Ahvanooey ve diğerleri (2026) tarafından verilmiştir.")

p("K1'in farkı. E[k]'nin kendisi Aspinall ve Just'un reküransına uymaktadır; ölçüm, on üç yıl önce "
  "analitik olarak verilmiş bir sonucu tekrar etmektedir. Bizim eklediğimiz iki şey vardır: kısmi "
  "statik sırrın zaman-değişken bir TOTP ile kompozisyonu — yani her oturumda cevabın bir kısmının "
  "zaten taze olması — ve E[k]'nin analitik değil, canlı bir gerçeklenmede, savunma mekanizmaları "
  "kapalıyken ölçülmesi. Modelin veremeyeceği, yalnızca çalışan sistemden çıkan bulgu ise rotasyon "
  "düzeltmesidir (§6.2): saldırganın kendi başarılı kimlik doğrulaması da bir rotasyon slotu "
  "tüketir, dolayısıyla etkin bütçe r değil r − 1'dir.")

h2("2.2 OTP sertleştirme ve bant dışı kanal")

p("Yakalanan bir OTP'yi kullanılamaz kılma hedefi, bu makalenin doğrudan rakip ailesidir. Ding ve "
  "Wang (2025) HTOTP ile bal-küpü tabanlı bir TOTP sertleştirmesi önerir; aynı grubun takip "
  "çalışması Ding, Duan ve Wang (2026) HP-OTP ile sertleştirilmiş parola tabanlı bir OTP şeması "
  "verir. İki çalışma birlikte konumlandırılmalıdır: karşılaştırma tablosuna HTOTP tek başına "
  "konursa, aynı grubun bir yıl sonraki devamı eksik kalır ve hakem ikisini birden getirir. Her "
  "ikisi de bizimkiyle aynı hedefe farklı bir mekanizmayla gider — şema tasarımı ile, ölçüm ile "
  "değil — ve hiçbirinde issuance oranı bir parametre olarak yer almaz. Bant dışı kanalın kendi "
  "güvenliği ise Reaves ve diğerleri (2016) ile Lee ve diğerleri (2020) tarafından ölçülmüştür.")

h2("2.3 Uyarlamalı sorgu seçimi, ön-oynama ve hız sınırlama")

p("K2'nin ilkesi yayınlanmıştır. Bond ve diğerleri (2014), EMV'nin \"öngörülemez sayı\"sı saldırganca "
  "öngörülebilir veya kontrol edilebilir hâle geldiğinde tazelik varsayımının çöktüğünü gösterir; "
  "yapı bizimkiyle birebir aynıdır. Aynı ailede Berkman ve Ostrovsky (2007) ile Focardi ve Luccio "
  "(2011), saldırganın kendi seçtiği sorguları bir oracle'a gönderip sırrı azar azar öğrendiği "
  "durumu resmîleştirir; Focardi ve Luccio bunu bir Mastermind oyunu olarak kurup minimum sorgu "
  "sayısını verir. Standart savunma tarafı — deneme sayarak kurulan kilitleme — Alsaleh ve "
  "diğerleri (2011) tarafından verilmiştir; Şahin ve Li (2021) ise politika seçiminin efektif sorgu "
  "uzayını sessizce küçültmesini niceliklendirir ve K4 için metodolojik şablondur.")

p("K2'nin farkı. Kısmi kimlik bilgisi ile OTP kompozisyonunda challenge talebi ücretsiz olduğu için "
  "başarı olasılığı 1/|Ω| değil geometriktir; ve doğru savunma deneme tarafı kilitleme değil, "
  "issuance tarafı bütçe muhasebesidir. Bu ayrımı yapan bir çalışma bulamadık. Aspinall ve Just'un "
  "tam metni eşiğine gelmiştir — bazı bankaların yeniden denemede challenge'ı değiştirdiğini gözler "
  "ve hız sınırının deneme üzerinde olduğunu not eder — ama saldırganın kasten yeni challenge talep "
  "ederek elverişli olanı avlamasını modellemez.")

h2("2.4 Teslim gecikmesi, mesafe sınırlama ve zamanlama")

p("\"Gecikme bir güvenlik parametresidir\" cümlesi 1993'ten beri yayınlanmıştır: Brands ve Chaum "
  "(1993) challenge-response turunun gecikmesini doğrudan güvenlik parametresi yapan protokol "
  "ailesini kurar; Hancke ve Kuhn (2005), Clulow ve diğerleri (2006) ve bankacılık kartlarında "
  "Drimer ve Murdoch (2007) bunu sürdürür. Ters yönde, Čagalj ve diğerleri (2014) bilişsel doğrulama "
  "şemalarında zamanlamanın bir sızıntı olduğunu gösterir. K3 bu aileye atıf vermeden sunulursa "
  "reddedilir.")

p("K3'ün farkı. Mesafe sınırlama gecikmeyi mesafe için kullanır; biz bant dışı teslim gecikmesini "
  "deneme sayısının üst sınırı için kullanıyoruz. İkinci yarısı daha önemlidir: bu parametrenin "
  "üretim benzeri ortamlarda sessizce sıfıra düştüğünü ve — bu makalenin bulgusu olarak — aynı "
  "makinede koşumlar arası 2.26 kat oynadığını gösteriyoruz.")

h2("2.5 FIDO2, passkey ve ortadaki-saldırgan")

p("\"Passkey'e geçiliyor, OTP altyapısına yama gereksiz\" itirazı bu makalenin en olası hakem "
  "itirazıdır ve cevabı ölçülmüştür. Jannett ve diğerleri (2026) 872 passkey-etkin siteyi ölçüp 103 "
  "sitede saldırı testi yapar ve 53 sitenin en az bir yüksek-CVSS saldırıya açık olduğunu bulur. "
  "Bunun üstüne, kanal bağlamanın kendisi de koşulsuz değildir: Ulqinaku ve diğerleri (2021) sosyal "
  "mühendislikle indirgeme saldırılarını, Catalano ve diğerleri (2025) tarayıcı-içinde-adam ile "
  "FIDO2/CTAP2/WebAuthn'un yenilmesini gösterir; Bindel ve diğerleri (2023) FIDO2'nin kanıtlanabilir "
  "güvenlik sınırlarını verir; Lyastani ve diğerleri (2023) iki faktörlü kullanıcı yolculuklarının "
  "tutarsızlığını ölçer; Matzen ve diğerleri (2025) benimseme engellerini derler. Tam senkron "
  "ortadaki-saldırgan sınıfının vahşi doğada yaygın ve ticarileşmiş olduğu Kondracki ve diğerleri "
  "(2021) tarafından ölçülmüş, iki faktörlü doğrulamayı atlatması Kikuchi (2025) tarafından "
  "değerlendirilmiştir.")

h2("2.6 Risk tabanlı kimlik doğrulama ve işlem doğrulama")

p("Üretimde challenge'ın ne zaman isteneceğini belirleyen katman risk tabanlı kimlik doğrulamadır; "
  "Wiefling ve diğerleri (2019, 2022) ile Makowski ve Pöhn (2023) bunu sahada ölçer. Çevrimiçi "
  "bankacılıkta işlem doğrulama yöntemlerinin karşılaştırmalı değerlendirmesi Kiljan ve diğerleri "
  "(2016a, 2016b), kart okuyucuların tasarım hataları ise Drimer ve diğerleri (2009) tarafından "
  "verilmiştir.")

h2("2.7 Sır rotasyonu")

p("Rotasyon olgun bir literatürdür. Zhang ve diğerleri (2010) zorunlu rotasyonun saldırgana karşı "
  "gerçek kazancını ampirik ölçer ve kazancın küçük olduğunu bulur; Chiasson ve van Oorschot (2015) "
  "avantajı analitik olarak niceliklendirir; Habib ve diğerleri (2018) rotasyon altındaki kullanıcı "
  "davranışını inceler; Krause ve diğerleri (2026) üst sıralamadaki 111 sitenin parola güncelleme "
  "sürecini ilk kez sistematik olarak analiz eder ve rotasyonun sahada ne kadar uygulanabilir "
  "olduğunun dağıtım tarafı zeminini kurar.")

p("K5'in farkı. Bu çalışmaların tamamı tam parola için ve kullanıcı dönüşüm kalıpları üzerinden "
  "yürür. Bizim sorumuz farklıdır: rotasyon, pozisyonel kısmi ifşa hızını geçebiliyor mu? Bulgumuz, "
  "rotasyonun yararının kullanıcı seçim kalıplarına değil, hangi pozisyonların erişilebilir olduğunu "
  "belirleyen segment politikasına bağlı olmasıdır — yani K4 ile aynı mekanizma rotasyon "
  "fizibilitesini de belirler. Bu bağlantıyı kuran bir çalışma bulamadık.")

h2("2.8 Ölçüm metodolojisi ve ön-kayıt")

p("Güvenlikte yanlışlanabilirlik ve ön-kayıt eksikliği Herley ve van Oorschot (2017) tarafından "
  "açıkça eleştirilmiştir; ön-kayıt pratiğinin kendisi Nosek ve diğerleri (2018) ile yerleşmiştir; "
  "tekrarlanabilirlik ve artifact değerlendirmesinin güvenlik konferanslarındaki on bir yıllık seyri "
  "Olszewski ve diğerleri (2025) tarafından taranmıştır. Ampirik parola verisinden çıkarım yapmanın "
  "istatistiksel geçerlilik koşulları Blocki ve Liu (2023) tarafından verilmiştir ve bizim uyum "
  "ölçütümüzün en yakın akrabasıdır. Karşılaştırmalı değerlendirme çerçevesi olarak Bonneau ve "
  "diğerleri (2012) ile Bonneau (2012) kullanılmıştır.")

p("K6'nın farkı ve sınırları. \"Güvenlikte ilk kez ön-kayıt yaptık\" savunulabilir bir cümle değildir "
  "ve onu kurmuyoruz. Kurduğumuz cümle şudur: yerleşik bir açık-bilim pratiğini, güvenlik ölçümünün "
  "nadiren yaptığı biçimde uyguladık — kayıt sırası kanıt olacak şekilde, 178 ön-kayıtlı hücrenin "
  "tamamının hesabı verilerek ve her post-hoc model değişikliği belgelenerek. Bu katkının aramaya en "
  "dirençli katkı olduğunu da belirtmek gerekir: ön-kayıt bir yöntem bölümünde geçer, başlıkta veya "
  "özette değil, dolayısıyla başlık taraması onu bulamaz.")

# ================================================================ §3
sec("§3 Şema ve tehdit modeli")
h1("3. DCAS şeması ve tehdit modeli")

h2("3.1 Şema")

p("DCAS, zaman tabanlı tek kullanımlık bir kod (TOTP) ile kullanıcının kendi seçtiği statik bir gizli "
  "kelimeyi (TSW) tek bir cevapta birleştiren çok faktörlü bir kimlik doğrulama şemasıdır. Yüksek "
  "riskli bir işlem — ölçtüğümüz gerçeklenmede para transferi — başlatıldığında sunucu rastgele bir "
  "challenge kuralı Q üretir. Q, TSW'den m karakterlik bir segment ile TOTP kodundan 6 − m hanelik "
  "bir segment ister. Q kullanıcıya HTTP yanıtında değil, e-posta ile bant dışı iletilir; kullanıcı "
  "iki segmenti zihninde birleştirip elde ettiği cevap R'yi HTTPS üzerinden gönderir; sunucu R'yi "
  "doğrular ve üçüncü başarısız cevaptan sonra hesabı kilitler [fig1_protocol.png, adım 1-6].")

p("Şemanın güvenlik iddiası tek bir yapısal özelliğe dayanır: challenge bant dışı gider ve HTTP "
  "yanıtında hiçbir zaman geri dönmez [fig1_protocol.png, alt yazı]. Bu çalışma şemayı önermiyor; "
  "gerçeklenmiş bir prototipe karşı bu iddianın ne kadarının ayakta kaldığını ölçüyor.")

p("Ölçtüğümüz gerçeklenmede m ∈ {2, 3, 4}'tür [attack_results.csv, mValues sütunu = \"2-3-4\"]; sevk "
  "edilen segment politikası prefix/suffix, TSW uzunluğu L = 6'dır ve bu konfigürasyonda challenge "
  "uzayının büyüklüğü |Ω| = 24'tür [design_space.csv, PREFIX_SUFFIX/6/agg satırı]. Kilitleme eşiği "
  "paketteki bütün koşumlarda 3'te sabittir [b_sweep.csv, lockout sütunu, altı satırın tamamı]. Bir "
  "challenge kuralını formal olarak dörtlü ile yazıyoruz:")

eq("Q = (m, s_TSW, s_TOTP, o),   m ∈ M = {2, 3, 4},   o ∈ {TSW-önce, TOTP-önce}")

p("Burada s_TSW, TSW üzerindeki m karakterlik segmenti; s_TOTP, TOTP kodu üzerindeki 6 − m hanelik "
  "segmenti seçer; o ise iki segmentin birleştirilme sırasıdır. Kullanıcının cevabı")

eq("R = σ(TSW, TOTP_t, Q),   |R| = 6")

p("olarak tanımlanır: cevap her zaman altı karakterdir ve m değeri cevabın kendisinden okunamaz.")

figure(1, "fig1_protocol.pdf",
       "Şekil 1. DCAS protokol şeması. Challenge kuralı Q sunucuda üretilir (adım 2), e-posta ile "
       "bant dışı teslim edilir (adım 3, kesikli ok) ve HTTP yanıtında hiçbir zaman dönmez. Kullanıcı "
       "birleşik cevabı HTTPS üzerinden gönderir (adım 5); üç başarısız cevap hesabı kilitler "
       "(adım 6). Sevk edilen konfigürasyonda |Ω| = 24.")

h2("3.2 Tehdit modeli")

p("Üç saldırgan kolu tanımlıyoruz. Kollar gözlem yeteneğine göre sıralıdır; her kol bir öncekinin "
  "yeteneklerini kapsar.")

table(["Kol", "Yetenek", "Erişilen adımlar (Şekil 1)", "Pakette karşılığı"],
      [["A1 (kör)", "Yalnız HTTPS kanalı; challenge kuralını hiç görmez", "1, 5",
        "coverage.csv (A1 kolu); doğrudan koşulmadı, ölçülen p'den türetildi"],
       ["A2 (posta kutusu)", "A1 + posta kutusunu okuyabilir, teslim edilen Q'yu görür", "1, 3, 5",
        "local_relay.csv, rate_enforced_attack.csv, injected_delay_attack.csv, "
        "r8_second_point_attack.csv"],
       ["A3 (oracle)", "A2 + üretilen kuralı doğrudan sorgulayabilir", "1, 2, 3, 5",
        "attack_results.csv, b_sweep.csv"]],
      cap="Tablo 1. Tehdit modeli: saldırgan kolları ve Şekil 1'in hangi adımlarına eriştikleri.")

p("Bir ölçüm sınırını baştan koymak gerekiyor. A2 ve A3'ün \"kuralı oku\" bacağı gerçek bir IMAP "
  "çekmesi değil, deney oracle'ıdır [deviations.md S4]. Gerçek bir saldırganın okuma maliyeti en az "
  "bu HTTPS isteği kadardır — bir IMAP yoklamasının bir aralığı, bir bağlantısı ve bir çekmesi vardır "
  "— dolayısıyla bu paketin ölçtüğü bütün issuance bütçeleri gerçek bir A2 saldırganının bütçesinin "
  "üst sınırıdır ve gerçek bütçe daha küçüktür [deviations.md S4].")

p("Tam senkron ortadaki-saldırgan (AiTM) sınıfının nereye düştüğünü açıkça söylüyoruz. Yazılım "
  "tabanlı hiçbir şema bu sınıfa direnemez: saldırgan kullanıcıyı gerçek zamanlı olarak "
  "vekillendirdiğinde hem challenge hem cevap geçerli bir oturumun içinden geçer ve bant dışı kanalın "
  "gizliliği bir şey değiştirmez. Direnç, protokolün kendisinde değil, kanal bağlamada (FIDO2) veya "
  "işlem bağlamada (WYSIWYS) aranmak zorundadır. Bu sınıfın vahşi doğada yaygın ve ticarileşmiş "
  "olduğu ölçülmüştür (Kondracki vd., 2021); kanal bağlamanın da koşulsuz olmadığı gösterilmiştir "
  "(Ulqinaku vd., 2021; Catalano vd., 2025).")

# ================================================================ §4
sec("§4 Yöntem")
h1("4. Yöntem")

h2("4.1 Challenge uzayının formal modeli")

p("Segment politikası Π, bir uzunluk L ve bir segment boyu m verildiğinde hangi pozisyon kümelerinin "
  "seçilebileceğini belirler; S_Π(L, m) bu kümelerin ailesidir. Bir challenge kuralı, TSW tarafında "
  "S_Π(L, m)'den bir segment, TOTP tarafında S_Π(6, 6 − m)'den bir segment ve iki segmentin sırası "
  "olmak üzere üç bağımsız seçimden oluşur. Buradan challenge uzayının büyüklüğü:")

eq("|Ω_Π| = 2 · Σ_{m ∈ M} |S_Π(L, m)| · |S_Π(6, 6 − m)|")

p("Üç politikanın kapalı formları, |S_Π(L, m)| ifadesinin üç farklı hâlidir:")

eq("prefix/suffix:  |S_Π(L, m)| = 2   ⟹   |Ω| = 8 · |M| = 24")
eq("contiguous:     |S_Π(L, m)| = L − m + 1   ⟹   |Ω| = 2 · Σ_m (L − m + 1)(m + 1)")
eq("arbitrary:      |S_Π(L, m)| = C(L, m)   ⟹   |Ω| = 2 · Σ_m C(L, m) · C(6, m)")

p("Prefix/suffix altında segment ya kelimenin başından ya sonundan alınır, dolayısıyla her m ve her L "
  "için tam iki seçenek vardır; büyüklük L'ye hiç bağlı değildir. Üç formülün de gerçeklenmeyle "
  "uyuştuğunu iki noktada doğruladık: contiguous ve L = 6 için 30 + 32 + 30 = 92, arbitrary ve L = 6 "
  "için 1700 [design_space.csv, CONTIGUOUS/6/agg ve ARBITRARY/6/agg satırları]. Sevk edilen "
  "konfigürasyonda değer 24'tür [design_space.csv, PREFIX_SUFFIX/6/agg satırı].")

p("Politikalar iç içe geçmiştir: prefix/suffix'in ürettiği her segment contiguous'un, contiguous'un "
  "ürettiği her segment arbitrary'nin ürettikleri arasındadır. Dolayısıyla aynı L ve M için |Ω| "
  "monotondur ve sevk edilen politika bu zincirin en dar ucudur.")

h2("4.2 Saldırgan modellerinin formal tanımı")

p("Saldırganın bilgi kümesi, gördüğü mesajların kümesidir; üç kol bu küme üzerinden tanımlanır. A1 "
  "yalnızca istek ve yanıt çiftlerini görür; Q'yu hiçbir zaman görmediği için cevabını |Ω| kuralın "
  "tamamı üzerinde düzgün dağılımdan seçmek durumundadır. A2, Q'yu bant dışı kanaldan, teslim "
  "gerçekleştikten sonra görür; dolayısıyla Q'ya erişimi bir teslim gecikmesi kadar bekler ve bu "
  "gecikme A2'nin bütün sayılarının parametresidir. A3, Q'yu üretildiği anda, teslimi beklemeden "
  "sorgular; bu kol bir üst sınır kolu olarak tanımlanmıştır ve gerçek bir dağıtıma karşılık gelmesi "
  "amaçlanmamıştır. Üç kolun da HTTPS üzerinde cevap gönderme yeteneği aynıdır ve üçü de aynı "
  "kilitleme eşiğine tabidir.")

h2("4.3 Saldırı tanımları")

h3("4.3.1 Challenge shopping")

p("Shopping saldırganı, elverişli bir kural görene kadar hiç cevap göndermez. Algoritma: (i) yeni bir "
  "işlem başlat ve bir challenge iste; (ii) üretilen kuralı gözle (A2'de posta kutusundan, A3'te "
  "oracle'dan); (iii) kural, saldırganın cevaplayabildiği hedef kurala eşitse cevabı gönder ve dur, "
  "değilse (i)'e dön. Başarı koşulu, tazelik penceresi W bitmeden hedef kuralın bir kez çıkmasıdır. "
  "Her örnekleme aynı ve bağımsız 1/|Ω| olasılıkla eşleştiğinden, W içinde N örnekleme yapabilen bir "
  "saldırgan için")

eq("P = 1 − (1 − 1/|Ω|)^N,   N = ⌊W / T_round⌋,   W = 90 s")

p("olur; issuance bütçesi B ile sınırlandırıldığında üst sınır P ≤ 1 − (1 − 1/|Ω|)^B'ye düşer. "
  "W = 90 s, şemanın TOTP penceresidir [rate_enforced_windows.csv, window_seconds = 90.0]. Bu "
  "bağıntının N tarafı §6.5'te çürütülmektedir: T_round ölçülmeden hesaplanamıyor ve ölçüldüğünde de "
  "koşumlar arası oynuyor.")

h3("4.3.2 Collector")

p("Collector saldırganı cevap üretmez, gözler. Ardışık oturumlarda üretilen kuralların TSW tarafında "
  "hangi pozisyonları istediğini biriktirir ve erişilebilir pozisyon kümesinin tamamını görene kadar "
  "devam eder. Başarı değişkeni:")

eq("K = min{ k : ∪_{i ≤ k} pos_TSW(Q_i) ⊇ supp_Π }")

p("Burada supp_Π, §5.3'te tanımlanan destek kümesidir. K, sırrın tam kurtarılması değil, işlevsel ele "
  "geçirmedir: saldırgan desteği gördükten sonra herhangi bir gelecek challenge'ı cevaplayabilir, ama "
  "hiçbir zaman istenmeyen karakterleri öğrenmemiştir. E[K] kapalı formda verilmemiş, Monte Carlo ile "
  "hesaplanmıştır [m2_viability.csv, mc_trials = 100000].")

h3("4.3.3 Replay ve brute force")

p("Replay saldırganı, daha önce gözlemlenmiş bir cevabı yeniden gönderir; başarı koşulu, yeni "
  "challenge'ın eski cevabın uyduğu kurala eşit olmasıdır, dolayısıyla üst sınırı 1/|Ω|'dır. Brute "
  "force saldırganı taze bir kullanıcı üzerinde deneme başına üç sayısal tahmin yapar; kilitleme "
  "eşiği 3 olduğundan başarı olasılığı TOTP hanelerinin uzayına karşı ihmal edilebilir kalır. İkisi "
  "de kontrol hücresi gibi çalışır: modelin verdiği üst sınırların gerçeklenmede tutup tutmadığını "
  "gösterirler.")

h2("4.4 Savunma mekanizmaları")

p("Gerçeklenme üç savunmayı taşıyor; her biri bağımsız olarak açılıp kapatılabiliyor.")

bullet("M1 — issuance bütçesi B: bir işlem için verilebilecek challenge sayısı B ile sınırlanır. "
       "Bütçeyi aşan istek reddedilir; ölçülen eşik tam olarak B = 3'tür [attack_results.csv, "
       "m1_budget_enforcement, issuances_before_429 = 3, N = 1].")
bullet("M1′ — yeniden gönderim idempotansı: aynı işlem için tekrar istenen challenge yeni bir kural "
       "üretmez. On bir yeniden gönderim tek bir farklı kural verdi [attack_results.csv, "
       "m1p_resend_idempotent, distinct_rules_from_resend = 1, N = 11].")
bullet("M2 — TSW rotasyonu: r başarılı kullanımdan sonra TSW değiştirilir [attack_results.csv, "
       "collector_M2_ON_r* satırları].")

p("M1'in formali K2'nin çekirdeğidir. Kör bir saldırgan yalnızca kilitleme eşiği λ kadar cevap "
  "gönderebilir, dolayısıyla üst sınırı")

eq("P ≤ 1 − (1 − 1/|Ω|)^λ,   λ = 3")

p("ile verilir. Shopping saldırganı ise cevap göndermez; dolayısıyla λ devreye girmez ve bu üst sınır "
  "onun için bağlayıcı değildir. Onun için bağlayıcı kısıt issuance bütçesi B'dir. İki kontrol "
  "ortogonaldir: biri gönderilen cevapları, diğeri istenen challenge'ları sayar ve biri diğerinin "
  "yerine geçmez. §6.3'ün ampirik tasarımı tam olarak bu ayrımı izole eder: λ bütün hücrelerde 3'te "
  "sabit tutulur ve yalnızca B değiştirilir.")

p("M2'nin formali ise §6.2'de raporlanan birinci model düzeltmesinden gelir. Saldırganın kendi "
  "başarılı kimlik doğrulaması da başarılı bir DCAS tamamlanmasıdır ve bir rotasyon slotu tüketir; "
  "dolayısıyla etkin gözlem bütçesi r değil r − 1'dir:")

eq("P(rotasyondan önce kurtarma) = P(K ≤ r − 1)")

h2("4.5 Ölçüm düzeneği")

p("Koşum takımı, gerçeklenmiş prototipe HTTP üzerinden bağlanan ayrı bir süreçtir. Beş saldırgan "
  "modülü kullanıldı [attack_results.csv, attacker sütunu]: her denemede yeni bir işlem başlatarak "
  "taze kural toplayan shopping modülü, replay, brute force, collector ve M1′ idempotansını sınayan "
  "yeniden gönderim modülü. Koşum takımının kendisi iki kontrol hücresiyle doğrulanır. Pozitif "
  "kontrol 200 denemede 200 başarı verdi, yani 1.000 [attack_results.csv, control_positive; %95 GA "
  "0.981154-1.0]; yapısal olarak başarısız olması gereken negatif kontrol 200 denemede 0 başarı "
  "verdi, yani 0.000 [attack_results.csv, control_negative; %95 GA 0.0-0.018846].")

p("A2 kolunun bütün sayıları bir teslim gecikmesine bağlı olduğundan ortamın kendisi bir ölçüm "
  "parametresidir. Üç ortam kullanıldı. Birincisi loopback üzerinde çalışan bir SMTP alıcısıdır; "
  "ölçülen teslim gecikmesi medyanı 6 ms'dir [local_relay_latency.csv, p50_ms = 6, N = 100]. İkincisi "
  "gerçek bir kamu sağlayıcısıdır; ölçülen teslim gecikmesi medyanı 2.023 s, tur süresi medyanı "
  "2.223 s'dir [rate_enforced_windows.csv, geçerli 8 pencere]. Üçüncüsü yine loopback alıcısıdır, ama "
  "teslim gecikmesi sunucu tarafında 2131 ms olarak enjekte edilmiştir [injected_delay_windows.csv, "
  "injected_delay_ms = 2131]; bu bir ikamedir ve niteliği §6.5'te tartışılmaktadır. Bütün zamanlama "
  "ölçümleri 90 saniyelik gerçek duvar saati pencereleri üzerinde yapıldı.")

p("Her gözlenen oran için %95 Wilson güven aralığı hesaplanır; z = 1.959964. Bir hücre, ön-kayıtlı "
  "öngörü bu aralığın içinde kalıyorsa MATCH, kalmıyorsa MISMATCH sayılır:")

eq("ci_low − ε ≤ P_öngörülen ≤ ci_high + ε,   ε = 1e−9")

p("ε toleransı ön-kayıt anında yoktu; gözlem aşamasında eklendi ve bunu burada beyan ediyoruz. "
  "Gerekçesi aritmetiktir: başarı sayısı deneme sayısına eşitken Wilson üst sınırı matematiksel "
  "olarak tam 1.0'dır, ama kayan noktalı aritmetikte n'e bağlı olarak 1'in hemen altında "
  "değerlendirilebilir. 1e−9, raporlanan altı ondalıklı hassasiyetin yedi mertebe altındadır ve "
  "gerçek bir farkı maskeleyemez. Etkisi tek bir satırdadır ve o satır §6.3'te ayrıca işaretlenmiştir "
  "[deviations.md R1, etki tablosu]. Örneklem boyutları hücre ailesine göre değişir: issuance bütçe "
  "süpürmesinde hücre başına 10 000 deneme, collector hücrelerinde 500, teslim-hızı hücrelerinde 50 "
  "[b_sweep.csv, attack_results.csv, rate_enforced_attack.csv, N sütunları].")

h2("4.6 Ön-kayıt protokolü")

p("Her deney önce bir tahmin dosyası olarak yazıldı. Bu dosya, koşulacak her hücrenin "
  "konfigürasyonunu (kol, segment politikası, L, m, |Ω|, savunma modu), ölçülecek metriği ve o metrik "
  "için öngörülen değeri, öngörüyü üreten ifadeyle birlikte taşır. Dosya kayda geçirildikten sonra "
  "koşum başlatıldı ve gözlem ayrı bir kayıt olarak yazıldı. Ön-kayıt iddiasının kanıtı kayıt "
  "sırasıdır; kaydın sonradan yeniden yazılmamasını sağlayan mekanizmalar ve zincirin tam dökümü "
  "Ek A'dadır.")

p("Kaydın kendi sınırlarını burada da yazıyoruz, çünkü \"ön-kayıt\" kelimesi taşıyabildiğinden büyük "
  "bir iddia taşır. Faz 3 ve Faz 4 kayıtları, ilgili gözlemlerden önce uzak bir depoya gönderildi; "
  "sonraki bütün deneylerin kayıtları ise yalnızca yerel kayıt sırasıyla tarihlenmektedir (Ek A). "
  "Üçüncü taraf zaman damgası hiçbir kayıtta yoktur. Ayrıca bir hücreyi ön-kaydetmek onu koşmak "
  "değildir: Faz-3'ün 178 ön-kayıtlı hücresinin 18'i koşuldu, 1'i kısmen koşuldu, 159'u düşürüldü "
  "[coverage.csv, status sütunu, 178 satır].")

# ================================================================ §5
sec("§5 Analitik model")
h1("5. Analitik model")

h2("5.1 Tasarım uzayı ızgarası")

p("Sunucu, açılışta 36 satırlık bir tasarım uzayı tablosu üretir: her (politika, L, m) üçlüsü için "
  "|Ω|, erişilebilir pozisyon kümesinin büyüklüğü, ölü karakter sayısı, TSW desteğini kurtarmak için "
  "gereken beklenen gözlem sayısı ve cevabın entropisi [design_space.csv, 36 satır]. Bu tablo bir "
  "ölçüm değil, çalışan gerçeklenme üzerinde yapılan bir aritmetiktir; el ile yazılmamış, uygulamanın "
  "kendisi tarafından üretilmiştir. Politikaların iç içeliği tabloda doğrudan görülür: L = 6'da |Ω| "
  "prefix/suffix için 24, contiguous için 92, arbitrary için 1700'dür [design_space.csv, agg "
  "satırları].")

h2("5.2 Entropi ayrıştırması")

p("Sevk edilen konfigürasyonda challenge entropisi tam olarak ayrıştırılabilir. Segment seçimi her m "
  "değeri için 8 kural verir (TSW tarafında 2, TOTP tarafında 2, sıra için 2), m ise üç değerden "
  "birini alır:")

eq("log₂|Ω| = log₂|M| + log₂(2 · 2 · 2) = 1.585 + 3.000 = 4.585 bit")

p("Bu ayrıştırma, şemanın merkezî fikrinin ne kadar getirdiğini tek bir sayıya indirger: \"dinamik "
  "sorgu\" mekanizmasının — yani her işlemde farklı karakterlerin istenmesinin — katkısı tam olarak "
  "3.00 bittir. Kalan 1.58 bit, istenen karakter sayısının da rastgelelenmesinden gelir "
  "[fig2_entropy_budget.png, alt çubuğun ayrışımı]. Bütün mekanizma dört buçuk bitlik bir belirsizlik "
  "üretmektedir.")

p("Cevabın kendi entropisi ile challenge'ın entropisini ayırmak gerekir. Cevabın üst sınırı")

eq("H(m) = m · log₂|Σ_TSW| + (6 − m) · log₂(10)")

p("ile verilir ve bunu bir üst sınır olarak etiketliyoruz: kullanıcının seçtiği TSW'nin düzgün "
  "dağılmadığı, dolayısıyla gerçek entropinin bu değerin altında olduğu bilinmektedir (Bonneau, "
  "2012). Gerçeklenmede |Σ_TSW| = 62 alfanümerik karakterdir ve tablodaki değerler m = 2, 3, 4 için "
  "sırasıyla 25.20, 27.83 ve 30.46 bittir [design_space.csv, hBits sütunu].")

p("Şemanın analitik tanımı challenge uzayını 140 olarak verir; 140, ikilik tabanda 7.13 bittir "
  "[fig2_entropy_budget.png, üst çubuk]. Bu değer gerçeklenen sistemin sevk edilen konfigürasyonuna "
  "karşılık gelmez: 140, contiguous politikada ve L = 8'de elde edilen değerdir; gerçeklenen "
  "tasarımda contiguous ve L = 6 için kapasite 92'dir [design_space.csv, CONTIGUOUS/8/agg ve "
  "CONTIGUOUS/6/agg satırları].")

table(["Neye karşılık geliyor", "Politika, L", "|Ω|", "bit"],
      [["Analitik tanımın iddia ettiği", "contiguous, L = 8", "140", "7.13"],
       ["Gerçeklenen tasarım, m ∈ {2,3,4}", "contiguous, L = 6", "92", "6.52"],
       ["Sevk edilen konfigürasyon", "prefix/suffix, L = 6", "24", "4.58"]],
      cap="Tablo 2. Challenge entropi bütçesi. Üç satır aynı konfigürasyonun aşamaları DEĞİLDİR; "
          "politika ve L birlikte değişmektedir.",
      src="Kaynak: design_space.csv (omega sütunu, agg satırları); bit değerleri "
          "fig2_entropy_budget.png. Tabloyu bir bozulma merdiveni gibi okumamak gerekir: 140 → 92 "
          "farkı bir L farkıdır (8 → 6), 92 → 24 farkı bir politika farkıdır (contiguous → "
          "prefix/suffix). Aradaki toplam fark tek başına analitik iddiaya yüklenemez.")

figure(2, "fig2_entropy_budget.pdf",
       "Şekil 2. Challenge entropi bütçesi. İddia edilen 140 (7.13 bit), gerçeklenen tasarım 92 "
       "(6.52 bit) ve sevk edilen konfigürasyon 24 (4.58 bit). Alt çubuk sevk edilen 4.58 biti "
       "kaynaklarına ayırır: segment seçimi 3.00 bit, m rastgelelemesi 1.58 bit.")

h2("5.3 Destek kümesi ve ölü karakterler")

p("Bir politikanın bir TSW uzunluğunda erişebildiği pozisyonların birleşimi, o konfigürasyonun destek "
  "kümesidir:")

eq("supp_Π(L, M) = ∪_{m ∈ M} ∪_{s ∈ S_Π(L, m)} pos(s)")

p("Prefix/suffix altında segment yalnızca baştan veya sondan alındığı için destek kümesi kelimenin "
  "iki ucundan m_max karakterden ibarettir: supp = {1 … m_max} ∪ {L − m_max + 1 … L}. Bu iki ucun "
  "örtüşmediği her L'de ortada hiçbir kuralın erişemediği karakterler kalır:")

eq("dead(L, M) = L − |supp| = max(0, L − 2·m_max);   diğer politikalarda 0")

p("Gerçeklenmede m_max = 4'tür, dolayısıyla kural L > 8 için işler. Paketteki değerler bunu doğrular: "
  "prefix/suffix L = 10'da 2 ölü karakter, contiguous L = 10 ve arbitrary L = 10'da sıfır "
  "[design_space.csv, agg satırları, deadChars sütunu]. Kural politikaya koşulludur ve bu koşulluluk "
  "K4'ün ve K5'in ortak mekanizmasıdır.")

p("Aynı yapının ikinci görünümü, uzun TSW'lerin prefix/suffix altında hiçbir şey kazandırmamasıdır: "
  "L = 8 ve L = 10 aynı |Ω| = 24 ve aynı E[k] = 8.99 değerlerini verir [design_space.csv, "
  "PREFIX_SUFFIX/8/agg ve /10/agg satırları]. Şekil 3(a)'da bu iki nokta üst üste düşmektedir.")

h2("5.4 Sır kurtarma")

p("§4.3.2'de tanımlanan K, saldırganın destek kümesini görene kadar gözlemesi gereken oturum "
  "sayısıdır ve tasarım uzayının ikinci güvenlik eksenidir. Beklenen değeri politikaya ve L'ye göre "
  "değişir: prefix/suffix L = 6'da 3.50, contiguous L = 6'da 5.81, arbitrary L = 6'da 4.20; L = 10'a "
  "çıkıldığında contiguous 12.58 ve arbitrary 8.94 verirken prefix/suffix 8.99'da kalır "
  "[design_space.csv, ekFunctional sütunu, agg satırları]. Arbitrary'nin contiguous'un altında "
  "kalması ilk bakışta şaşırtıcıdır ve mekaniktir: arbitrary politikasında bir kural pozisyonları "
  "bitişik olma zorunluluğu olmadan seçtiği için aynı sayıda gözlemde daha fazla farklı pozisyon "
  "örtülür.")

figure(3, "fig3_design_space.pdf",
       "Şekil 3. Tasarım uzayı. (a) İki güvenlik ekseninde konfigürasyonlar: yatayda challenge uzayı "
       "|Ω| (büyük = shopping'e daha dayanıklı), dikeyde TSW desteğini kurtarmak için gereken gözlem "
       "sayısı E[k] (büyük = sırrın ömrü daha uzun). Sevk edilen konfigürasyon (kesikli daire) her iki "
       "eksende de en kötü noktadadır. Prefix/suffix serisinde L = 8 ve L = 10 aynı noktaya "
       "düşmektedir. (b) Erişilebilir TSW pozisyonlarının haritası: prefix/suffix L = 10'da iki "
       "pozisyon hiçbir challenge'da istenmez; contiguous ve arbitrary altında bütün pozisyonlar "
       "erişilebilirdir.")
