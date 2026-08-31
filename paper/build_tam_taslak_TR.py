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
    base = CURRENT[0]
    CURRENT[0] = base + " |tablo"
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
    CURRENT[0] = base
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
  "ölçülen cevabı arasında, ölçmeden önce görülemeyen farklar bulduk. Şemanın özgün analizi "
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

bullet("K1 — Kısmi statik bir sırrın erişilebilir pozisyon kümesini kurtarmak için gereken beklenen "
       "gözlem sayısı E[k], canlı bir gerçeklenmede, savunma mekanizmaları kapalıyken ölçülmüştür. "
       "Aspinall ve Just (2013) bu sürecin analitik rekürsiyonunu vermişti; buradaki katkı ölçümdür.")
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
  "analitik olarak verilmiş bir sonucu tekrar etmektedir. Eklediğimiz tek şey, E[k]'nin analitik "
  "değil, canlı bir gerçeklenmede, savunma mekanizmaları kapalıyken ölçülmesidir. Cevabın bir "
  "kısmının TOTP'den gelmesini K1'in farkı olarak sunmuyoruz ve nedenini açıkça yazıyoruz: sır "
  "kurtarma dinamiği yalnızca TSW pozisyonlarının ardışık challenge'lar tarafından kapsanmasına "
  "bağlıdır (§4.3.2, §5.4), TOTP tarafı bu modele hiçbir yerde girmez, dolayısıyla TOTP'yi modelden "
  "çıkarmak buradaki tek bir sayıyı bile değiştirmez. Modelin veremeyeceği, yalnızca çalışan "
  "sistemden çıkan bulgu ise rotasyon "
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
  "bağıntının N tarafı §6.3'te çürütülmektedir: T_round ölçülmeden hesaplanamıyor ve ölçüldüğünde de "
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
  "yerine geçmez. §6.5'in ampirik tasarımı tam olarak bu ayrımı izole eder: λ bütün hücrelerde 3'te "
  "sabit tutulur ve yalnızca B değiştirilir.")

p("M2'nin formali ise §6.2'de raporlanan birinci model düzeltmesinden gelir. Saldırganın kendi "
  "başarılı kimlik doğrulaması da başarılı bir DCAS tamamlanmasıdır ve bir rotasyon slotu tüketir; "
  "dolayısıyla etkin gözlem bütçesi r değil r − 1'dir:")

eq("P(rotasyondan önce kurtarma) = P(K ≤ r − 1)")

h2("4.5 Ölçüm düzeneği")

p("Koşum takımı, gerçeklenmiş prototipe HTTP üzerinden bağlanan ayrı bir süreçtir. Beş saldırgan "
  "modülü kullanıldı [attack_results.csv, attacker sütunu]: her denemede yeni bir işlem başlatarak "
  "taze kural toplayan shopping modülü, replay, brute force, collector ve M1′ idempotansını sınayan "
  "yeniden gönderim modülü. Koşum takımının kendisi iki kontrol hücresiyle sınanır. Pozitif "
  "kontrol 200 denemede 200 başarı verdi, yani 1.000 [attack_results.csv, control_positive; %95 GA "
  "0.981154-1.0]; yapısal olarak başarısız olması gereken negatif kontrol 200 denemede 0 başarı "
  "verdi, yani 0.000 [attack_results.csv, control_negative; %95 GA 0.0-0.018846].")

p("A2 kolunun bütün sayıları bir teslim gecikmesine bağlı olduğundan ortamın kendisi bir ölçüm "
  "parametresidir. Üç ortam kullanıldı. Birincisi loopback üzerinde çalışan bir SMTP alıcısıdır; "
  "ölçülen teslim gecikmesi medyanı 6 ms'dir [local_relay_latency.csv, p50_ms = 6, N = 100]. İkincisi "
  "gerçek bir kamu sağlayıcısıdır; ölçülen teslim gecikmesi medyanı 2.023 s, tur süresi medyanı "
  "2.223 s'dir [rate_enforced_windows.csv, geçerli 8 pencere]. Üçüncüsü yine loopback alıcısıdır, ama "
  "teslim gecikmesi sunucu tarafında 2131 ms olarak enjekte edilmiştir [injected_delay_windows.csv, "
  "injected_delay_ms = 2131]; bu bir ikamedir ve niteliği §6.3'te tartışılmaktadır. Bütün zamanlama "
  "ölçümleri 90 saniyelik gerçek duvar saati pencereleri üzerinde yapıldı.")

p("Her gözlenen oran için %95 Wilson güven aralığı hesaplanır; z = 1.959964. Bir hücre, ön-kayıtlı "
  "öngörü bu aralığın içinde kalıyorsa MATCH, kalmıyorsa MISMATCH sayılır:")

eq("ci_low − ε ≤ P_öngörülen ≤ ci_high + ε,   ε = 1e−9")

p("ε toleransı ön-kayıt anında yoktu; gözlem aşamasında eklendi ve bunu burada beyan ediyoruz. "
  "Gerekçesi aritmetiktir: başarı sayısı deneme sayısına eşitken Wilson üst sınırı matematiksel "
  "olarak tam 1.0'dır, ama kayan noktalı aritmetikte n'e bağlı olarak 1'in hemen altında "
  "değerlendirilebilir. 1e−9, raporlanan altı ondalıklı hassasiyetin yedi mertebe altındadır ve "
  "gerçek bir farkı maskeleyemez. Etkisi tek bir satırdadır ve o satır §6.5'te ayrıca işaretlenmiştir "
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
  "bir iddia taşır. Faz 3 ve Faz 4'te her ön-kayıt, kendi gözlem kaydı var olmadan önce uzak "
  "depoya ulaştı; bu iki grubun sırası üçüncü tarafça doğrulanabilir. Faz 7'deki bütün deneyler "
  "(Deney A, B ve C ile D2 ve R8 koşumları) koşum anında yalnızca yereldi ve tek bir gönderimle, "
  "son kayıttan on yedi gün sonra uzak depoya ulaştı; onların sırası yerel zaman damgalarına ve "
  "kayıt grafiğinin iç tutarlılığına dayanır (Ek A). Üçüncü taraf zaman damgası hiçbir kayıtta "
  "yoktur. Ayrıca bir hücreyi ön-kaydetmek onu koşmak "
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

p("Şemanın özgün analizi challenge uzayını 140 olarak verir; 140, ikilik tabanda 7.13 bittir "
  "[fig2_entropy_budget.png, üst çubuk, \"claimed (original analysis)\" etiketli]. Bu değer "
  "gerçeklenen sistemin sevk edilen konfigürasyonuna "
  "karşılık gelmez: 140, contiguous politikada ve L = 8'de elde edilen değerdir; gerçeklenen "
  "tasarımda contiguous ve L = 6 için kapasite 92'dir [design_space.csv, CONTIGUOUS/8/agg ve "
  "CONTIGUOUS/6/agg satırları].")

table(["Neye karşılık geliyor", "Politika, L", "|Ω|", "bit"],
      [["Özgün analizin iddia ettiği", "contiguous, L = 8", "140", "7.13"],
       ["Gerçeklenen tasarım, m ∈ {2,3,4}", "contiguous, L = 6", "92", "6.52"],
       ["Sevk edilen konfigürasyon", "prefix/suffix, L = 6", "24", "4.58"]],
      cap="Tablo 2. Challenge entropi bütçesi. Üç satır aynı konfigürasyonun aşamaları DEĞİLDİR; "
          "politika ve L birlikte değişmektedir.",
      src="Kaynak: design_space.csv (omega sütunu, agg satırları); bit değerleri "
          "fig2_entropy_budget.png. Tabloyu bir bozulma merdiveni gibi okumamak gerekir: 140 → 92 "
          "farkı bir L farkıdır (8 → 6), 92 → 24 farkı bir politika farkıdır (contiguous → "
          "prefix/suffix). Aradaki toplam fark tek başına özgün analize yüklenemez.")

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

p("Bu modelin kapsamını burada açıkça sınırlıyoruz, çünkü K1 tam olarak bu büyüklüğün ölçümüdür. "
  "K'nin dağılımı yalnızca kuralların TSW tarafında hangi pozisyonları istediğine — yani politikaya, "
  "L'ye ve M'ye — bağlıdır; şemanın cevabında bulunan TOTP payı ne K'nin tanımında (§4.3.2) ne de "
  "destek kümesinin tanımında (§5.3) geçer. Dolayısıyla TOTP tarafını modelden tümüyle çıkarmak bu bölümdeki "
  "değerlerin hiçbirini değiştirmez ve \"kısmi sırrın TOTP ile birlikte kullanılması\" bu makalede "
  "K1'in bir farkı olarak öne sürülmemektedir; K1'in farkı, aynı büyüklüğün analitik değil canlı bir "
  "gerçeklenmede ölçülmesidir (§2.1).")

figure(3, "fig3_design_space.pdf",
       "Şekil 3. Tasarım uzayı. (a) İki güvenlik ekseninde konfigürasyonlar: yatayda challenge uzayı "
       "|Ω| (büyük = shopping'e daha dayanıklı), dikeyde TSW desteğini kurtarmak için gereken gözlem "
       "sayısı E[k] (büyük = sırrın ömrü daha uzun). Sevk edilen konfigürasyon (kesikli daire) her iki "
       "eksende de en kötü noktadadır. Prefix/suffix serisinde L = 8 ve L = 10 aynı noktaya "
       "düşmektedir. (b) Erişilebilir TSW pozisyonlarının haritası: prefix/suffix L = 10'da iki "
       "pozisyon hiçbir challenge'da istenmez; contiguous ve arbitrary altında bütün pozisyonlar "
       "erişilebilirdir.")

# ================================================================ §6
sec("§6 Ampirik sonuçlar")
h1("6. Ampirik sonuçlar")

h2("6.1 Kalibrasyon özeti")

p("Faz-3 kalibrasyonunda 21 hücre skorlandı. Ön-kayıtlı öngörü, gözlemin %95 Wilson aralığı içinde "
  "18 hücrede kaldı [table2_summary.csv, ilk satır: cells = 21, agreed = 18]. Anlaşmazlıkların üçü de "
  "aynı ailededir: M2 rotasyon collector hücreleri r = 2, 3 ve 5 [tableA1_calibration.csv, verdict = "
  "MISMATCH olan üç satır]. Bağımsızlık dereceleri hücreden hücreye değiştiği için özeti dört ayrı "
  "satır olarak raporluyoruz ve bunlardan birinin bir test olmadığını açıkça işaretliyoruz.")

table(["Aşama", "Hücre", "Uyuşan", "Bağımsızlık", "Test sayılır mı"],
      [["Ön-kayıtlı model, Faz-3 kalibrasyon hücreleri", "21", "18", "ön-kayıtlı", "evet"],
       ["Düzeltilmiş M2 modeli, aynı hücreler", "21", "21", "YOK — yapı gereği", "HAYIR"],
       ["Out-of-sample: düzeltilmiş M2, r = 4 ve r = 7", "2", "2", "out-of-sample", "evet"],
       ["Out-of-sample denemeler, in-sample parametre: enjekte gecikmeli A2 kazanma oranları, "
        "|Ω| = 24 / 140 / 1700", "3", "3", "kısmi", "evet (zayıf)"]],
      cap="Tablo 3. Kalibrasyon özeti. \"Test sayılır mı\" sütunu, satırdaki uyumun bir doğrulama "
          "olarak okunup okunamayacağını söyler.",
      src="Kaynak: table2_summary.csv, dört satırın tamamı.")

p("İkinci satır bir sonuç değildir: düzeltilmiş M2 modeli tam olarak bu hücrelerden türetildi, "
  "dolayısıyla onlara uyması tanım gereğidir. Kaynak dosya bu satırı counts_as_a_test = no olarak "
  "işaretler [table2_summary.csv, ikinci satır] ve biz de onu hiçbir yerde doğrulama olarak "
  "alıntılamıyoruz. Üçüncü satır, paketin hem öngörüde hem parametrede bağımsız tek doğrulamasıdır: "
  "r = 4 ve r = 7 noktaları düzeltmeyi türetmekte kullanılmadı ve ayrı bir kayıtta ön-kaydedildi. "
  "Dördüncü satırda denemeler bağımsız, parametre değildir: N = 41 aynı oturumun kapasite "
  "pencerelerinden gelmektedir [table2_summary.csv, dördüncü satır].")

p("Kalibrasyonun içindeki bir tutarsızlığı da bırakıyoruz. Paket, aynı büyüklüğü — tek bir taze "
  "kuralın sabit bir hedef kurala eşit olma olasılığını — iki ayrı hücrede, ikisinde de N = 10 000 "
  "ile ölçüyor ve ölçümler ayrılıyor: 0.0455 ve 0.0392, z = 2.212, iki yönlü p = 0.027 "
  "[discrepancy_note.md, karşılaştırma tablosu]. İki modülün kodu satır satır karşılaştırıldı, bir "
  "fark bulunmadı ve ayrılma şansla tutarlı sayıldı [discrepancy_note.md, sonuç]. Her iki değer de "
  "model değeri 1/24 = 0.041667'yi zıt yönlerden kuşatıyor ve ikisi de MATCH etiketlidir.")

h2("6.2 Dört model hatası")

p("Dört ön-kayıtlı model ayakta kalmadı; dördü de burada, nedenleriyle raporlanmaktadır ve hiçbiri "
  "kayıttan çıkarılmamıştır. Üçü doğrudan bir gözlemle yanlışlandı; biri (aşağıdaki ikinci hata) bir "
  "gözlemle değil, kodun incelenmesiyle çürüdü ve düzeltilmesi bir hücrenin uyumunu tersine çevirdi. "
  "Bu ayrımı kaydediyoruz, çünkü \"gözlemle yanlışlandı\" ile \"incelemeyle çürüdü\" farklı epistemik "
  "durumlardır. İlk üçünün nedeni kodda tespit edildi ve mekaniktir; dördüncüsü için aynı şey "
  "söylenemez ve söylemiyoruz — aday nedenler listelenmiş, hiçbiri ayrılamamıştır. Dört düzeltmenin "
  "de gözlemden sonra yapıldığını açıkça beyan ediyoruz [model_corrections.md §1, §8, §9 girişleri]; "
  "yalnızca birincisinin out-of-sample doğrulaması vardır.")

table(["#", "Ön-kayıtlı öngörü", "Gözlem", "Tespit edilen mekanizma", "Düzeltme", "Out-of-sample"],
      [["1", "P(K ≤ r): r=2 → 0.335, r=3 → 0.614, r=5 → 0.888", "0.000 / 0.332 / 0.790",
        "Saldırganın kendi başarılı kimlik doğrulaması da bir DCAS tamamlanmasıdır ve bir rotasyon "
        "slotu tüketir", "P(K ≤ r − 1)", "VAR — r = 4 ve r = 7"],
       ["2", "N_pencere = W / T_teslim = 15000",
        "Deney B hücreleri modeli ayırt edemedi; hata kod incelemesiyle bulundu",
        "Her örneklem bir de HTTP gidiş-dönüşü maliyeti öder; teslim istekten hızlı olduğunda "
        "bağlayıcı kısıt istektir", "N = W / max(T_teslim, T_rtt) = 6914", "yok"],
       ["3", "N = 6914, buradan P(|Ω|=1700) = 0.982893", "38/50 = 0.760, %95 GA [0.625871, 0.857027]",
        "Örneklem başına maliyet bacakların toplamıdır, en büyüğü değil; ölçülen kapasite 1918, "
        "hesaplanan 6914", "N ölçülür, hesaplanmaz", "yok"],
       ["4", "Kendi oturumunun ölçülen kapasitesinden N = 2479, buradan P = 0.767453",
        "32/50 = 0.640, %95 GA [0.501408, 0.758614]", "Ayrıştırılamadı; aday nedenler listelendi",
        "İddia geri çekildi", "—"]],
      cap="Tablo 4. Dört model hatası. Üçüncü sütun, hatanın gözlemle mi kod incelemesiyle mi ortaya "
          "çıktığını da gösterir.",
      src="Kaynaklar, satır sırasıyla: (1) model_corrections.md §1-§4 ve tableA1_calibration.csv; "
          "(2) model_corrections.md §8.1-§8.4 ve local_relay.csv; (3) model_corrections.md §9.2-§9.5 "
          "ve rate_enforced_attack.csv, ω = 1700 satırı; (4) deviations.md R8 ikinci nokta ve "
          "r8_second_point_attack.csv, ω = 1700 satırı.")

h3("6.2.1 Birinci hata: rotasyon bütçesi r değil r − 1")

p("Ön-kayıtlı model, rotasyondan önce TSW desteğini kurtarma olasılığını P(K ≤ r) olarak veriyordu. "
  "Gözlem başka bir eğriyi izledi: r = 2'de 0.000 [attack_results.csv, collector_M2_ON_r2, 0/500], "
  "r = 3'te 0.332 [aynı dosya, 166/500] ve r = 5'te 0.790 [aynı dosya, 395/500] — yani P(K ≤ r) ile "
  "değil, P(K ≤ r − 1) ile [model_corrections.md §2]. Mekanizma kodda bulundu: rotasyon servisi her "
  "başarılı DCAS tamamlanmasında sayacı artırır, saldırganın kendi sahte kimlik doğrulaması da "
  "başarılı bir tamamlanmadır, dolayısıyla saldırgan desteği r − 1 gözlemde kurtarmak ve r'inci "
  "slotu sahte işlem için harcamak zorundadır [model_corrections.md §3]. Büyük r'de düzeltme görünmez "
  "olur çünkü kurtarma dağılımı doymuştur; r = 10 hücresinin düzeltilmemiş öngörüyle de uyumlu "
  "çıkmasının nedeni budur [model_corrections.md §4].")

p("Bu, paketteki dört düzeltme içinde out-of-sample doğrulaması olan tek düzeltmedir. Düzeltilmiş "
  "formül, onu türetmekte kullanılmamış iki noktada — r = 4 ve r = 7 — ayrı bir kayıtta "
  "ön-kaydedildi, sonra koşuldu ve ikisi de uyumlu çıktı: r = 4'te gözlenen 0.648 [%95 GA "
  "0.605153-0.688590] karşısında öngörü 0.60979; r = 7'de gözlenen 0.934 [%95 GA 0.908760-0.952622] "
  "karşısında öngörü 0.94144 [comparison_phase4.csv, ilk iki satır].")

h3("6.2.2 İkinci ve üçüncü hata: A2 örneklem bütçesi")

p("İkinci hata şu varsayımdaydı: A2 saldırganının hızını yalnızca teslim gecikmesi belirler. Loopback "
  "ortamında ölçülen teslim gecikmesi 6 ms [local_relay_latency.csv, p50_ms = 6], HTTP gidiş-dönüşü "
  "ise 0.0130164 s'dir [model_corrections.md §7.1]; teslim, cevapladığı istekten 2.2 kat hızlıdır, "
  "dolayısıyla bağlayıcı kısıt istektir ve düzeltilmiş form ön-kayıtlı 15000 yerine 6914 verir "
  "[model_corrections.md §8.4]. Bu hatayı bir gözlem bulmadı; kodun incelenmesi buldu. Deney B'nin üç "
  "hücresi de ön-kayıtlı değerleriyle uyumlu çıkmıştı [local_relay.csv, üç satır], çünkü koşucu "
  "hiçbir hız sınırı uygulamadı: saldırgana 15000 örneklem doğrudan verildi ve bu, sınanan en büyük "
  "|Ω|'nın 8.8 katıdır, yani hücre içeriği tam olarak saldırganın kaç örneklem aldığı olan bir modeli "
  "sınayamaz [model_corrections.md §8.5]. Düzeltme yine de bir uyumu tersine çevirir: ω = 1700 "
  "hücresinde düzeltilmiş öngörü 0.982893, gözlemin %95 GA tabanı 0.987357'dir, yani MATCH → MISMATCH "
  "[local_relay.csv, verdict_corrected sütunu].")

p("Üçüncü hata aynı hatanın bir alt seviyesidir. Deney C bu bütçeyi hesaplamak yerine saydı: tek bir "
  "sıralı saldırgan, gerçek 90 saniyelik pencereler, tur = istek → teslimi bekle → kuralı oku → "
  "karşılaştır. Loopback ortamında 20 pencerede ölçülen kapasite medyanı 1918 issuance oldu "
  "[rate_enforced_windows.csv, 20 pencere]; bu, hesaplanan 6914'ün 0.28 katıdır, yani kapalı form 3.6 "
  "kat fazla öngörüyor [model_corrections.md §9.2]. Kamu relay'inde ise hesaplanan 42'ye karşı "
  "ölçülen 41 çıktı [aynı dosya, geçerli 8 pencere]. Farkın nedeni mekaniktir: örneklem başına "
  "maliyet bir toplamdır, bir maksimum değil — saldırgan hem gönderim gidiş-dönüşünü (posta gönderimi "
  "istek yolunda senkron çağrıldığı için bu bacak teslim gecikmesini içerir) hem de kuralı okumak "
  "için ikinci bir gidiş-dönüşü öder. Teslim baskın olduğunda toplam ile maksimum yüzde birkaç fark "
  "eder; olmadığında maksimum üç karşılaştırılabilir terimden yalnızca en büyüğünü tutar "
  "[model_corrections.md §9.3]. Düzeltme bir kapalı form önermiyor: örneklem süresi uçtan uca ölçülür "
  "[model_corrections.md §9.4].")

p("Ön-kayıtlı P, ω = 1700'de yanlışlandı: gözlem 38/50 = 0.760, %95 GA [0.625871, 0.857027], "
  "ön-kayıtlı 0.982893'e karşı [rate_enforced_attack.csv, ω = 1700 satırı]. Gözlemin ön-kayıtlı model "
  "altındaki tam binom olasılığı 4.2 × 10⁻¹¹'dir; ölçülen bütçelerle — kapasite koşumunda 1918, hücre "
  "içinde 2623 — aynı gözlem sıradan bir çekiliştir [model_corrections.md §9.6]. ω = 24 ve ω = 140 "
  "hücreleri 50/50 geldi ve ayırt edici değildir: bu iki ω'da hem 6914 hem 1918 pratikte 1.000 "
  "öngörür [rate_enforced_attack.csv, ilk iki satır].")

h3("6.2.3 Dördüncü hata: ölçülen bütçe de yetmedi")

p("Üçüncü düzeltmenin kurtarıcı cümlesi şuydu: bütçe hesaplanmayıp ölçüldüğünde model veriyi "
  "öngörüyor. Bu cümleyi sınamak için, yöntemin gerektirmediği gönüllü bir tekrar koşumu yaptık. Aynı "
  "üç loopback hücresi ikinci bir oturumda yeniden koşuldu; her hücrenin öngörüsü o oturumun kendi "
  "ölçülen kapasitesinden hesaplandı ve tek bir deneme var olmadan önce kayda geçirildi "
  "[deviations.md R8, ikinci çalışma noktası]. Sonuç kendi iddiamızı zayıflattı: ω = 1700 hücresinde "
  "gözlem 32/50 = 0.640, %95 GA [0.501408, 0.758614], ön-kayıtlı 0.767453'e karşı — MISMATCH "
  "[r8_second_point_attack.csv, ω = 1700 satırı]; öngörü altında tam binom olasılık 0.0287'dir "
  "[deviations.md R8]. Diğer iki hücre 50/50 geldi ama doymuştur ve ön-kayıtta zaten böyle "
  "işaretlenmişti: ω = 24'te gözlem aralığı 63 ile 200000, ω = 140'ta 369 ile 200000 arasındaki her "
  "bütçeyi kabul eder [deviations.md R8].")

p("Hücre başka bir kapasiteyle de kurtarılmıyor. Gözlenen aralıkla tutarlı bütçeler 1183-2415 "
  "bandındadır; kayıtlı kapasite medyanı 2479, hücrenin kendi iç kapasitesi 2511 ve en büyük kapasite "
  "penceresi 2599 — üçü de bandın üstündedir [deviations.md R8, aday-N tablosu]. Bandın içine düşen "
  "iki değer bu hücrenin beş kapasite penceresinin en küçük ikisidir (2004 ve 2306); onları sonucu "
  "gördükten sonra seçmek ön-kaydın açıkça dışladığı hamledir, dolayısıyla kayda geçiriyor ve "
  "kullanmıyoruz [deviations.md R8, aynı tablo].")

p("Ayırıcı bir neden veremiyoruz ve vermiyoruz: kapasite yaklaşık sekiz dakikaya yayılan beş pencerede "
  "ölçüldü, saldırı hücresi kırk sekiz dakika koştu ve bu süre boyunca host yükü ile boş bellek "
  "hareket etti; kapasite koşumu pencere başına tek bir uzun ömürlü saldırgan çalıştırırken saldırı "
  "koşumu her denemede yeni bir saldırgan yaratır; ve okuma bacağının bir oracle olması her ölçülen "
  "bütçeyi zaten bir üst sınır yapar. İki oturumda da sapmanın aynı yönde olması (−0.026, sonra "
  "−0.132) üçüyle de tutarlıdır ve hiçbirini ayırmaz [deviations.md R8, aday nedenler]. Sonuç nettir: "
  "bütçeyi koşum başına ölçmek gereklidir ama yeterli değildir. Ölçülen bütçeli model bir oturumu "
  "öngördü ve bir sonrakinde reddedildi — aynı ortamda, bütçe aynı şekilde ölçülerek [deviations.md "
  "R8 verdict].")

h2("6.3 Teslim hızı ve kapasite oynaması")

p("A2 saldırganının bir TOTP penceresi içindeki başarı olasılığı, o pencerede kaç challenge "
  "örnekleyebildiğine bağlıdır; bu sayı da issuance turunun süresine bağlıdır. Denklem (7) bu "
  "ilişkiyi kurar ve bu bölüm onu çürütür. Şekil 4 ilişkiyi ölçülen tur süresine karşı çizer ve altı "
  "ölçülen noktayı %95 aralıklarıyla birlikte taşır.")

h3("6.3.1 Üç çalışma noktası")

p("Aynı hücre, aynı kod ve aynı makinede üç ayrı oturumda üç ayrı kapasite verdi: 1918, 2544 ve "
  "4327.5. Uçlar arasındaki oran 2.26 kattır [deviations.md R8, çalışma noktaları tablosu].")

table(["Oturum", "Konfigürasyon", "Pencere", "N_pencere", "T_tur (medyan)", "Host yükü"],
      [["Deney C (kayıtlı)", "prefix/suffix L = 6", "20", "1918", "0.046964 s", "kaydedilmemiş"],
       ["R8 regresyonu (soğuk makine)", "prefix/suffix L = 6", "4", "4327.5", "0.020813 s",
        "kaydedilmemiş"],
       ["İkinci çalışma noktası", "prefix/suffix L = 6", "5", "2544", "0.035388 s", "%16.1"],
       ["İkinci çalışma noktası", "contiguous L = 8", "5", "2324", "0.038744 s", "%35.8"],
       ["İkinci çalışma noktası", "arbitrary L = 6", "5", "2479", "0.036309 s", "%17.0"]],
      cap="Tablo 5. Ölçülen pencere kapasitesi, üç oturum. Bütün satırlar loopback ortamında, 90 s'lik "
          "gerçek pencerelerde.",
      src="Kaynaklar: satır 1 rate_enforced_windows.csv (20 pencere); satır 2 "
          "r8_regression_windows.csv (yeni ikili, 4 pencere: 3770, 4224, 4431, 4460); satır 3-5 "
          "r8_second_point_windows.csv ve r8_second_point_attack.csv (host_cpu_load_pct). Deney C ve "
          "R8 regresyon koşumlarının host durumu kaydedilmemiştir; host_* sütunları o satırlarda "
          "\"unrecorded\" taşır ve bu, \"sıfır\" ya da \"normal\" demek değildir [EVIDENCE_INDEX.md, "
          "host_* sütunları notu].")

p("İkinci satırdaki fark bir yazılım farkı değildir ve bunu ölçtük. Enjekte-gecikme düğmesini içeren "
  "yeni ikili ile düğmeden önceki eski ikili aynı makinede aynı saat içinde aynı dört pencerede "
  "koşuldu: medyanlar 4327.5'e karşı 4334.5, yani %0.16 fark; tur süreleri 41 µs (%0.2) fark "
  "[r8_regression_windows.csv, sekiz satırın tamamı]. Düğme aklanmıştır. Farkı taşıyan şey hosttur: "
  "saldırganın posta yoluna hiç dokunmayan HTTP gidiş-dönüşü de aynı oranda düştü, 0.0164 s'den "
  "0.0075 s'ye [deviations.md R8, bacaklar tablosu] — posta servisi içinde kalan bir değişiklik bir "
  "HTTP isteğini hızlandıramaz.")

p("Oynamanın büyüklüğü 2.26 kattır ve bu, aynı oturum içinde konfigürasyonlar arasında ölçülen 1.37 "
  "kattan büyüktür [model_corrections.md §9.7]. Sonuç, paketin kendi kuralını sıkılaştırır: pencere "
  "kapasitesi bir dağıtımın ya da bir oturumun türetilebilir sabiti değildir; koşum başına "
  "ölçülmelidir ve alıntılanan her kapasitenin yanında ait olduğu oturum yazmalıdır. Bu iki bulgu "
  "birlikte K3'ün ifadesini belirliyor: saldırganın tazelik penceresinde elde ettiği issuance sayısı "
  "teslim gecikmesinden türetilemez ve aynı donanım ile yazılımda koşumlar arası 2.26 kat oynar; "
  "ölçülen issuance sayısından başarı oranı öngörmek de yetersizdir, çünkü iki oturumdan birinde "
  "gözlem ölçülen kapasitelerin ima ettiği aralığın altına düştü (§6.2.3). Bu nedenle öngörücü bir "
  "model önermiyoruz.")

h3("6.3.2 Kamu SMTP hızında saldırı: kalibre edilmiş bir ikame")

p("Kamu relay'i kolunun saldırı adımı hiç koşulmadı. Üç hücrenin her biri için 50 deneme "
  "ön-kaydedilmişti; üçü de koşulmadı, çünkü sağlayıcının günlük gönderim kotası bağlayıcı hâle geldi "
  "ve bir hücre denemesi bu ortamda yaklaşık 42 mesaj tüketiyor [deviations.md D2]. Boşluğu kısmen "
  "kapatmak için teslim gecikmesini sunucu tarafında enjekte eden bir ikame ortam kurduk: gecikme, "
  "kamu medyanının ölçüldüğü aynı çağrı noktasında, istek yolunda, 2131 ms olarak bloklar ve "
  "saldırgan tarafında hiçbir bekleme yoktur [deviations.md D2]. Bu bir simülasyondur; sürenin "
  "kendisini ve konumunu taşır, nedenini taşımaz — TCP bağlantısı, STARTTLS el sıkışması, kimlik "
  "doğrulama, sağlayıcı tarafı kuyruklama ve bunların varyansı yapı gereği yoktur.")

p("İkame, saldırı koşulmadan önce bir geçerlilik kontrolünden geçirildi. 20 gerçek 90 s penceresinde "
  "ölçülen kapasite medyanı 41 issuance oldu; gerçek kamu relay'inin geçerli 8 penceresinde de medyan "
  "41'dir ve tur başına maliyet 2.239 s'ye karşı 2.223 s, yani %0.7 farktır "
  "[injected_delay_windows.csv, 20 pencere; rate_enforced_windows.csv, geçerli pencereler]. Enjekte "
  "edilen ortamın yayılımı daha dardır (40-41'e karşı 39-42); bu, değişkenliği eksik göstermek "
  "yönünde bir sapmadır, saldırganı şişirmek yönünde değil [deviations.md D2, geçerlilik kontrolü].")

table(["|Ω|", "Başarı", "P_gözlenen", "%95 GA", "P_öngörülen", "Δ", "Uyum",
       "GA'nın kabul ettiği bütçe"],
      [["24", "40/50", "0.800", "[0.669626, 0.887564]", "0.825345", "−0.025345", "MATCH", "26 – 51"],
       ["140", "10/50", "0.200", "[0.112436, 0.330374]", "0.254655", "−0.054655", "MATCH", "17 – 56"],
       ["1700", "1/50", "0.020", "[0.003539, 0.104957]", "0.023836", "−0.003836", "MATCH", "6 – 188"]],
      cap="Tablo 6. Enjekte gecikmeli ikame ortamda A2 saldırısı, hücre başına 50 deneme, gerçek 90 s "
          "pencereleri.",
      src="Kaynaklar: injected_delay_attack.csv (üç satır); bütçe aralıkları deviations.md D2. Ölçülen "
          "kapasite üçünde de 41'dir [injected_delay_attack.csv, N_issuances_median_unsuccessful "
          "sütunu].")

p("Bu üç uyumun ne kadar taşıdığını söylemek gerekiyor. n = 50'de aralıklar geniştir; ω = 1700 "
  "hücresinde aralık 6 ile 188 arasındaki her bütçeyi kabul eder, yani o hücre neredeyse hiçbir şeyi "
  "kısıtlamaz. Üç değer de modelle tutarlıdır; hiçbiri modeli doğrulamaz. Ayrıca üçü de öngörünün "
  "altında çıkmıştır, ki bu, okuma bacağının gerçek olmamasından gelen üst-sınır özelliğinin "
  "öngördüğü yöndür [deviations.md D2 ve S4]. Sonuç olarak bu üç oran kalibre edilmiş bir ikame "
  "ortamda ölçümle desteklenmektedir; bir kamu relay'inde ölçülmüş değildir ve cümlenin iki yarısı da "
  "sayıyla birlikte seyahat etmek zorundadır [model_corrections.md §10.3].")

figure(4, "fig4_shopping_feasibility.pdf",
       "Şekil 4. Bir 90 s'lik TOTP penceresinde shopping başarısı, ölçülen issuance tur süresine "
       "karşı, üç challenge uzayı büyüklüğü için. Altı ölçülen nokta %95 Wilson aralıklarıyla "
       "çizilmiştir. Dolu işaretçiler gerçek gecikmede (loopback) ölçülen iki oturumu, içi boş "
       "işaretçiler enjekte gecikmeli ikame ortamı gösterir; sağdaki kesikli referans çizgisi bir kamu "
       "relay'i değil, simüle edilmiş bir hızdır. ω = 1700 için ikinci oturumun noktası model "
       "eğrisinin altında kalır: ön-kayıtlı model orada reddedilmiştir.")

h2("6.4 Rotasyon")

p("TSW rotasyonu bağımsız bir savunma değildir; uygulanabilirliği segment politikasına koşulludur. "
  "Düzeltilmiş M2 modeli üç konfigürasyon için Monte Carlo ile hesaplandı, hücre başına 100 000 "
  "deneme [m2_viability.csv, mc_trials sütunu, 60 satırın tamamı]. Saldırgan başarısını %10'un "
  "altında tutan en büyük rotasyon periyodu prefix/suffix L = 6 altında r = 2'dir: r = 2'de 0.000, "
  "r = 3'te 0.336 [m2_viability.csv, PREFIX_SUFFIX/6 satırları]. Contiguous L = 10 altında r = 5'tir: "
  "r = 5'te 0.043, r = 6'da 0.109 [aynı dosya, CONTIGUOUS/10 satırları]. Arbitrary L = 10 altında "
  "yine r = 5'tir: r = 5'te 0.030, r = 6'da 0.112 [aynı dosya, ARBITRARY/10 satırları]. Yani sevk "
  "edilen konfigürasyonda TSW'nin iki başarılı kullanımdan sonra değiştirilmesi gerekir; diğer iki "
  "politikada beş.")

p("Bu büyüklüğün kanonik kaynağını burada sabitliyoruz, çünkü pakette üç ayrı yerde bulunuyor. "
  "Düzeltilmiş M2 eğrisi m2_viability.csv, m2_corrected_curve.csv ve tableA1_calibration.csv'nin "
  "corrected_prediction sütununda birden görünür; makalenin tamamı — bu bölüm de, Ek B de — yalnızca "
  "m2_viability.csv'yi alıntılamaktadır. Üçünün ayrıldığı yer üçüncü ondalıktır ve en büyük fark "
  "0.00243'tür (r = 3'te: 0.33619 / 0.33376 / 0.334); aynı hücrenin uyum ölçütündeki %95 aralık "
  "yarı-genişliği 0.04114, yani fark ölçütten 16.9 kat küçüktür. Altı M2 hücresinin hiçbirinde "
  "verdict hangi dosyanın alıntılandığına göre değişmez; ayrıntılı tablo ve türetmeler "
  "[model_corrections.md §11]'dedir. Bu bir yakınsama iddiası değildir, yalnızca aynı sayının farklı "
  "yerlerde farklı dosyadan alıntılanmasının önüne geçer.")

p("Bu bulgunun kanıt tabanı eşitsizdir ve böyle raporlanmalıdır. Üç eğrinin de kendisi modeldir; "
  "ölçülen noktalar yalnızca prefix/suffix L = 6 için vardır (r = 2, 3, 4, 5, 7, 10; hücre başına 500 "
  "deneme) ve Şekil 5'te yalnızca o eğri üzerinde çizilidir [tableA1_calibration.csv, altı collector "
  "M2_ON satırı]. Arbitrary L = 10 ve contiguous L = 10 konfigürasyonlarının rotasyon davranışı ne "
  "ölçüldü ne ön-kaydedildi; bu iki eğri tümüyle Monte Carlo'dur [m2_viability.csv, measured sütunu: "
  "PREFIX_SUFFIX satırlarında \"yes\", diğer 40 satırda \"no\"]. Ayrıca eğrileri üreten düzeltilmiş "
  "form prefix/suffix verisinden post-hoc türetilip diğer iki politikaya taşınmıştır. Kullanıcının "
  "r = 2'lik bir rotasyon periyodunu kabul edip etmeyeceği bu pakette ölçülmemiştir; kullanıcı "
  "çalışması yapılmamıştır.")

figure(5, "fig5_rotation_viability.pdf",
       "Şekil 5. Rotasyon fizibilitesi, segment politikasına göre. Dikey eksen saldırganın rotasyondan "
       "önce TSW desteğini kurtarma olasılığı, yatay eksen rotasyon periyodu r'dir; %10 eşiği "
       "çizilidir. Prefix/suffix L = 6 eğrisi eşiği r = 3'te, contiguous ve arbitrary L = 10 eğrileri "
       "r = 6'da aşar. Üç eğri de modeldir; ölçülen noktalar %95 aralıklarıyla yalnızca prefix/suffix "
       "L = 6 eğrisi üzerinde bulunmaktadır.")

h2("6.5 Issuance bütçesi ayrı bir kontroldür")

p("Paketin en güçlü ampirik bloğu, kilitleme eşiği sabit tutulup issuance bütçesinin süpürülmesidir. "
  "Deney A'da kilitleme bütün hücrelerde 3'te sabittir ve yalnızca B değişmektedir; her hücre "
  "N = 10 000 denemedir [b_sweep.csv, lockout ve N sütunları]. Tasarım, §4.4'te formal olarak verilen "
  "ortogonallik iddiasını doğrudan izole eder.")

table(["B", "Başarı", "P_gözlenen", "%95 GA", "P_öngörülen", "Δ", "Uyum"],
      [["1", "392", "0.0392", "[0.035570, 0.043184]", "0.041667", "−0.002467", "MATCH"],
       ["2", "798", "0.0798", "[0.074649, 0.085274]", "0.081597", "−0.001797", "MATCH"],
       ["3", "1190", "0.1190", "[0.112800, 0.125493]", "0.119864", "−0.000864", "MATCH"],
       ["5", "1874", "0.1874", "[0.179872, 0.195168]", "0.191681", "−0.004281", "MATCH"],
       ["10", "3507", "0.3507", "[0.341406, 0.360109]", "0.346620", "+0.004080", "MATCH"]],
      cap="Tablo 7. Deney A: issuance bütçesi süpürmesi. Kilitleme eşiği bütün satırlarda 3, "
          "|Ω| = 24, kol A3, her hücre N = 10 000.",
      src="Kaynak: b_sweep.csv, B = 1, 2, 3, 5, 10 satırları.")

p("Tablo beş satırdır. Altıncı bir hücre — B = UNLIMITED — ayrı bir doygunluk kontrolü olarak "
  "koşuldu: bütçe kaldırıldığında saldırgan 10 000 denemenin 10 000'ini kazandı, yani 1.000, %95 GA "
  "[0.999616, 1.0] [b_sweep.csv, UNLIMITED satırı]. Bu hücre ayırt edici güç taşımaz — 0.9997'nin "
  "üstünde öngören her model orada uyumlu çıkar — ve verdicti, §4.5'te beyan edilen ve gözlem "
  "aşamasında eklenen ε = 1e−9 toleransına bağlıdır [deviations.md R1, etki tablosu]. Bu nedenle beş "
  "bilgi taşıyan hücreyi ve doygunluk kontrolünü ayrı ayrı raporluyoruz; beş hücrenin uyumu "
  "toleranstan tümüyle bağımsızdır.")

p("Bulgunun ifadesi şudur. Issuance muhasebesi, deneme kilitlemesinden ayrı bir kontroldür. Shopping "
  "saldırganı hiç cevap göndermediği için kilitleme yapısal olarak devreye giremez — kilitleme "
  "başarısız denemeleri sayar, saldırgan ise yalnızca challenge ister ve elverişli bir kural görene "
  "kadar hiç cevap göndermez. Kilit λ = 3'te sabitken issuance bütçesi B tek başına sonucu "
  "belirliyor: B = 1'de 0.0392, B = 10'da 0.3507 [b_sweep.csv, B=1 ve B=10 satırları]. Bu bulgunun "
  "farkı, ilkenin kendisinde değil uygulamasındadır: aynı ilkeyi Bond ve diğerleri (2014) EMV'de "
  "göstermiştir; issuance tarafını ayrı bir kontrol olarak sayan bir çalışma bulamadık.")

p("Şekil 6 aynı bulgunun ikinci yüzünü gösteriyor. Savunma kapalıyken başarı, saldırganın gözlem "
  "yeteneğiyle ölçekleniyor: kör saldırganda 0.12, posta kutusu saldırganında ölçülen 0.80-1.00 "
  "bandı, oracle saldırganında 1.00. M1 açıkken eğri düzleşiyor ve kör saldırganın tavanında oturuyor "
  "[fig6_defenses.png]. Bu eğrinin ölçülen ucu, M1 ve M1′ birlikte açıkken A3 saldırganının başarı "
  "oranıdır: 0.114, %95 GA [0.095761, 0.135193], N = 1000 [attack_results.csv, shopping_capped "
  "satırı]. A2 noktasının tek bir değer olmadığına dikkat edilmelidir: aynı A2 saldırganı loopback "
  "gecikmesinde 1.00, enjekte gecikmeli ortamda 0.80 alıyor (§6.3).")

figure(6, "fig6_defenses.pdf",
       "Şekil 6. Savunmanın etkisi, saldırganın gözlem yeteneğine karşı. Savunma yokken başarı kolla "
       "birlikte yükselir (0.12 / ölçülen 0.80-1.00 bandı / 1.00); M1 açıksa üçü de kör saldırganın "
       "seviyesinde kalır ve ölçülen A3 değeri 0.114'tür. Dolu işaretçiler ölçüm, içi boş işaretçiler "
       "gecikme ve kilitleme modelinden türetilmiş değerlerdir.")

h2("6.6 Sapma karnesi")

p("Sapma kaydının tamamı Ek A'dadır; burada yalnızca karnesi verilmektedir. Kayıt 18 madde taşır: "
  "3 D (kaydedilmiş bir değerden ayrılma), 9 R (kayıttan sonra değiştirilen kural veya enstrüman) ve "
  "6 S (kapsam veya raporlama boşluğu) [deviations.md, madde başlıkları]. İkisi beyanla kapanmıyor ve "
  "açık olarak işaretlenmiştir: Deney B koşucusuna eklenen deneme başına yeniden denemenin sayısı "
  "kaydedilmediği için olası sapmanın büyüklüğü bugünkü veriden sınırlanamıyor ve yönü bilinmektedir "
  "— yeniden denemeler uzun, uzun denemeler ise başarısız denemelerle koreledir, dolayısıyla "
  "mekanizma başarı yönünde sapma yapabilir ve söz konusu hücre 300/300 gelmiştir [deviations.md R2 "
  "ve D1]. İkincisi, kapasitenin üç oturumda üç farklı değer vermesi ve ölçülen bütçeli modelin "
  "ikinci çalışma noktasında reddedilmesidir [deviations.md R8].")

p("Bir kapsam sınırını burada tekrar ediyoruz, çünkü sır kurtarma ölçümünün ifadesini doğrudan "
  "belirliyor: bütün collector hücreleri savunma mekanizmaları kapalıyken koşuldu ve gözlem "
  "dosyasındaki dokuz collector satırının tamamı defenseMode = NONE taşır [attack_results.csv, "
  "collector_M2_OFF ×3 ve collector_M2_ON_r2/r3/r4/r5/r7/r10; deviations.md S6]. Dolayısıyla E[k] "
  "değerleri — 3.44 (prefix/suffix L = 6, N = 500), 11.963 (contiguous L = 10, N = 300) ve 9.163 "
  "(arbitrary L = 10, N = 300) [attack_results.csv, collector_M2_OFF satırları] — canlı bir "
  "gerçeklenmede, savunma mekanizmaları kapalıyken ölçülmüştür ve üçü de analitik E[k] değerleriyle "
  "uyumludur (3.49296 / 12.582 / 8.9432) [tableA1_calibration.csv]. Kilitlemenin collector "
  "saldırganının gözlem maliyetini değiştirip değiştirmediği bu pakette ölçülmemiştir.")

# ================================================================ §7
sec("§7 Tasarım uzayı çıkarımları")
h1("7. Tasarım uzayı çıkarımları")

h2("7.1 Sevk edilen konfigürasyon her iki eksende de domine olmuştur")

p("Tasarım uzayının iki güvenlik ekseni vardır: challenge uzayının büyüklüğü |Ω| — shopping "
  "saldırısına direncin belirleyicisi — ve TSW desteğini kurtarmak için gereken beklenen gözlem "
  "sayısı E[k] — sırrın ömrü. Sevk edilen konfigürasyon (prefix/suffix, L = 6) her ikisinde de kötü "
  "uçtadır: |Ω| = 24 uzaydaki en küçük değer, E[k] = 3.50 ise en kısa ömürdür; karşılaştırma için "
  "contiguous L = 6'da 92 ve 5.81, arbitrary L = 6'da 1700 ve 4.20, contiguous L = 10'da 188 ve "
  "12.58, arbitrary L = 10'da 12450 ve 8.94 [design_space.csv, agg satırları]. Başka bir deyişle "
  "konfigürasyon bir ödünleşmenin ucunda değil, domine edilmiş bir noktadadır: aynı gerçeklenmenin "
  "içinde her iki eksende de daha iyi olan seçenekler mevcuttur [fig3_design_space.png, panel (a)].")

p("Ampirik karşılığı §6'dadır: |Ω| = 24'te bir A2 saldırganı loopback gecikmesinde 50 denemenin "
  "50'sini [rate_enforced_attack.csv, ω = 24 satırı], kamu SMTP hızını simüle eden ortamda 40'ını "
  "kazanıyor; aynı gecikmede |Ω| = 1700'de bu oran 50'de 1'e düşüyor [injected_delay_attack.csv, "
  "ω = 24 ve ω = 1700 satırları]. Challenge uzayının büyüklüğü, ancak teslim gecikmesi saldırganı "
  "yavaşlattığında bir savunma hâline geliyor — ve o gecikmenin kendisi §6.3'te gösterildiği gibi "
  "koşum başına oynayan bir dağıtım özelliğidir.")

h2("7.2 Ölü karakter kuralı")

p("Prefix/suffix politikasında L > 2·m_max olan karakterler hiçbir challenge'da istenmez: sıfır "
  "güvenlik katkısı, tam kullanılabilirlik maliyeti. Kural politikaya koşulludur — contiguous ve "
  "arbitrary altında ölü karakter sayısı her L için sıfırdır [design_space.csv, deadChars sütunu]. "
  "Sevk edilen L = 6'da ölü karakter yoktur; ama kural, TSW uzunluğunu artırma yönündeki en doğal "
  "iyileştirmeyi etkisiz kılar: prefix/suffix altında L'yi 6'dan 8'e ve 10'a çıkarmak |Ω| = 24'ü "
  "değiştirmez [design_space.csv, PREFIX_SUFFIX agg satırları] ve L = 10'da iki karakter hiçbir zaman "
  "sorulmaz [design_space.csv, PREFIX_SUFFIX/10/agg, deadChars = 2].")

p("Maliyetin büyüklüğü ölçülmemiştir. Kullanıcının hiç sorulmayacak karakterleri ezberlemesinin yükü "
  "bir kullanılabilirlik büyüklüğüdür ve bu pakette kullanıcı çalışması yoktur; kural bu nedenle "
  "ölçülmüş bir maliyet iddiası olarak değil, bir tasarım uzayı bulgusu olarak sunulmaktadır.")

h2("7.3 Rotasyon politikaya koşulludur")

p("Aynı mekanizma — hangi TSW pozisyonlarının erişilebilir olduğu — hem ölü karakter kuralını hem "
  "rotasyon fizibilitesini belirler. Prefix/suffix altında erişilebilir destek küçük olduğu için "
  "saldırgan desteği çabuk kurtarır (E[k] = 3.50) ve rotasyon periyodunun %10 eşiğini aşmadan "
  "alabileceği en büyük değer r = 2'dir; contiguous ve arbitrary L = 10 altında destek büyük olduğu "
  "için (E[k] = 12.58 ve 8.94) aynı eşik r = 5'e kadar korunur [design_space.csv, ekFunctional "
  "sütunu; m2_viability.csv]. İki sınır birlikte durmalıdır: üç eğrinin ikisi ne ölçüldü ne "
  "ön-kaydedildi (§6.4), dolayısıyla bu çıkarımın karşılaştırma tarafı simülasyondur; ve r = 2'lik "
  "bir rotasyon periyodunun kullanıcı açısından kabul edilebilir olup olmadığı ölçülmemiştir.")

h2("7.4 Tasarım uzayından çıkan tek cümle")

p("Sevk edilen konfigürasyonun sorunu bir parametre seçimi değil, iki kararın aynı yönde üst üste "
  "binmesidir: dar bir segment politikası hem challenge uzayını 24'e indiriyor hem de erişilebilir "
  "desteği küçülterek sırrın ömrünü kısaltıyor. Bu iki etkiyi telafi edebilecek tek kontrol, §6.5'te "
  "ölçüldüğü gibi issuance muhasebesidir — ve o da kilitlemeden ayrı, ayrıca gerçeklenmesi gereken "
  "bir kontroldür.")

# ================================================================ §8
sec("§8 Tartışma")
h1("8. Tartışma")

h2("8.1 Üç katmanlı bir hiyerarşi")

p("Ölçümlerimiz, bu şema ailesindeki savunmaların birbirinin yerine geçmediğini, üç ayrı katmanda "
  "durduğunu gösteriyor. Katmanları etkilerinin büyüklüğüne göre sıralıyoruz.")

p("Birinci katman: kanal veya işlem bağlama. Tam senkron ortadaki-saldırgan sınıfına karşı tek "
  "yapısal direnç buradadır ve protokolün içinde bulunmaz (§3.2). Bu katman olmadan, alttaki iki "
  "katmanın hiçbir ayarı sınıfın kendisini kapatmaz.")

p("İkinci katman: oran muhasebesi. Saldırganın tazelik penceresinde kaç kez örnekleme yapabildiğini "
  "belirleyen kontroldür ve iki bileşeni vardır: doğal bir bileşen olarak bant dışı teslim gecikmesi, "
  "tasarlanmış bir bileşen olarak issuance bütçesi. Ölçümlerimizin en güçlü ampirik bloğu bu "
  "katmandadır ve iki yönlü bir sonuç verir. Issuance bütçesi çalışıyor ve deneme kilitlemesinden "
  "ayrı bir kontrol (§6.5); teslim gecikmesi ise bir savunma olarak ele alınamayacak kadar oynaktır "
  "(§6.3).")

p("Üçüncü katman: parametre seçimi. Challenge uzayının büyüklüğü, segment politikası, TSW uzunluğu ve "
  "rotasyon periyodu bu katmandadır. Bu katman, ikinci katman saldırganı yavaşlatmadıkça hiçbir şey "
  "kazandırmaz: |Ω| = 1700 gibi geniş bir uzay bile loopback hızında saldırgana 50 denemenin 38'ini "
  "veriyor [rate_enforced_attack.csv, ω = 1700 satırı], aynı uzay kamu hızını simüle eden ortamda "
  "50'de 1'e iniyor [injected_delay_attack.csv, ω = 1700 satırı]. Parametre seçiminin getirisi, oran "
  "muhasebesinin varlığına koşulludur.")

h2("8.2 FIDO2, HTOTP ve HP-OTP ile konumlandırma")

p("Bu makalenin sonucu \"OTP tabanlı şemalar yamanmalı\" değildir. Kanal bağlamanın bulunduğu yerde "
  "birinci katman kapanır ve bu makalenin ölçtüğü saldırıların çoğu anlamını yitirir. Ancak passkey "
  "geçişinin sahadaki hâli bunu tek başına bir cevap yapmıyor: 872 passkey-etkin sitenin ölçümünde 53 "
  "site en az bir yüksek-CVSS saldırıya açık bulunmuştur (Jannett vd., 2026) ve kanal bağlamanın "
  "kendisi de sosyal mühendislikle indirgenebilmekte (Ulqinaku vd., 2021) ya da tarayıcı içinden "
  "atlatılabilmektedir (Catalano vd., 2025). OTP altyapısı önümüzdeki yıllarda ayakta kalacaktır ve "
  "onun ölçülmesi hâlâ anlamlıdır.")

p("Aynı ailedeki iki rakip şema, yakalanan bir OTP'yi kullanılamaz kılmayı hedefliyor: HTOTP (Ding ve "
  "Wang, 2025) ve aynı grubun devamı HP-OTP (Ding, Duan ve Wang, 2026). İkisi de bizim ölçtüğümüz "
  "şemadan farklı bir noktaya müdahale eder — cevabın kendisine, cevabın hangi karakterlerinin "
  "istendiğine değil. Kesişim, ikisinin de bir issuance oranı parametresi taşımamasıdır: bir "
  "saldırgan elverişli bir kural veya elverişli bir durum görene kadar bedelsiz talep "
  "gönderebiliyorsa, cevabın sertleştirilmesi tek başına bağlayıcı kısıtı değiştirmez. §6.5'in sonucu "
  "bu iki şema için de bir tasarım şartı önermektedir; ancak bunu bir ölçüm olarak değil, bir çıkarım "
  "olarak sunuyoruz: bu iki şemaya karşı hiçbir ölçüm yapılmamıştır.")

h2("8.3 Ölçülemeyen ne")

p("Üç şey ölçülemedi ve ölçülemediklerini burada topluyoruz. Birincisi kullanılabilirliktir: ölü "
  "karakter kuralının ve r = 2'lik rotasyon periyodunun kullanıcıya maliyeti hakkında hiçbir sayımız "
  "yoktur. İkincisi, gerçek bir kamu relay'i altında A2 kazanma oranlarıdır; sağlayıcı kotası bu kolu "
  "kapattı ve yerine kalibre edilmiş bir ikame kullanıldı (§6.3.2) — ikame, sağlayıcının kendi "
  "davranışını (kuyruklama, kısıtlama, yük altında gecikme kayması ve engellemenin kendisi, ki o da "
  "bir savunmadır) yapı gereği taşımaz. Üçüncüsü, savunma açıkken collector saldırganının gözlem "
  "maliyetidir: paketteki dokuz collector hücresinin tamamı savunmalar kapalıyken koşuldu, dolayısıyla "
  "kilitlemenin E[k]'yi değiştirip değiştirmediği bilinmiyor [deviations.md S6].")

p("Son olarak bir yön bilgisi bırakmak gerekiyor. Bu bir saldırı makalesidir; dolayısıyla saldırgana "
  "fazladan yetenek veren bir model hatası, iddiamızı zayıflatmaz, şişirir. Paketteki üç model "
  "düzeltmesinin üçü de saldırgana verilmiş krediyi geri almıştır, yani üçü de kendi iddialarımızı "
  "zayıflatmıştır [model_corrections.md §10.1]. Raporlanan başarı oranları ölçümdür; model kaynaklı "
  "değerler ise üst sınırdır.")

# ================================================================ §9
sec("§9 Sınırlamalar")
h1("9. Sınırlamalar")

p("Yedi sınırlamayı açıkça listeliyoruz. Hiçbiri sonuçların yönünü değiştirmiyor; hepsi sonuçların "
  "kapsamını daraltıyor.")

bullet("Kullanıcı çalışması yoktur. Ölü karakter kuralının (K4) ve rotasyon periyodunun (K5) "
       "kullanılabilirlik maliyeti hakkında hiçbir ölçümümüz yoktur; her ikisinde de yalnızca "
       "maliyetin var olduğunu söylüyoruz, büyüklüğünü değil. Bir kullanıcı çalışmasının tasarımı "
       "verilmiştir ama koşulmamıştır.")
bullet("Tek gerçeklenme. Bütün sayılar tek bir prototipten, tek bir kod tabanından ve tek bir "
       "makineden gelmektedir. Şemanın başka gerçeklenmelerinde hangi sayıların taşınacağı "
       "bilinmiyor.")
bullet("İki farklı sayı, iki farklı anlam. Faz-3'te 178 hücre ön-kaydedildi; bunlardan 18'i koşuldu, "
       "1'i kısmen koşuldu, 159'u düşürüldü [coverage.csv, status sütunu]. Kalibrasyon tablosu ise 21 "
       "satırdır ve bu 21 satır, Faz-3'ün 19 koşulmuş hücresine iki out-of-sample Faz-4 hücresinin "
       "(r = 4 ve r = 7) eklenmesiyle oluşur [tableA1_calibration.csv, 21 satır]. \"178 hücre "
       "ön-kaydedildi\" cümlesini çalışmanın boyutu diye okumak boyutu 159 hücre şişirir; kapsam "
       "dosyasını paketin tamamı diye okumak ise koşulmuş 13 ek hücreyi (Faz 4, Deney A ve Deney B) "
       "dışarıda bırakır [deviations.md S3]. İki sayı birlikte durmak zorundadır.")
bullet("Dört model düzeltmesi. Dört ön-kayıtlı model tutmadı ve dördü de gözlemden sonra düzeltildi "
       "(§6.2). Üçü post-hoc'tur ve out-of-sample doğrulaması yoktur; yalnızca birincisi iki bağımsız "
       "noktada yeniden sınanmıştır. Dördüncüsünde bir düzeltme değil, bir geri çekme yapılmıştır.")
bullet("Tam senkron ortadaki-saldırgan bir sınıf özelliğidir. Yazılım tabanlı hiçbir şema bu sınıfa "
       "direnemez; bu makale de direnmediğini ölçmüyor, direnemeyeceğini söylüyor. Bu sınıf için "
       "gereken kontrol kanal veya işlem bağlamadır ve şemanın dışındadır (§3.2).")
bullet("Pencere kapasitesi koşum başına oynuyor ve erken koşumlarda host durumu kayıtsızdır. Aynı "
       "hücre üç oturumda 1918, 2544 ve 4327.5 verdi [deviations.md R8]. Host durumu sütunları "
       "yalnızca son koşumdan itibaren yazılmaktadır; daha önceki bütün koşumlar bu alanlarda "
       "\"unrecorded\" taşır ve bu, sıfır veya normal demek değildir [EVIDENCE_INDEX.md, host_* "
       "notu]. Dolayısıyla iki koşum sonradan uzlaştırılamıyor, yalnızca farklı oldukları "
       "gözlenebiliyor.")
bullet("Gerçek kamu SMTP denemeleri koşulamadı. Sağlayıcının günlük kotası bağlayıcı hâle geldiği "
       "için kamu relay'i saldırı kolunun üç hücresi de hiç koşulmadı [deviations.md D2]; yerine "
       "teslim gecikmesi sunucu tarafında enjekte edilen kalibre bir simülasyon kullanıldı. "
       "Simülasyon kapasiteyi doğru üretiyor (medyan 41'e karşı 41) ama sağlayıcının varyansını, "
       "kuyruklamasını ve engellemesini taşımıyor.")

p("Bu yedi maddeye, ön-kayıt kanıtının kendi içindeki bir asimetriyi eklemek gerekiyor. Faz 3 ve "
  "Faz 4 kayıtlarında her ön-kayıt, kendi gözlem kaydı var olmadan önce uzak depoya ulaştı; sıra "
  "üçüncü tarafça doğrulanabilir durumdadır. Faz 7'nin bütün deneyleri (Deney A, B ve C ile D2 ve R8 "
  "koşumları) koşum anında yalnızca yereldi ve tek bir gönderimde, son kayıttan on yedi gün sonra "
  "uzak depoya ulaştı. Bu kayıtların sırası yerel zaman damgalarına ve kayıt grafiğinin iç "
  "tutarlılığına dayanır; üçüncü tarafça doğrulanamaz. Bu, sıranın yanlış olduğunu göstermez, ama "
  "iki grup arasındaki kanıt gücü farkını gösterir ve paketin ön-kayıt iddiası bu farkla birlikte "
  "okunmalıdır (Ek A).")

# ================================================================ §10
sec("§10 Sonuç")
h1("10. Sonuç")

p("Kısmi statik bir sırrı zaman tabanlı bir tek kullanımlık kodla birleştiren bir kimlik doğrulama "
  "şemasını, çalışan bir gerçeklenme üzerinde, öngörüleri gözlemlerden önce kaydederek ölçtük. Üç "
  "sonuç taşıyoruz.")

p("Birincisi analitiktir: şemanın merkezî fikri olan dinamik sorgu, sevk edilen konfigürasyonda tam "
  "olarak 3.00 bit üretiyor ve toplam challenge entropisi 4.58 bitte kalıyor "
  "[fig2_entropy_budget.png]. Aynı gerçeklenmenin içinde her iki güvenlik ekseninde de daha iyi "
  "konfigürasyonlar mevcuttur; sevk edilen nokta domine edilmiştir.")

p("İkincisi savunma tarafındadır: issuance muhasebesi ile deneme kilitlemesi ortogonal kontrollerdir "
  "ve bu şemanın en doğal saldırganına karşı yalnızca birincisi bağlayıcıdır. Kilitleme eşiği sabit "
  "tutulup bütçe süpürüldüğünde başarı oranı B = 1'de 0.0392'den B = 10'da 0.3507'ye çıkıyor "
  "[b_sweep.csv]. Bant dışı teslim gecikmesi ise bir savunma parametresi olarak kullanılamaz: aynı "
  "makinede koşumlar arası 2.26 kat oynuyor ve ölçülmüş bir kapasiteden başarı oranı öngörmek de bir "
  "oturumda tuttu, diğerinde reddedildi [deviations.md R8].")

p("Üçüncüsü metodolojiktir. Öngörüler gözlemlerden önce kaydedildi; dört ön-kayıtlı model tutmadı ve "
  "dördü de nedeni tespit edilerek raporlandı. Sonuncusu, yöntemin gerektirmediği gönüllü bir tekrar "
  "koşumunda bulundu ve kendi iddiamızı zayıflattı. Bir ölçüm paketinin değeri, kaç öngörüsünün "
  "tuttuğuyla değil, tutmayanların hepsinin sayılabilir durumda olmasıyla ölçülür; bu makalenin "
  "ekleri tam olarak bunun için vardır.")

# ================================================================ EK A
sec("Ek A")
doc.add_page_break()
h1("Ek A. Ön-kayıt zinciri ve sapma kaydı")

h2("A.1 Kaydın korunması")

p("Ön-kayıt iddiasının kanıtı kayıt sırasıdır ve kayıt sırası ancak dosyalar sonradan yeniden "
  "yazılmadığı sürece kanıttır. Üç mekanizma bunu sağlar. Kayıt ayrı bir dizinde tutulur ve bir "
  "koruma modülü bu dizine zorlama seçeneğiyle bile yazmayı reddeder; şekil üretim hedefi hiçbir "
  "ön-kayıt üretecini çağırmaz; ve dosyaların taşınmadan önceki ile sonraki içerik özetleri aynıdır, "
  "yani baytlar aynı bayttır [preregistration/README.md, blob tablosu, beş kayıt için birebir "
  "eşleşme]. Bu üç önlem, bir hakem incelemesinde belgelenmiş bir açığa cevap olarak eklendi: daha "
  "önce belgelenen yeniden üretme komutu, çalıştırıldığında kaydın kendisini yerinde değiştiriyordu.")

h2("A.2 Zincir ve gönderim ayrımı")

p("Aşağıdaki tablo, her kaydın ön-kayıt ile gözlem arasındaki sırasını ve — bu makalenin ayırmak "
  "zorunda olduğu ayrımı — kaydın uzak bir depoya ne zaman ulaştığını verir. İki grup arasındaki "
  "fark kanıt gücündedir, sıranın kendisinde değil.")

p("Faz 3 ve Faz 4'te ön-kayıtlar artımlı olarak gönderildi: her ön-kayıt, kendi gözlem kaydı var "
  "olmadan önce uzak depoya ulaştı. Aradaki süreler sırasıyla 4 saat 03 dakika ve 15 dakika "
  "40 saniyedir ve sıra üçüncü tarafça doğrulanabilir. Faz 7'deki her şey — Deney A, Deney B, "
  "Deney C, D2 kapanış koşumu ve R8 ikinci çalışma noktası — koşum anında yalnızca yereldi; bunların "
  "tamamı tek bir gönderimle, 55 kayıt birden ve son kayıttan on yedi gün sonra uzak depoya ulaştı. "
  "Bu kayıtların sırası yerel zaman damgalarına ve kayıt grafiğinin iç tutarlılığına dayanır, üçüncü "
  "tarafça doğrulanamaz.")

table(["Kayıt", "Ön-kayıt → gözlem sırası", "Aradaki süre", "Gönderim durumu"],
      [["Faz 3 (178 hücre)", "ön-kayıt, sonra düzeltme, sonra gözlem", "4 sa 03 dk",
        "artımlı; ön-kayıt, gözlem kaydından ÖNCE uzak depoda"],
       ["Faz 4 (out-of-sample, r = 4 ve 7)", "ön-kayıt, sonra gözlem", "15 dk 40 sn",
        "artımlı; ön-kayıt, gözlem kaydından ÖNCE uzak depoda"],
       ["Deney A (issuance bütçe süpürmesi)", "ön-kayıt, sonra gözlem", "1 sa 36 dk",
        "koşum anında yalnız yerel; toplu gönderimle"],
       ["Deney B (loopback A2)", "ön-kayıt, sonra gözlem", "—",
        "koşum anında yalnız yerel; toplu gönderimle"],
       ["Deney C (hız uygulanmış A2)", "ön-kayıt + gözlem öncesi tadilat, sonra gözlem",
        "11 sa 14 dk", "koşum anında yalnız yerel; toplu gönderimle"],
       ["D2 kapanışı (enjekte gecikme)", "kapasite ölçümü, sonra ön-kayıt, sonra saldırı", "—",
        "koşum anında yalnız yerel; toplu gönderimle"],
       ["R8 ikinci çalışma noktası", "kapasite ölçümü, sonra ön-kayıt, sonra saldırı", "—",
        "koşum anında yalnız yerel; toplu gönderimle"]],
      cap="Tablo A.1. Ön-kayıt zinciri ve gönderim ayrımı.",
      src="Kaynaklar: sıra ve süreler preregistration/README.md commit tablosundan; gönderim durumu "
          "deponun uzak dal kayıt geçmişinden. Faz-3 ve Faz-4 dalında ön-kayıt gönderimleri "
          "2026-07-31 19:06 ve 19:08 ile 2026-08-01 09:15'te, ilgili gözlem gönderimleri 23:11 ve "
          "09:30'da gerçekleşmiştir; kanıt dalının tamamı tek bir gönderimde, 2026-08-31 12:52:45'te "
          "ulaşmıştır.")

p("Son iki kayıt kasıtlı olarak bir gözlemin ardından gelir. Bu iki deneyde öngörünün girdisi olan "
  "pencere kapasitesi hesaplanmıyor, ölçülüyor (§6.2.2); dolayısıyla kapasite koşumu önce, saldırı "
  "koşumu sonra gelmek zorundadır. Her iki durumda da öngörü, tek bir saldırı denemesi var olmadan "
  "önce kayda geçirildi [preregistration/README.md, ilgili satırlar].")

p("Kaydın kalan sınırlarını da yazıyoruz. Hiçbir kayıtta üçüncü taraf zaman damgası (OSF, Zenodo veya "
  "benzeri bir mühür) yoktur; yukarıdaki gönderim zamanları da deponun yerel uzak-dal geçmişinden "
  "okunmaktadır, sağlayıcının kendi olay günlüğünden değil [preregistration/README.md, \"Known limits "
  "of this record\"]. Faz-4 penceresi 15 dakika 40 saniyedir ve paketin tek gerçek out-of-sample "
  "doğrulaması bu penceredir; bu kadar kısa bir aralığın \"koşum zaten yapılmıştı\" sorusunu davet "
  "ettiğini biliyoruz ve dürüst cevap şudur: gönderim kayıtları sıranın doğru olduğunu gösterir, ama "
  "koşumun tam olarak o aralıkta başladığını bağımsız olarak gösteren bir kanıt yoktur. Ayrıca Faz-3 "
  "ön-kaydını üreten Monte Carlo üreteci o sırada deterministik değildi; kayıtlı değerler yetkilidir "
  "ve üreteç yayılımının hiçbir verdicti değiştiremeyeceği aritmetikle gösterilmiştir — yayılım, "
  "güven aralığı yarı-genişliğinden 10.9 ve 5.7 kat küçüktür [model_corrections.md §6].")

h2("A.3 Sapma kaydı")

p("Her gözlem dosyası kendi ön-kayıt dosyasına karşı alan alan karşılaştırıldı; skorlama kodu, koşucu "
  "betikler ve üreteçler de ön-kayıt anındaki hâllerine karşı karşılaştırıldı. Bulunan her şey — "
  "temiz çıkan kontroller dâhil — kayda geçirildi. Sapmalar üç sınıftadır: D, kaydedilmiş bir "
  "değerden ayrılma; R, kayıttan sonra değiştirilen bir kural veya enstrüman; S, kapsam veya "
  "raporlama boşluğu.")

table(["Madde", "Ne", "Bir verdicti değiştiriyor mu", "Durum"],
      [["D1", "Deney B ω = 1700 hücresi 1000 yerine 300 denemeyle koşuldu",
        "Hayır — her iki N'de de aynı verdict", "kapalı"],
       ["D2", "Kamu relay'i saldırı kolu hiç koşulmadı; kalibre ikame kuruldu",
        "İlgili üç oran kamu relay'inde ölçülmedi", "kısmen kapalı"],
       ["D3", "Kamu relay'i kapasite koşumunun 20 penceresinden 8'i geçerli",
        "Hayır — üç alt kümede de medyan 41", "kapalı"],
       ["R1", "MATCH kuralı gözlem aşamasında ε = 1e−9 ile değişti",
        "Evet — bir satır (B = UNLIMITED)", "beyan edildi"],
       ["R2", "Deney B koşucusuna deneme başına yeniden deneme eklendi; sayısı kayıtlı değil",
        "Nicelenemiyor", "AÇIK"],
       ["R3", "Faz-3 ön-kayıt üreteci deterministik değildi",
        "Hayır — yayılım GA yarı-genişliğinden 10.9 ve 5.7 kat küçük", "kapalı"],
       ["R4", "HTTP gidiş-dönüş süresi fazlar arası yeniden ölçüldü, beyan edilmemişti",
        "Hayır — 0/21, 0/6, 0/3 verdict", "beyan edildi"],
       ["R5-R7", "Koşucu tadilatı, atılan ilk koşum, bütünüyle yeniden koşulan bir hücre", "Hayır",
        "kapalı"],
       ["R8", "Test edilen ikili değişti; kapasite oturumlar arası 2.26 kat oynuyor",
        "Evet — ölçülen bütçeli model ikinci noktada reddedildi", "AÇIK"],
       ["R9", "İki gözlem dosyasındaki baş satır açıklaması", "Hayır — hiçbir veri değişmedi",
        "kapalı"],
       ["S1-S6",
        "Kapsam ve raporlama boşlukları: ölçülen büyüklüğün kaydedilenden farklı olduğu üç hücre "
        "ailesi; kapsam muhasebesinin Faz 3'te bitmesi; bir gözlem dosyasının kol ve politika "
        "sütunlarını taşımaması; okuma bacağının bir oracle olması; collector hücrelerinin savunmalar "
        "kapalıyken koşulması", "Hayır", "beyan edildi"]],
      cap="Tablo A.2. Sapma kaydı karnesi: 3 D, 9 R ve 6 S maddesi.",
      src="Kaynak: deviations.md, madde madde.")

p("Kaydın kendisi iki kez kendi ifadesini düzeltmek zorunda kaldı ve bunu da yazıyoruz. Birincisinde "
  "bir şekil hakkında \"yeniden üretilmedi\" denmişti; şekil bir sonraki turda yeniden üretilmişti. "
  "İkincisinde \"bu oturumun ölçtüğü her kapasite bandın üstündedir\" denmişti; hemen altındaki tablo "
  "bandın içinde kalan iki değeri zaten listeliyordu. İki cümle de aceleyle yazılmış tümel "
  "iddialardır ve ikisi de metnin yanındaki tabloya karşı yeniden okunarak yakalanmıştır "
  "[deviations.md, D2 ve R8 içindeki düzeltme kutuları]. Verdictler değişmedi; değişen, ifadenin "
  "kapsamıdır.")

# ================================================================ EK B
sec("Ek B")
doc.add_page_break()
h1("Ek B. Tam kalibrasyon tablosu")

p("Aşağıdaki 21 hücrenin tamamı ön-kayıtlı öngörüsüyle birlikte verilmiştir. Son iki satır (r = 4 ve "
  "r = 7) Faz-4'ün out-of-sample hücreleridir ve düzeltilmiş modeli türetmekte kullanılmamıştır. "
  "\"Düzeltilmiş\" sütunu yalnızca M2 düzeltmesinden etkilenen hücreler için doludur ve post-hoc'tur: "
  "aynı hücrelerden türetildiği için o hücrelere uyması bir doğrulama değildir (§6.1).")

table(["Hücre", "Metrik", "Öngörülen", "Gözlenen", "%95 GA", "N", "Düzeltilmiş", "Uyum"],
      [["kontrol, pozitif", "P_success", "1.0", "1.0", "[0.981154, 1.0]", "200", "—", "MATCH"],
       ["kontrol, negatif", "P_success", "0.0", "0.0", "[0.0, 0.018846]", "200", "—", "MATCH"],
       ["shopping A3, prefix/suffix L=6", "p_per_sample", "0.041667", "0.0455",
        "[0.041587, 0.049762]", "10000", "—", "MATCH"],
       ["replay A3, prefix/suffix L=6", "P_success", "0.041667", "0.034", "[0.024431, 0.047135]",
        "1000", "—", "MATCH"],
       ["brute force A3, prefix/suffix L=6", "P_success", "0.0", "0.0", "[0.0, 0.003827]", "1000",
        "—", "MATCH"],
       ["shopping A3, arbitrary L=6", "p_per_sample", "0.000588", "0.0006", "[0.000275, 0.001309]",
        "10000", "—", "MATCH"],
       ["shopping A3, contiguous L=8", "p_per_sample", "0.007143", "0.007", "[0.005545, 0.008834]",
        "10000", "—", "MATCH"],
       ["shopping A2, prefix/suffix L=6", "p_per_sample", "0.041667", "0.08", "[0.041093, 0.149983]",
        "100", "—", "MATCH"],
       ["M1 bütçe uygulaması", "issuances_before_429", "3.0", "3", "tam sayım", "1", "—", "MATCH"],
       ["M1′ yeniden gönderim idempotansı", "distinct_rules_from_resend", "1.0", "1", "tam sayım",
        "11", "—", "MATCH"],
       ["shopping, M1+M1′ (B=3)", "P_success", "0.11986", "0.114", "[0.095761, 0.135193]", "1000",
        "—", "MATCH"],
       ["shopping, yalnız M1′", "P_success", "1.0", "1.0", "[0.987357, 1.0]", "300", "—", "MATCH"],
       ["collector, M2 kapalı, prefix/suffix L=6", "obs_to_first_live_auth", "3.49296", "3.44",
        "[3.295055, 3.584945]", "500", "—", "MATCH"],
       ["collector, M2 kapalı, contiguous L=10", "obs_to_first_live_auth", "12.582", "11.963333",
        "[11.190393, 12.736274]", "300", "—", "MATCH"],
       ["collector, M2 kapalı, arbitrary L=10", "obs_to_first_live_auth", "8.9432", "9.163333",
        "[8.7703, 9.556366]", "300", "—", "MATCH"],
       ["collector, M2 açık, r=2", "P_recover_before_rotation", "0.33535", "0.0", "[0.0, 0.007625]",
        "500", "0.00000", "MISMATCH"],
       ["collector, M2 açık, r=3", "P_recover_before_rotation", "0.61357", "0.332",
        "[0.29214, 0.374422]", "500", "0.33619", "MISMATCH"],
       ["collector, M2 açık, r=5", "P_recover_before_rotation", "0.88815", "0.79",
        "[0.752154, 0.823423]", "500", "0.78681", "MISMATCH"],
       ["collector, M2 açık, r=10", "P_recover_before_rotation", "0.99628", "0.996",
        "[0.985534, 0.998902]", "500", "—", "MATCH"],
       ["collector, M2 açık, r=4 (out-of-sample)", "P_recover_before_rotation", "0.60979", "0.648",
        "[0.605153, 0.68859]", "500", "—", "MATCH"],
       ["collector, M2 açık, r=7 (out-of-sample)", "P_recover_before_rotation", "0.94144", "0.934",
        "[0.90876, 0.952622]", "500", "—", "MATCH"]],
      cap="Tablo B.1. Kalibrasyon hücrelerinin tamamı (21 hücre).",
      src="Kaynak: tableA1_calibration.csv, 21 satırın tamamı — \"Düzeltilmiş\" sütunu HARİÇ. O "
          "sütun, düzeltilmiş M2 modelinin kanonik dosyasından alınmıştır: m2_viability.csv, "
          "PREFIX_SUFFIX/6, r = 2, 3, 5 satırları (§6.4). Aynı büyüklüğün tableA1_calibration.csv "
          "ve m2_corrected_curve.csv'deki karşılıkları üçüncü ondalıkta ayrılır (en büyük fark "
          "0.00243) ve hiçbir uyum kararını değiştirmez [model_corrections.md §11]. r = 4 ve r = 7 "
          "satırlarının out-of-sample durumu comparison_phase4.csv ve table2_summary.csv üçüncü "
          "satırından. M1 bütçe uygulaması ve M1′ idempotansı hücrelerinde aralık yerine tam sayım "
          "vardır (N = 1 ve N = 11).")

# ================================================================ KAYNAKÇA
sec("Kaynakça")
doc.add_page_break()
h1("Kaynakça")

REFS = [
 "Ahvanooey, M. T., Zhao, J., & Mazurczyk, W. (2026). A novel typeless multifactor authentication "
 "scheme to prevent advanced persistent threats. ACM Transactions on Software Engineering and "
 "Methodology.",
 "Alsaleh, M., Mannan, M., & van Oorschot, P. C. (2011). Revisiting defenses against large-scale "
 "online password guessing attacks. IEEE Transactions on Dependable and Secure Computing.",
 "Asghar, H. J., Steinfeld, R., Li, S., Kaafar, M. A., & Pieprzyk, J. (2015). On the linearization "
 "of human identification protocols: Attacks based on linear algebra, coding theory, and lattices. "
 "IEEE Transactions on Information Forensics and Security.",
 "Aspinall, D., & Just, M. (2013). \"Give me letters 2, 3 and 6!\": Partial password implementations "
 "and attacks. Financial Cryptography and Data Security.",
 "Berkman, O., & Ostrovsky, O. M. (2007). The unbearable lightness of PIN cracking. Financial "
 "Cryptography and Data Security.",
 "Bindel, N., Cremers, C., & Zhao, M. (2023). FIDO2, CTAP 2.1, and WebAuthn 2: Provable security and "
 "post-quantum instantiation. IEEE Symposium on Security and Privacy.",
 "Blocki, J., & Liu, P. (2023). Towards a rigorous statistical analysis of empirical password "
 "datasets. IEEE Symposium on Security and Privacy.",
 "Bond, M., Choudary, O., Murdoch, S. J., Skorobogatov, S., & Anderson, R. (2014). Chip and skim: "
 "Cloning EMV cards with the pre-play attack. IEEE Symposium on Security and Privacy.",
 "Bonneau, J. (2012). The science of guessing: Analyzing an anonymized corpus of 70 million "
 "passwords. IEEE Symposium on Security and Privacy.",
 "Bonneau, J., Herley, C., van Oorschot, P. C., & Stajano, F. (2012). The quest to replace "
 "passwords: A framework for comparative evaluation of web authentication schemes. IEEE Symposium on "
 "Security and Privacy.",
 "Bonneau, J., Preibusch, S., & Anderson, R. (2012). A birthday present every eleven wallets? The "
 "security of customer-chosen banking PINs. Financial Cryptography and Data Security.",
 "Brands, S., & Chaum, D. (1993). Distance-bounding protocols. EUROCRYPT.",
 "Čagalj, M., Perković, T., & Bugarić, M. (2014). Timing attacks on cognitive authentication "
 "schemes. IEEE Transactions on Information Forensics and Security.",
 "Catalano, C., Chezzi, A., Barletta, V. S., & Tommasi, F. (2025). Defeating FIDO2/CTAP2/WebAuthn "
 "using browser in the middle and reflected cross site scripting. Journal of Computer Virology and "
 "Hacking Techniques.",
 "Chiasson, S., & van Oorschot, P. C. (2015). Quantifying the security advantage of password "
 "expiration policies. Designs, Codes and Cryptography.",
 "Clulow, J., Hancke, G. P., Kuhn, M. G., & Moore, T. (2006). So near and yet so far: "
 "Distance-bounding attacks in wireless networks. ESAS.",
 "Ding, Z., Duan, Q., & Wang, D. (2026). HP-OTP: One-time password scheme based on hardened "
 "password. IEEE Transactions on Dependable and Secure Computing.",
 "Ding, Z., & Wang, D. (2025). HTOTP: Honey time-based one-time passwords. IEEE Transactions on "
 "Information Forensics and Security.",
 "Drimer, S., & Murdoch, S. J. (2007). Keep your enemies close: Distance bounding against smartcard "
 "relay attacks. USENIX Security Symposium.",
 "Drimer, S., Murdoch, S. J., & Anderson, R. (2009). Optimised to fail: Card readers for online "
 "banking. Financial Cryptography and Data Security.",
 "Focardi, R., & Luccio, F. L. (2011). Guessing bank PINs by winning a Mastermind game. Theory of "
 "Computing Systems.",
 "Golle, P., & Wagner, D. (2007). Cryptanalysis of a cognitive authentication scheme. IEEE Symposium "
 "on Security and Privacy.",
 "Habib, H., Emami Naeini, P., Devlin, S., Oates, M., Swoopes, C., Bauer, L., Christin, N., & "
 "Cranor, L. F. (2018). User behaviors and attitudes under password expiration policies. SOUPS.",
 "Hancke, G. P., & Kuhn, M. G. (2005). An RFID distance bounding protocol. SecureComm.",
 "Herley, C., & van Oorschot, P. C. (2017). SoK: Science, security and the elusive goal of security "
 "as a scientific pursuit. IEEE Symposium on Security and Privacy.",
 "Hopper, N. J., & Blum, M. (2001). Secure human identification protocols. ASIACRYPT.",
 "Jannett, L., Mayer, A., Westers, M., Mladenov, V., Mainka, C., & Schwenk, J. (2026). The state of "
 "passkeys: Studying the adoption and security of passkeys on the web. USENIX Security Symposium.",
 "Just, M., & Aspinall, D. (2012). On the security and usability of dual credential authentication "
 "in UK online banking. ICITST.",
 "Kikuchi, H. (2025). Impact assessment of adversary-in-the-middle attack Evilginx bypassing 2FA. "
 "Lecture Notes in Networks and Systems.",
 "Kiljan, S., Simoens, K., De Cock, D., van Eekelen, M., & Vranken, H. (2016a). A survey of "
 "authentication and communications security in online banking. ACM Computing Surveys.",
 "Kiljan, S., Vranken, H., & van Eekelen, M. (2016b). Evaluation of transaction authentication "
 "methods for online banking. Future Generation Computer Systems.",
 "Kondracki, B., Amin Azad, B., Starov, O., & Nikiforakis, N. (2021). Catching transparent phish: "
 "Analyzing and detecting MITM phishing toolkits. ACM CCS.",
 "Krause, A., Suray, J., Schmüser, L., Oltrogge, M., Wiese, O., Golla, M., & Fahl, S. (2026). An "
 "analysis of the security, usability, and automation capabilities of password update processes on "
 "top-ranked websites. SOUPS.",
 "Lee, K., Kaiser, B., Mayer, J., & Narayanan, A. (2020). An empirical study of wireless carrier "
 "authentication for SIM swaps. SOUPS.",
 "Lyastani, S. G., Backes, M., & Bugiel, S. (2023). A systematic study of the consistency of "
 "two-factor authentication user journeys on top-ranked websites. NDSS.",
 "Makowski, J.-P., & Pöhn, D. (2023). Evaluation of real-world risk-based authentication at online "
 "services revisited: Complexity wins. ARES.",
 "Matzen, A., Ruffer, A., Byllemos, M., Heine, O., Papaioannou, M., & Choudhary, G. (2025). "
 "Challenges and potential improvements for passkey adoption: A literature review with a user study. "
 "Applied Sciences.",
 "Mourouzis, T., Wójcik, M., & Komninos, N. (2016). On the security evaluation of partial password "
 "implementations. arXiv:1701.00104 (hakemli venue yok).",
 "Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration "
 "revolution. Proceedings of the National Academy of Sciences.",
 "Olszewski, D., Lu, A., Crowder, A., Bennett, N., Layton, S., & Bhupathiraju, S. H. V. (2025). "
 "Reproducibility in applied security conferences: An 11-year review on artifacts and evaluation. "
 "ACM.",
 "Reaves, B., Scaife, N., Tian, D., Blue, L., Traynor, P., & Butler, K. R. B. (2016). Sending out an "
 "SMS: Characterizing the security of the SMS ecosystem with public gateways. IEEE Symposium on "
 "Security and Privacy.",
 "Şahin, S., & Li, F. (2021). Don't forget the stuffing! Revisiting the security impact of "
 "typo-tolerant password authentication. ACM CCS.",
 "Sheil, A., & Malone, D. (2022). Guessing PINs, one partial PIN at a time. Entropy.",
 "Ulqinaku, E., Assal, H., Abdou, A., Chiasson, S., & Čapkun, S. (2021). Is real-time phishing "
 "eliminated with FIDO? Social engineering downgrade attacks against FIDO protocols. USENIX Security "
 "Symposium.",
 "Wang, D., Zhang, Z., Wang, P., Yan, J., & Huang, X. (2016). Targeted online password guessing: An "
 "underestimated threat. ACM CCS.",
 "Wiefling, S., Jørgensen, P. R., Thunem, S., & Lo Iacono, L. (2022). Pump up password security! "
 "Evaluating and enhancing risk-based authentication on a real-world large-scale online service. ACM "
 "Transactions on Privacy and Security.",
 "Wiefling, S., Lo Iacono, L., & Dürmuth, M. (2019). Is this really you? An empirical study on "
 "risk-based authentication applied in the wild. IFIP SEC.",
 "Yan, Q., Han, J., Li, Y., Zhou, J., & Deng, R. H. (2014). Leakage-resilient password entry: "
 "Challenges, design, and evaluation. Computers & Security.",
 "Zhang, Y., Monrose, F., & Reiter, M. K. (2010). The security of modern password expiration: An "
 "algorithmic framework and empirical analysis. ACM CCS.",
]

for ref in REFS:
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.8)
    par.paragraph_format.first_line_indent = Cm(-0.8)
    par.paragraph_format.space_after = Pt(4)
    r = par.add_run(ref)
    r.font.size = Pt(10)

p("Kaynakça, literature.csv'de must_cite = yes işaretli 45 kayıt ile "
  "literature_refresh_2026-08.md'de eklenen 4 kayıttan oluşur; toplam %d kayıt." % len(REFS),
  italic=True, countit=False)

# ================================================================ KAYDET
doc.save(OUT)

# ---------------------------------------------------------------- rapor
order = []
totals = {}
for label, n in SEC:
    if label not in totals:
        totals[label] = 0
        order.append(label)
    totals[label] += n

print("Kaydedildi:", OUT)
print()
print("%-30s %s" % ("BOLUM", "KELIME (kaynak isaretleri haric)"))
for label in order:
    print("%-30s %d" % (label, totals[label]))
print("%-30s %d" % ("TOPLAM", sum(totals.values())))
govde = sum(v for k, v in totals.items() if k.startswith("§"))
print("%-30s %d" % ("GOVDE (§1-§10)", govde))
print()
print("Denklem sayisi:", EQ_COUNT[0])
print("[KAYNAK YOK] sayisi:", len(NOSRC))
for label, snippet in NOSRC:
    print("   ", label, "->", snippet)
