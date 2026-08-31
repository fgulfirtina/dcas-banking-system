# -*- coding: utf-8 -*-
"""
DCAS_taslak_TR.docx üretici — §3-§7 ilk taslak (Türkçe).
Metindeki her sayı bir kaynak dosyadan gelir ve [dosya, satır] biçiminde işaretlenir.
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DCAS_taslak_TR.docx")

doc = Document()

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(5)
st.paragraph_format.line_spacing = 1.0

for h, sz in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
    s = doc.styles[h]
    s.font.name = "Calibri"
    s.font.size = Pt(sz)
    s.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    s.font.bold = True

sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)

for _h, _b, _a in (("Heading 1", 10, 4), ("Heading 2", 8, 3), ("Heading 3", 6, 2)):
    _s = doc.styles[_h].paragraph_format
    _s.space_before = Pt(_b)
    _s.space_after = Pt(_a)


def H1(t):
    doc.add_heading(t, level=1)


def H2(t):
    doc.add_heading(t, level=2)


def H3(t):
    doc.add_heading(t, level=3)


def P(t):
    p = doc.add_paragraph()
    p.add_run(t)
    return p


def CENTER_BOLD(t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t)
    r.bold = True
    return p


def BUL(t):
    p = doc.add_paragraph(t, style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    return p


def FIG(placeholder, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(placeholder)
    r.bold = True
    r.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(3)
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rc = c.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.5)
    c.paragraph_format.space_after = Pt(10)


def TBL(caption, header, rows, widths=None):
    c = doc.add_paragraph()
    rc = c.add_run(caption)
    rc.bold = True
    rc.font.size = Pt(9.5)
    c.paragraph_format.space_after = Pt(3)

    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        pr = hdr[i].paragraphs[0].add_run(h)
        pr.bold = True
        pr.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(str(v))
            rr.font.size = Pt(9)
    if widths:
        for r_ in t.rows:
            for i, w in enumerate(widths):
                r_.cells[i].width = Cm(w)
    for r_ in t.rows:
        for c_ in r_.cells:
            for p_ in c_.paragraphs:
                p_.paragraph_format.space_after = Pt(1)
                p_.paragraph_format.space_before = Pt(1)
                p_.paragraph_format.line_spacing = 1.0
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def NOTE(t):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.italic = True
    r.font.size = Pt(9.5)
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(6)
    return p


# =====================================================================
# BAŞLIK
# =====================================================================
tp = doc.add_paragraph()
tr = tp.add_run("DCAS: bir çok faktörlü kimlik doğrulama şemasının ön-kayıtlı ölçümü")
tr.bold = True
tr.font.size = Pt(16)
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER

sp = doc.add_paragraph()
sr = sp.add_run(
    "Türkçe ilk taslak — YALNIZ §3–§7. §1, §2 ve §8–§10 ayrı turda yazılacaktır."
)
sr.italic = True
sr.font.size = Pt(10)
sp.alignment = WD_ALIGN_PARAGRAPH.CENTER

NOTE(
    "Çevirmen notu: metindeki her sayının yanında köşeli parantez içinde kaynak dosyası "
    "verilmiştir (ör. [b_sweep.csv, satır 2]). Bu işaretler çeviri sırasında tek tek "
    "doğrulanmak ve sonra silinmek üzere bırakılmıştır. Kaynağı bulunamayan sayı "
    "yazılmamıştır."
)

# =====================================================================
# §3
# =====================================================================
H1("3. DCAS şeması ve tehdit modeli")

H2("3.1 Şema")

P(
    "DCAS, zaman tabanlı tek kullanımlık bir kod (TOTP) ile kullanıcının kendi seçtiği "
    "gizli bir kelimeyi (TSW, transaction secret word) tek bir cevapta birleştiren çok "
    "faktörlü bir kimlik doğrulama şemasıdır. Yüksek riskli bir işlem — ölçtüğümüz "
    "gerçeklenmede para transferi — başlatıldığında sunucu rastgele bir challenge kuralı "
    "Q üretir. Q, TSW'den m karakterlik bir segment ile TOTP kodundan 6 − m hanelik bir "
    "segment ister. Q kullanıcıya HTTP yanıtında değil, e-posta ile bant dışı iletilir; "
    "kullanıcı iki segmenti zihninde birleştirip elde ettiği cevap R'yi HTTPS üzerinden "
    "gönderir; sunucu R'yi doğrular ve üçüncü başarısız cevaptan sonra hesabı kilitler "
    "[fig1_protocol.png, adım 1–6]."
)

P(
    "Şemanın güvenlik iddiası tek bir yapısal özelliğe dayanır: challenge bant dışı gider "
    "ve HTTP yanıtında hiçbir zaman geri dönmez [fig1_protocol.png, alt yazı], yani HTTPS "
    "kanalını ele geçirmiş ama posta kutusuna erişemeyen bir saldırgan hangi karakterlerin "
    "istendiğini bilmez. Bu çalışma şemayı önermiyor; gerçeklenmiş bir prototipe karşı bu "
    "iddianın ne kadarının ayakta kaldığını ölçüyor."
)

P(
    "Ölçtüğümüz gerçeklenmede m ∈ {2, 3, 4}'tür [attack_results.csv, mValues sütunu = "
    "\"2-3-4\"] ve sevk edilen segment politikası prefix/suffix, TSW uzunluğu L = 6'dır. "
    "Bu konfigürasyonda challenge uzayının büyüklüğü |Ω| = 24'tür [design_space.csv, "
    "PREFIX_SUFFIX / L=6 / m=agg satırı]. Kilitleme eşiği paketteki bütün koşumlarda 3'te "
    "sabittir [b_sweep.csv, lockout sütunu, altı satırın tamamı]."
)

FIG(
    "[FİGÜR 1 BURAYA — fig1_protocol.pdf]",
    "Şekil 1. DCAS protokol şeması. Challenge kuralı Q sunucuda üretilir (adım 2), "
    "e-posta ile bant dışı teslim edilir (adım 3, kesikli ok) ve HTTP yanıtında hiçbir "
    "zaman dönmez. Kullanıcı birleşik cevabı HTTPS üzerinden gönderir (adım 5); üç "
    "başarısız cevap hesabı kilitler (adım 6). Sevk edilen konfigürasyonda |Ω| = 24."
)

H2("3.2 Ölçülen savunma mekanizmaları")

P("Gerçeklenme üç savunmayı taşıyor; her biri bağımsız olarak açılıp kapatılabiliyor:")
BUL(
    "M1 — issuance bütçesi B: bir işlem için verilebilecek challenge sayısı B ile "
    "sınırlanır. Bütçeyi aşan istek reddedilir; ölçülen eşik tam olarak B = 3'tür "
    "[attack_results.csv, m1_budget_enforcement satırı, issuances_before_429 = 3, N = 1]."
)
BUL(
    "M1′ — yeniden gönderim idempotansı: aynı işlem için tekrar istenen challenge yeni "
    "bir kural üretmez. On bir yeniden gönderim tek bir farklı kural verdi "
    "[attack_results.csv, m1p_resend_idempotent satırı, distinct_rules_from_resend = 1, "
    "N = 11]."
)
BUL(
    "M2 — TSW rotasyonu: r başarılı kullanımdan sonra TSW değiştirilir "
    "[attack_results.csv, collector_M2_ON_r* satırları, r sütunu]."
)

H2("3.3 Tehdit modeli")

P(
    "Üç saldırgan kolu tanımlıyoruz. Kollar gözlem yeteneğine göre sıralıdır; her kol bir "
    "öncekinin yeteneklerini kapsar."
)

TBL(
    "Tablo 1. Tehdit modeli: saldırgan kolları ve Şekil 1'in hangi adımlarına eriştikleri.",
    ["Kol", "Yetenek", "Erişilen adımlar", "Pakette karşılığı"],
    [
        ["A1 (kör)", "Yalnız HTTPS kanalı; challenge kuralını hiç görmez", "1, 5",
         "coverage.csv (A1 kolu); doğrudan koşulmadı, ölçülen p'den türetildi"],
        ["A2 (posta kutusu)", "A1 + posta kutusunu okuyabilir, teslim edilen Q'yu görür",
         "1, 3, 5",
         "local_relay.csv, rate_enforced_attack.csv, injected_delay_attack.csv, "
         "r8_second_point_attack.csv"],
        ["A3 (oracle)", "A2 + üretilen kuralı doğrudan sorgulayabilir", "1, 2, 3, 5",
         "attack_results.csv, b_sweep.csv"],
    ],
    widths=[2.2, 5.4, 2.0, 6.4],
)

P(
    "Bir ölçüm sınırını baştan koymak gerekiyor. A2 ve A3'ün \"kuralı oku\" bacağı gerçek "
    "bir IMAP çekmesi değil, deney oracle'ıdır (GET /api/test/issued-rule) "
    "[deviations.md S4]. Gerçek bir saldırganın okuma maliyeti en az bu HTTPS isteği "
    "kadardır — bir IMAP yoklamasının bir aralığı, bir bağlantısı ve bir çekmesi vardır — "
    "dolayısıyla bu paketin ölçtüğü bütün issuance bütçeleri gerçek bir A2 saldırganının "
    "bütçesinin üst sınırıdır ve gerçek bütçe daha küçüktür [deviations.md S4]."
)

P(
    "Tam senkron ortadaki-saldırgan (AiTM) sınıfını kapsam dışı bırakmıyoruz; nereye "
    "düştüğünü söylüyoruz. Yazılım tabanlı hiçbir şema bu sınıfa direnemez: saldırgan "
    "kullanıcıyı gerçek zamanlı olarak vekillendirdiğinde hem challenge hem cevap geçerli "
    "bir oturumun içinden geçer. Direnç, protokolün kendisinde değil, kanal bağlamada "
    "(FIDO2) veya işlem bağlamada (WYSIWYS) aranmak zorundadır. Bu sınıfın vahşi doğada "
    "yaygın ve ticarileşmiş olduğu ölçülmüştür (Kondracki vd., 2021); kanal bağlamanın da "
    "koşulsuz olmadığı gösterilmiştir (Ulqinaku vd., 2021; Catalano vd., 2025) "
    "[literature.csv, aile D ve E]."
)

# =====================================================================
# §4
# =====================================================================
H1("4. Yöntem: ön-kayıt protokolü ve ölçüm koşum takımı")

P(
    "Bu bölüm normalden uzundur. Çalışmanın ayrıştırıcı yanı ölçülen sayılar değil, "
    "sayıların hangi sırayla üretildiğidir: her öngörü, ilgili gözlem var olmadan önce "
    "yazıldı ve commit'lendi; sonra koşuldu; sonra karşılaştırıldı."
)

H2("4.1 Ön-kayıt protokolü")

P(
    "Her deney önce bir tahmin dosyası olarak yazıldı. Bu dosya, koşulacak her hücrenin "
    "konfigürasyonunu (kol, segment politikası, L, m, |Ω|, savunma modu), ölçülecek "
    "metriği ve o metrik için öngörülen değeri, öngörüyü üreten ifadeyle birlikte taşır "
    "(örneğin P = 1 − (1 − 1/|Ω|)^N). Dosya commit'lendikten sonra koşum başlatıldı ve "
    "gözlem ayrı bir commit olarak yazıldı. Ön-kayıt iddiasının kanıtı commit sırasıdır."
)

P(
    "Commit sırasının kanıt sayılabilmesi, kaydın sonradan yeniden yazılmamasına bağlıdır. "
    "Üç mekanizma bunu sağlar: kayıt ayrı bir dizinde tutulur ve analysis/prereg_guard.py "
    "bu dizine --force ile bile yazmayı reddeder; figür üretim hedefi hiçbir ön-kayıt "
    "üretecini çağırmaz; ve dosyaların taşınmadan önceki ile sonraki git blob kimlikleri "
    "aynıdır, yani baytlar aynı bayttır [preregistration/README.md, blob tablosu, beş "
    "kayıt için birebir eşleşme]."
)

TBL(
    "Tablo 2. Ön-kayıt commit zinciri. \"Aradaki süre\", öngörünün commit'lenmesi ile "
    "gözlemin commit'lenmesi arasında geçen süredir.",
    ["Kayıt", "Ön-kayıt commit'i", "Gözlem commit'i", "Aradaki süre"],
    [
        ["predictions.csv (Faz 3, 178 hücre)",
         "f27599e → 9e46967, 2026-07-31 19:08:16", "133e695, 23:11:17", "4 sa 03 dk"],
        ["predictions_phase4.csv (out-of-sample)",
         "40ff0a3, 2026-08-01 09:15:10", "aaaebe6, 09:30:50", "15 dk 40 sn"],
        ["predictions_bsweep.csv (Deney A)",
         "9e2b5c4, 2026-08-11 20:18:50", "fd7f3b6, 21:55:13", "1 sa 36 dk"],
        ["predictions_localrelay.csv (Deney B)",
         "fe0bdb9, 2026-08-11 21:59:19", "gözlemler bu dalda commit'li", "—"],
        ["predictions_rate_enforced.csv (Deney C)",
         "07e975c, 2026-08-13 00:39:03 (+ f737f81, gözlem öncesi tadilat)",
         "fe5222d, 11:54:07", "11 sa 14 dk"],
        ["predictions_injected_delay.csv (D2 kapanışı)",
         "740dd2d, 2026-08-13", "2a162c6", "—"],
        ["predictions_r8_second_point.csv (R8 ikinci nokta)",
         "32a2f37, 2026-08-14", "r8_second_point_attack.csv, sonra", "—"],
    ],
    widths=[4.6, 5.6, 3.4, 2.4],
)
NOTE("Kaynak: preregistration/README.md, commit tablosu ve tam commit kimlikleri listesi.")

P(
    "Son iki kayıt kasıtlı olarak bir gözlemin ardından gelir. Bu iki deneyde öngörünün "
    "girdisi olan pencere kapasitesi N hesaplanmıyor, ölçülüyor (bkz. §6.3); dolayısıyla "
    "kapasite koşumu önce gelmek, saldırı koşumu ise sonra gelmek zorundadır. Her iki "
    "durumda da öngörü, tek bir saldırı denemesi var olmadan önce commit'lendi "
    "[preregistration/README.md, ilgili satırlar; deviations.md D2 STEP 2 ve R8 ikinci "
    "nokta]."
)

H2("4.2 Kaydın kendi sınırları")

P(
    "\"Ön-kayıt\" kelimesinin taşıdığı iddia, elimizdeki kaydın taşıyabileceğinden büyük "
    "olabilir. Bu nedenle sınırları kaydın kendisinden alıyoruz:"
)
BUL(
    "Üçüncü taraf zaman damgası yok. Bütün damgalar tek bir tarafın kendi saatindeki "
    "lokal commit'leridir; push makbuzu, OSF/Zenodo kaydı veya OpenTimestamps mührü "
    "yoktur [preregistration/README.md, \"Known limits of this record\"]. Lokal commit "
    "sırası, \"ön-kayıt\" kelimesinin ima ettiğinden zayıf bir kanıttır."
)
BUL(
    "Faz-4 penceresi 15 dakika 40 saniyedir [preregistration/README.md, commit tablosu] "
    "ve paketin tek gerçek out-of-sample doğrulaması bu penceredir."
)
BUL(
    "Bir hücreyi ön-kaydetmek onu koşmak değildir. Faz-3'ün 178 ön-kayıtlı hücresinin "
    "18'i koşuldu, 1'i kısmen koşuldu, 159'u düşürüldü [coverage.csv, status sütunu, 178 "
    "satır]. Ayrıntılı kapsam muhasebesi §4.6'dadır."
)
BUL(
    "Skorlama kuralı (§4.3) ve test edilen ikili (§6.6) kayıttan sonra değişti; ikisi de "
    "etkileriyle birlikte ilan edilmiştir [deviations.md R1 ve R8]."
)

H2("4.3 Uyum ölçütü")

P(
    "Her gözlenen oran için %95 Wilson güven aralığı hesaplanır. Bir hücre, ön-kayıtlı "
    "öngörü bu aralığın içinde kalıyorsa MATCH, kalmıyorsa MISMATCH sayılır: "
    "ci_low − ε ≤ P_öngörülen ≤ ci_high + ε, ε = 1e−9 [EVIDENCE_INDEX.md, \"Conventions "
    "used throughout\"]."
)

P(
    "ε toleransı ön-kayıt commit'inde yoktu; gözlem commit'inde eklendi ve bunu burada "
    "beyan ediyoruz [deviations.md R1]. Gerekçesi aritmetiktir: başarı sayısı deneme "
    "sayısına eşitken Wilson üst sınırı matematiksel olarak tam 1.0'dır, ama float64'te "
    "n'e bağlı olarak 0.9999999999999999 değerlendirilir — n = 300 ve n = 10 000'de "
    "görünür, n = 1000'de görünmez [deviations.md R1, üç satırlık doğrulama]. 1e−9, "
    "raporlanan altı ondalıklı hassasiyetin yedi mertebe altındadır ve gerçek bir farkı "
    "maskeleyemez. Ancak ön-kayıt disiplini iddia eden bir pakette skorlama kuralının "
    "kayıttan sonra değişmesi kendi başına bildirilmesi gereken bir şeydir ve etkisi tek "
    "bir satırdadır: Deney A'nın B = UNLIMITED satırı, ε olmadan MISMATCH, ε ile MATCH "
    "olur [deviations.md R1, etki tablosu]. Deney A'nın bilgi taşıyan beş satırı ε'dan "
    "tümüyle bağımsız olarak MATCH'tir (§6.4)."
)

H2("4.4 Saldırgan modülleri ve kontrol hücreleri")

P(
    "Koşum takımı, gerçeklenmiş prototipe HTTP üzerinden bağlanan ayrı bir süreçtir "
    "(attack-harness/harness.py). Beş saldırgan modülü kullanıldı [attack_results.csv, "
    "attacker sütunu]: Shopping_new_txn, her denemede yeni bir işlem başlatarak taze "
    "challenge kuralları toplar ve elverişli bir kural görene kadar hiç cevap göndermez; "
    "ReplayAttacker, daha önce gözlemlenmiş bir cevabı yeniden gönderir; "
    "BruteForceAttacker, taze bir kullanıcı üzerinde deneme başına üç sayısal tahmin "
    "yapar; CollectorAttacker, ardışık oturumları gözleyip TSW'nin erişilebilir pozisyon "
    "kümesini kurtarmaya çalışır ve ilk başarılı canlı kimlik doğrulamaya kadar gereken "
    "gözlem sayısını (E[k]) ölçer; ResendShopping ise M1′ idempotansını sınar."
)

P(
    "Koşum takımının kendisi iki kontrol hücresiyle doğrulanır. Pozitif kontrol 200 "
    "denemede 200 başarı verdi, yani 1.000 [attack_results.csv, control_positive satırı; "
    "%95 GA 0.981154–1.0]; yapısal olarak başarısız olması gereken negatif kontrol 200 "
    "denemede 0 başarı verdi, yani 0.000 [attack_results.csv, control_negative satırı; "
    "%95 GA 0.0–0.018846]. İkisi de ön-kayıtlı beklentileriyle uyumludur "
    "[tableA1_calibration.csv, ilk iki satır]."
)

H2("4.5 Ölçüm ortamları")

P(
    "A2 kolunun bütün sayıları bir teslim gecikmesine bağlıdır, dolayısıyla ortamın "
    "kendisi bir ölçüm parametresidir. Üç ortam kullanıldı:"
)
BUL(
    "local_sink — loopback üzerinde çalışan bir SMTP alıcısı. Ölçülen teslim gecikmesi "
    "medyanı 6 ms'dir [local_relay_latency.csv, p50_ms = 6, N = 100]."
)
BUL(
    "public_smtp — gerçek bir kamu sağlayıcısı (smtp.gmail.com:587). Ölçülen teslim "
    "gecikmesi medyanı 2.023 s, tur süresi medyanı 2.223 s'dir "
    "[rate_enforced_windows.csv, public_smtp'nin geçerli 8 penceresi]."
)
BUL(
    "local_sink_injected_delay — loopback alıcısı, ama teslim gecikmesi sunucu tarafında "
    "javaMailSender.send() çağrısının içine 2131 ms olarak enjekte edilerek "
    "[injected_delay_windows.csv, injected_delay_ms = 2131]. Bu ortam bir ikamedir, bir "
    "kamu relay'i ölçümü değildir; niteliği ve geçerlilik kontrolü §6.6'dadır "
    "[injected_delay_PROVENANCE.md; deviations.md D2]."
)

P(
    "Bütün zamanlama ölçümleri 90 saniyelik gerçek duvar saati pencereleri üzerinde "
    "yapıldı; 90 s, şemanın TOTP penceresidir [rate_enforced_windows.csv, "
    "window_seconds = 90.0]."
)

H2("4.6 Kapsam muhasebesi")

P(
    "Kaç hücrenin ön-kaydedildiği ile kaç hücrenin koşulduğu farklı sayılardır ve ikisi de "
    "metinde bulunmak zorundadır."
)

TBL(
    "Tablo 3. Kapsam muhasebesi.",
    ["Küme", "Sayı", "Kaynak"],
    [
        ["Faz-3'te ön-kaydedilen hücre", "178", "coverage.csv, satır sayısı"],
        ["Bunlardan koşulan (RUN)", "18", "coverage.csv, status = RUN"],
        ["Bunlardan kısmen koşulan (PARTIAL)", "1", "coverage.csv, status = PARTIAL"],
        ["Bunlardan düşürülen (DROPPED)", "159", "coverage.csv, status = DROPPED"],
        ["Düşürülenlerden gerekçesi yalnızca \"(time)\" olan", "74", "deviations.md S3"],
        ["coverage.csv'nin kapsamadığı, koşulmuş ek hücre "
         "(Faz 4: 4, Deney A: 6, Deney B: 3)", "13", "deviations.md S3"],
        ["Kalibrasyon tablosunda raporlanan hücre "
         "(yukarıdaki 18 RUN + 1 PARTIAL = 19, artı 178'e dahil olmayan iki "
         "out-of-sample Faz-4 hücresi: r = 4 ve r = 7)", "21",
         "tableA1_calibration.csv, satır sayısı"],
    ],
    widths=[7.6, 1.8, 6.6],
)

P(
    "İki okuma hatasını baştan kapatıyoruz. \"178 hücre ön-kaydedildi\" cümlesini "
    "çalışmanın boyutu diye okumak boyutu 159 hücre şişirir; coverage.csv'yi paketin "
    "kapsamı diye okumak ise koşulmuş 13 hücreyi dışarıda bırakır [deviations.md S3]. İki "
    "sayı birlikte durmak zorundadır. Düşürülen hücrelerin gerekçeleri coverage.csv'nin "
    "reason sütununda satır satır kayıtlıdır; en sık iki gerekçe, hücrenin ölçülen bir p "
    "değerinden türetilebilir olması ve zamandır."
)

H2("4.7 Sapma kaydı yöntemi")

P(
    "Her gözlem dosyası kendi ön-kayıt dosyasına karşı alan alan karşılaştırıldı: "
    "b_sweep.csv ↔ predictions_bsweep.csv (B üzerinden), local_relay.csv ↔ "
    "predictions_localrelay.csv (ω üzerinden), comparison_phase4.csv ↔ "
    "predictions_phase4.csv (hücre üzerinden) ve attack_results.csv ↔ predictions.csv "
    "(coverage.csv üzerinden, 178 hücrenin tamamı). Skorlama kodu, koşucu betikler ve "
    "üreteçler de ön-kayıt commit'indeki hâllerine karşı karşılaştırıldı; bulunan her şey "
    "— temiz çıkan kontroller dâhil — kayda geçirildi [deviations.md, \"Method\" bölümü ve "
    "\"Checked and clean\" listeleri]. Sapmalar üç sınıftadır: D, kaydedilmiş bir değerden "
    "ayrılma; R, kayıttan sonra değiştirilen bir kural veya enstrüman; S, kapsam veya "
    "raporlama boşluğu. Kayıt 3 D, 9 R ve 6 S maddesi taşıyor [deviations.md, madde "
    "başlıkları]; özeti §6.7'dedir."
)

# =====================================================================
# §5
# =====================================================================
H1("5. Challenge uzayının analitik modeli")

H2("5.1 Sevk edilen konfigürasyonda |Ω|")

P(
    "Bir challenge kuralı iki bağımsız seçimden oluşur: kaç karakter isteneceği (m) ve "
    "hangi pozisyonların isteneceği (segment). Sevk edilen konfigürasyonda — "
    "prefix/suffix, L = 6 — segment seçimi her m değeri için 8 farklı kural verir "
    "[design_space.csv; PREFIX_SUFFIX/6/2, /6/3 ve /6/4 satırlarının omega sütunu, üç "
    "satırda da 8]. m üç değerden birini aldığı için toplam kural sayısı"
)
CENTER_BOLD("|Ω| = 3 × 2 × 2 × 2 = 24")
P(
    "olur [design_space.csv, PREFIX_SUFFIX/6/agg satırı, omega = 24]. Entropi cinsinden: "
    "segment seçimi tam 3.00 bit, m rastgelelemesi 1.58 bit, toplam 4.58 bit "
    "[fig2_entropy_budget.png, alt çubuğun ayrışımı]. Yani dinamik sorgu mekanizmasının — "
    "\"her işlemde farklı karakterler istenmesi\" fikrinin — tek başına katkısı tam 3.00 "
    "bittir; m'nin de rastgelelenmesiyle birlikte 4.58 bite çıkar."
)

H2("5.2 Eş. 12'nin 140 değeri gerçeklenen sisteme uymuyor")

P(
    "Şemanın analitik tanımı challenge uzayını 140 olarak veriyor; 140, ikilik tabanda "
    "7.13 bittir [fig2_entropy_budget.png, üst çubuk]. Bu değer gerçeklenen sistemin "
    "hiçbir konfigürasyonuna karşılık gelmiyor: design_space.csv'ye göre 140, contiguous "
    "politikada ve L = 8'de elde edilen değerdir, gerçeklenen tasarımda ise contiguous "
    "politikada L = 6 ve m ∈ {2, 3, 4} için kapasite 92'dir [design_space.csv, "
    "CONTIGUOUS/8/agg ve CONTIGUOUS/6/agg satırları, omega = 140 ve 92]."
)

TBL(
    "Tablo 4. Challenge entropi bütçesi. Üç satır aynı konfigürasyonun aşamaları değildir; "
    "politika ve L birlikte değişmektedir.",
    ["Neye karşılık geliyor", "Politika, L", "|Ω|", "bit"],
    [
        ["Eş. 12'nin iddia ettiği", "contiguous, L = 8", "140", "7.13"],
        ["Gerçeklenen tasarım, m ∈ {2,3,4}", "contiguous, L = 6", "92", "6.52"],
        ["Sevk edilen konfigürasyon", "prefix/suffix, L = 6", "24", "4.58"],
    ],
    widths=[6.4, 4.0, 2.2, 2.2],
)
NOTE(
    "Kaynak: design_space.csv (omega sütunu, agg satırları); bit değerleri "
    "fig2_entropy_budget.png. Tabloyu bir bozulma merdiveni gibi okumamak gerekir: "
    "140 → 92 farkı bir L farkıdır (8 → 6), 92 → 24 farkı bir politika farkıdır "
    "(contiguous → prefix/suffix). Şekil 2'nin üç çubuğu bu iki değişkeni aynı anda "
    "değiştirdiği için, aradaki toplam fark tek başına analitik iddiaya yüklenemez."
)

FIG(
    "[FİGÜR 2 BURAYA — fig2_entropy_budget.pdf]",
    "Şekil 2. Challenge entropi bütçesi. İddia edilen 140 (7.13 bit), gerçeklenen tasarım "
    "92 (6.52 bit) ve sevk edilen konfigürasyon 24 (4.58 bit). Alt çubuk sevk edilen 4.58 "
    "biti kaynaklarına ayırır: segment seçimi 3.00 bit, m rastgelelemesi 1.58 bit."
)

H2("5.3 Tasarım uzayı ve ölü karakterler")

P(
    "Sunucu, açılışta 36 satırlık bir tasarım uzayı tablosu üretir: her (politika, L, m) "
    "üçlüsü için |Ω|, erişilebilir pozisyon kümesinin büyüklüğü, ölü karakter sayısı ve "
    "TSW desteğini kurtarmak için gereken beklenen gözlem sayısı E[k] [design_space.csv, "
    "36 satır]. Bu tablo bir ölçüm değil, çalışan gerçeklenme üzerinde yapılan bir "
    "aritmetiktir. Tablodan çıkan yapısal bulgu şudur: prefix/suffix politikasında "
    "segment seçiciler "
    "yalnızca kelimenin başından veya sonundan k karakter döndürdüğü için ortadaki "
    "pozisyonlara hiçbir kural erişemez. m'nin alabildiği en büyük değer m_max = 4 "
    "olduğundan, L > 2·m_max olan her karakter hiçbir challenge'da istenmez:"
)
CENTER_BOLD("ölü karakter sayısı = max(0, L − 2·m_max),  yalnızca prefix/suffix altında")
P(
    "Kural politikaya koşulludur ve pakette ölçülmüştür: prefix/suffix L = 10'da 2 ölü "
    "karakter vardır, contiguous L = 10 ve arbitrary L = 10'da sıfır [design_space.csv, "
    "agg satırları, deadChars sütunu: PREFIX_SUFFIX/10 → 2, CONTIGUOUS/10 → 0, "
    "ARBITRARY/10 → 0]. Contiguous ve arbitrary seçiciler bütün pozisyonlara "
    "erişebildikleri için bu politikalarda ölü karakter yoktur [fig3_design_space.png, "
    "panel (b)]."
)

P(
    "Aynı yapının ikinci görünümü, uzun TSW'lerin prefix/suffix altında hiçbir şey "
    "kazandırmamasıdır: L = 8 ve L = 10 aynı |Ω| = 24 ve aynı E[k] = 8.99 değerlerini "
    "verir [design_space.csv, PREFIX_SUFFIX/8/agg ve /10/agg satırları, omega = 24, "
    "ekFunctional = 8.9900]. Şekil 3(a)'da bu iki nokta üst üste düşmektedir."
)

FIG(
    "[FİGÜR 3 BURAYA — fig3_design_space.pdf]",
    "Şekil 3. Tasarım uzayı. (a) İki güvenlik ekseninde konfigürasyonlar: yatayda "
    "challenge uzayı |Ω| (büyük = shopping'e daha dayanıklı), dikeyde TSW desteğini "
    "kurtarmak için gereken gözlem sayısı E[k] (büyük = sırrın ömrü daha uzun). Sevk "
    "edilen konfigürasyon (kesikli daire) her iki eksende de en kötü noktadadır. "
    "Prefix/suffix serisinde L = 8 ve L = 10 aynı noktaya düşmektedir. (b) Erişilebilir "
    "TSW pozisyonlarının haritası: prefix/suffix L = 10'da iki pozisyon hiçbir "
    "challenge'da istenmez; contiguous ve arbitrary altında bütün pozisyonlar "
    "erişilebilirdir."
)

# =====================================================================
# §6
# =====================================================================
H1("6. Ampirik sonuçlar")

H2("6.1 Ön-kayıt ve uyum ölçütü")

P(
    "Kalibrasyon tablosunda 21 hücre skorlandı. Bu 21, iki farklı kümenin toplamıdır ve "
    "“178'in 21'i koşuldu” diye okunmamalıdır: 178 ön-kayıtlı Faz-3 hücresinin "
    "19'u koşuldu (18 RUN + 1 PARTIAL) [coverage.csv, status sütunu], tabloya bir de "
    "178'e dahil OLMAYAN iki out-of-sample Faz-4 hücresi (r = 4 ve r = 7) eklenir "
    "[predictions_phase4.csv]; 21 − 2 = 19. Ön-kayıtlı öngörü, gözlemin %95 Wilson "
    "aralığı içinde 18 hücrede kaldı [table2_summary.csv, ilk satır: cells = 21, "
    "agreed = 18]. Anlaşmazlıkların üçü de aynı ailededir: M2 rotasyon collector "
    "hücreleri r = 2, 3 ve 5 [tableA1_calibration.csv, verdict = MISMATCH olan üç satır]."
)

P(
    "Bağımsızlık dereceleri hücreden hücreye değiştiği için dört ayrı satır olarak "
    "raporluyoruz ve bunlardan birinin bir test olmadığını açıkça işaretliyoruz."
)

H2("6.2 Kalibrasyon özeti")

TBL(
    "Tablo 5. Kalibrasyon özeti. \"Test sayılır mı\" sütunu, satırdaki uyumun bir "
    "doğrulama olarak okunup okunamayacağını söyler.",
    ["Aşama", "Hücre", "Uyuşan", "Bağımsızlık", "Test sayılır mı"],
    [
        ["Ön-kayıtlı model, kalibrasyon hücrelerinin tamamı "
         "(178'in koşulan 19'u + 178'e dahil olmayan 2 Faz-4 hücresi)", "21", "18",
         "ön-kayıtlı", "evet"],
        ["Düzeltilmiş M2 modeli, aynı hücreler", "21", "21",
         "YOK — yapı gereği", "HAYIR"],
        ["Out-of-sample: düzeltilmiş M2, r = 4 ve r = 7", "2", "2",
         "out-of-sample", "evet"],
        ["Out-of-sample denemeler, in-sample parametre: enjekte gecikmeli A2 kazanma "
         "oranları, ω = 24 / 140 / 1700", "3", "3", "kısmi", "evet (zayıf)"],
    ],
    widths=[6.0, 1.4, 1.6, 3.0, 2.8],
)
NOTE("Kaynak: table2_summary.csv, dört satırın tamamı.")

P(
    "İkinci satırın ne olduğunu ayrıca söylemek gerekiyor, çünkü bu satır bir sonuç "
    "değildir. Düzeltilmiş M2 modeli tam olarak bu hücrelerden türetildi; dolayısıyla "
    "onlara uyması tanım gereğidir, kanıt değildir. table2_summary.csv bu satırı "
    "\"in-sample fit, not an independent result\" ve counts_as_a_test = no olarak "
    "işaretler [table2_summary.csv, ikinci satırın note ve counts_as_a_test sütunları]; "
    "biz de bu satırı hiçbir yerde bir doğrulama olarak alıntılamıyoruz. Bilgi taşıyan "
    "satırlar birinci, üçüncü ve dördüncü satırlardır."
)

P(
    "Üçüncü satır, paketin hem öngörüde hem parametrede bağımsız tek doğrulamasıdır: "
    "r = 4 ve r = 7 noktaları düzeltmeyi türetmekte kullanılmadı ve ayrı bir commit'te "
    "ön-kaydedildi [table2_summary.csv, üçüncü satır; preregistration/README.md, 40ff0a3]. "
    "Dördüncü satırda denemeler bağımsızdır ama parametre değildir: N = 41, aynı oturumun "
    "kapasite pencerelerinden gelmektedir [table2_summary.csv, dördüncü satırın "
    "independence sütunu]."
)

H2("6.3 Dört model hatası")

P(
    "Dört ön-kayıtlı model ayakta kalmadı. Dördü de burada, nedenleriyle birlikte "
    "raporlanmaktadır; hiçbiri kayıttan çıkarılmamıştır. Ama dördü aynı biçimde "
    "çürümedi ve bunları tek bir “dört öngörü tutmadı” cümlesinde birleştirmek ikincisini "
    "olduğundan güçlü gösterir. Üçü (1, 3 ve 4) doğrudan bir GÖZLEMLE yanlışlandı: veri "
    "geldi ve model yanlış çıktı. İkincisi (§6.3.2) bir gözlemle DEĞİL, KODUN "
    "İNCELENMESİYLE çürüdü: Deney B'nin üç hücresi de o sırada ön-kayıtlı değerleriyle "
    "MATCH gelmişti ve düzeltme, ω = 1700 hücresini MATCH'ten MISMATCH'e çevirdi — yani "
    "uyuşmazlığı açıklamadı, yarattı. Bir gözlemle yanlışlanmış model SINANMIŞTIR; kod "
    "incelemesiyle geri çekilen model yeniden TÜRETİLMİŞTİR ve o sırada eldeki veri onunla "
    "uyumluydu. İkinci hata böylece uygulama olarak paketin lehine, KANIT olarak ise "
    "dördünün en zayıfıdır [model_corrections.md §8.5: ilgili hücre modeli zaten "
    "ayırt edemiyordu]."
)

P(
    "İlk üçünün nedeni kodda tespit edildi ve mekaniktir — sonradan uydurulmuş bir "
    "açıklama değildir. Birinci hatada rotasyon sayacının hangi olayla arttığı; ikinci ve "
    "üçüncü hatada saldırganın bir örneklem için hangi maliyetleri ödediği yanlış "
    "modellenmişti. Dördüncü hata için aynı şey söylenemez ve söylemiyoruz: aday nedenler "
    "listelenmiş, hiçbiri ayrılamamıştır. Dört düzeltmenin de gözlemden SONRA yapıldığını "
    "açıkça beyan ediyoruz; üçü post-hoc'tur ve bu hâliyle işaretlidir "
    "[model_corrections.md §1, §8 ve §9 giriş paragrafları], yalnızca birincisinin "
    "out-of-sample doğrulaması vardır."
)

TBL(
    "Tablo 6. Dört model hatası.",
    ["#", "Ön-kayıtlı öngörü", "Gözlem", "Tespit edilen mekanizma", "Düzeltme",
     "Out-of-sample doğrulama"],
    [
        ["1", "P(K ≤ r): r=2 → 0.335, r=3 → 0.614, r=5 → 0.888",
         "0.000 / 0.332 / 0.790",
         "Saldırganın kendi başarılı kimlik doğrulaması da bir başarılı DCAS "
         "tamamlanmasıdır ve bir rotasyon slotu tüketir",
         "P(K ≤ r − 1)", "VAR — r = 4 ve r = 7"],
        ["2", "N_pencere = T / T_teslim = 15000",
         "Deney B hücreleri modeli ayırt edemedi; hata kod incelemesiyle bulundu",
         "Her örneklem bir de HTTP gidiş-dönüşü maliyeti öder; teslim istekten hızlı "
         "olduğunda bağlayıcı kısıt istektir",
         "N = T / max(T_teslim, T_rtt) = 6914", "yok"],
        ["3", "N = 6914, buradan P(ω=1700) = 0.982893",
         "38/50 = 0.760, %95 GA [0.625871, 0.857027]",
         "Örneklem başına maliyet bacakların toplamıdır, en büyüğü değil; ölçülen "
         "kapasite 1918, hesaplanan 6914",
         "N ölçülür, hesaplanmaz", "yok"],
        ["4", "Kendi oturumunun ölçülen kapasitesinden N = 2479, buradan P = 0.767453",
         "32/50 = 0.640, %95 GA [0.501408, 0.758614]",
         "Ayrıştırılamadı; aday nedenler listelendi",
         "İddia geri çekildi", "—"],
    ],
    widths=[0.8, 3.2, 2.8, 4.2, 2.8, 2.0],
)
NOTE(
    "Kaynaklar, satır sırasıyla: (1) model_corrections.md §1–§4 ve "
    "tableA1_calibration.csv; (2) model_corrections.md §8.1–§8.4; (3) "
    "model_corrections.md §9.2–§9.5 ve rate_enforced_attack.csv, ω = 1700 satırı; "
    "(4) deviations.md R8 ikinci nokta ve r8_second_point_attack.csv, ω = 1700 satırı."
)

H3("6.3.1 Birinci hata: rotasyon bütçesi r değil r − 1")

P(
    "Ön-kayıtlı model, saldırganın rotasyondan önce TSW desteğini kurtarma olasılığını "
    "P(K ≤ r) olarak veriyordu; K, desteğin bütün pozisyonlarının görülmesine kadar geçen "
    "oturum sayısıdır. Gözlem başka bir eğriyi izledi: r = 2'de 0.000 "
    "[attack_results.csv, collector_M2_ON_r2, 0/500], r = 3'te 0.332 "
    "[attack_results.csv, collector_M2_ON_r3, 166/500] ve r = 5'te 0.790 "
    "[attack_results.csv, collector_M2_ON_r5, 395/500]. Bu değerler P(K ≤ r) ile değil, "
    "P(K ≤ r − 1) ile örtüşüyordu [model_corrections.md §2]."
)

P(
    "Mekanizma kodda bulundu. TswRotationService.recordSuccessfulUse, HER başarılı DCAS "
    "tamamlanmasında kullanıcının sayacını artırır ve sayaç r'ye ulaştığında rotasyon "
    "zorlanır. Saldırganın kendi sahte kimlik doğrulaması da başarılı bir DCAS "
    "tamamlanmasıdır; dolayısıyla saldırgan desteği r − 1 gözlemde kurtarmak, r'nci slotu "
    "de sahte işlem için harcamak zorundadır [model_corrections.md §3]. Büyük r'de "
    "düzeltme görünmez olur, çünkü kurtarma dağılımı doymuştur — r = 10 hücresinin "
    "düzeltilmemiş öngörüyle de uyumlu çıkmasının nedeni budur [model_corrections.md §4]."
)

P(
    "Bu düzeltmenin, paketteki dört düzeltme içinde out-of-sample doğrulaması olan tek "
    "düzeltme olması önemlidir. Düzeltilmiş formül, onu türetmekte KULLANILMAMIŞ iki "
    "noktada — r = 4 ve r = 7 — ayrı bir commit'te ön-kaydedildi, sonra koşuldu ve ikisi "
    "de uyumlu çıktı: r = 4'te gözlenen 0.648 [%95 GA 0.605153–0.688590] karşısında öngörü "
    "0.60979; r = 7'de gözlenen 0.934 [%95 GA 0.908760–0.952622] karşısında öngörü 0.94144 "
    "[comparison_phase4.csv, ilk iki satır]."
)

H3("6.3.2 İkinci ve üçüncü hata: A2 örneklem bütçesi")

P(
    "İkinci hata şu varsayımdaydı: A2 saldırganının hızını yalnızca teslim gecikmesi "
    "belirler, yani N = T_pencere / T_teslim. Loopback ortamında ölçülen teslim gecikmesi "
    "6 ms [local_relay_latency.csv, p50_ms = 6], HTTP gidiş-dönüşü ise 0.0130164 s'dir "
    "[model_corrections.md §7.1]; teslim, cevapladığı istekten 2.2 kat hızlıdır, "
    "dolayısıyla bağlayıcı kısıt istektir. Düzeltilmiş form N = T / max(T_teslim, T_rtt) = "
    "6914, ön-kayıtlı 15000 yerine [model_corrections.md §8.4]."
)

P(
    "Bu hatayı bir gözlem bulmadı; kodun incelenmesi buldu. Deney B'nin üç hücresi de "
    "ön-kayıtlı değerleriyle uyumlu çıkmıştı (1.0 / 1.0 / 0.999853 karşısında 1000/1000, "
    "1000/1000 ve 300/300) [local_relay.csv, üç satır]. Nedeni, hücrenin modeli "
    "sınayamamasıdır: koşucu hiçbir hız sınırı UYGULAMADI, saldırgana 15000 örneklem "
    "doğrudan verildi ve 15000, sınanan en büyük ω'nın 8.8 katıdır — yani hücre \"15000 "
    "örneklemi olan bir saldırgan kazanır mı\" sorusunu ölçtü, içeriği tam olarak "
    "saldırganın kaç örneklem aldığı olan bir modeli değil [model_corrections.md §8.5]. "
    "Düzeltmenin etkisi yine de bir uyumu tersine çevirir: ω = 1700 hücresinde düzeltilmiş "
    "öngörü 0.982893, gözlemin %95 GA tabanı 0.987357'dir, yani MATCH → MISMATCH "
    "[local_relay.csv, verdict_corrected sütunu; model_corrections.md §8.5]."
)

P(
    "Üçüncü hata, aynı hatanın bir alt seviyesidir. Deney C bu bütçeyi hesaplamak yerine "
    "SAYDI: tek bir sıralı saldırgan, gerçek 90 saniyelik pencereler, tur = istek → teslimi "
    "bekle → kuralı oku → karşılaştır. Loopback ortamında 20 pencerede ölçülen kapasite "
    "medyanı 1918 issuance oldu [rate_enforced_windows.csv, local_sink'in 20 penceresi]; "
    "hesaplanan 6914'ün 0.28 katı, yani kapalı form 3.6 kat fazla öngörüyor "
    "[model_corrections.md §9.2]. Kamu relay'inde ise hesaplanan 42'ye karşı ölçülen 41 "
    "çıktı [rate_enforced_windows.csv, public_smtp'nin geçerli 8 penceresi]."
)

P(
    "Neden bir ortamda tutup diğerinde tutmadığı da mekaniktir: örneklem başına maliyet "
    "bir toplamdır, bir maksimum değil. Saldırgan hem issue gidiş-dönüşünü — ki "
    "javaMailSender.send() istek yolunda senkron çağrıldığı için bu bacak teslim "
    "gecikmesini İÇERİR — hem de kuralı okumak için ikinci bir gidiş-dönüşü öder. Teslim "
    "baskın olduğunda toplam ile maksimum yüzde birkaç fark eder; olmadığında maksimum, üç "
    "karşılaştırılabilir terimden yalnızca en büyüğünü tutar [model_corrections.md §9.3]. "
    "Düzeltme bir kapalı form önermiyor: T_örneklem uçtan uca ölçülür "
    "[model_corrections.md §9.4]."
)

P(
    "Ön-kayıtlı P, ω = 1700'de yanlışlandı. Gözlem 38/50 = 0.760, %95 GA [0.625871, "
    "0.857027], ön-kayıtlı 0.982893'e karşı [rate_enforced_attack.csv, ω = 1700 satırı]. "
    "Gözlemin ön-kayıtlı model altındaki tam binom olasılığı 4.2 × 10⁻¹¹'dir; ölçülen "
    "bütçelerle (STEP A'da 1918, hücre içinde 2623) aynı gözlem sıradan bir çekiliştir "
    "[model_corrections.md §9.6, üç satırlık tablo]. ω = 24 ve ω = 140 hücreleri 50/50 "
    "geldi ve ayırt edici değildir: bu iki ω'da hem 6914 hem 1918 pratikte 1.000 öngörür "
    "[rate_enforced_attack.csv, ilk iki satır; model_corrections.md §9.5]."
)

H3("6.3.3 Dördüncü hata: ölçülen bütçe de yetmedi")

P(
    "Üçüncü düzeltmenin kurtarıcı cümlesi şuydu: bütçe hesaplanmayıp ölçüldüğünde model "
    "veriyi öngörüyor. Bu cümleyi sınamak için, yöntemin gerektirmediği gönüllü bir tekrar "
    "koşumu yaptık. Aynı üç loopback hücresi ikinci bir oturumda yeniden koşuldu; her "
    "hücrenin öngörüsü, O OTURUMUN kendi ölçülen kapasitesinden hesaplandı ve tek bir "
    "deneme var olmadan önce commit'lendi [deviations.md R8 ikinci nokta; "
    "preregistration/README.md, 32a2f37]."
)

P(
    "Sonuç, kendi iddiamızı zayıflattı. ω = 1700 hücresinde gözlem 32/50 = 0.640, %95 GA "
    "[0.501408, 0.758614], ön-kayıtlı 0.767453'e karşı — MISMATCH "
    "[r8_second_point_attack.csv, ω = 1700 satırı]. Öngörü altında tam binom olasılık "
    "Pr(X ≤ 32 | n = 50, p = 0.767453) = 0.0287'dir [deviations.md R8]. Diğer iki hücre "
    "50/50 geldi ama doymuştur ve ön-kayıtta zaten böyle işaretlenmişti: ω = 24'te gözlem "
    "aralığı 63 ile 200000 arasındaki her bütçeyi, ω = 140'ta 369 ile 200000 arasındaki "
    "her bütçeyi kabul eder [deviations.md R8]."
)

P(
    "Hücre başka bir kapasiteyle kurtarılmıyor. Gözlenen aralıkla tutarlı bütçeler "
    "1183–2415 bandındadır; kayıtlı STEP A medyanı 2479 (P = 0.767453), hücrenin kendi iç "
    "kapasitesi 2511 (P = 0.771791) ve en büyük STEP A penceresi 2599 (P = 0.783307) — üçü "
    "de bandın üstündedir [deviations.md R8, aday-N tablosu]. Bandın içine düşen tek değer "
    "en küçük STEP A penceresidir (2004, P = 0.692466); onu sonucu gördükten sonra seçmek, "
    "ön-kaydın açıkça dışladığı hamledir, dolayısıyla kayda geçiriyor ve kullanmıyoruz "
    "[deviations.md R8, aynı tablonun son satırı]."
)

P(
    "Ayırıcı bir neden veremiyoruz ve vermiyoruz. Kapasite yaklaşık 8 dakikaya yayılan 5 "
    "ardışık pencerede ölçüldü, saldırı hücresi ise 48 dakika koştu ve bu süre boyunca "
    "host yükü ve boş bellek hareket etti; STEP A pencere başına tek bir uzun ömürlü "
    "saldırgan çalıştırırken STEP B her denemede yeni bir saldırgan yaratır; ve okuma "
    "bacağının bir oracle olması her ölçülen bütçeyi zaten bir üst sınır yapar. İki "
    "oturumda da sapmanın aynı yönde olması (−0.026, sonra −0.132) üçüyle de uyumludur ve "
    "hiçbirini ayırmaz [deviations.md R8, \"Candidate causes\"]."
)

P(
    "Bunun sonucu nettir: bütçeyi koşum başına ölçmek GEREKLİ ama YETERLİ değildir. Ölçülen "
    "bütçeli model bir oturumu öngördü ve bir sonrakinde reddedildi — aynı ortamda, bütçe "
    "aynı şekilde ölçülerek [deviations.md R8 verdict; model_corrections.md §9.6, "
    "alıntılanan uyarı kutusu]."
)

H2("6.4 Issuance bütçesi ayrı bir kontroldür")

P(
    "Paketin en güçlü ampirik bloğu, kilitleme eşiği sabit tutulup issuance bütçesinin "
    "süpürülmesidir. Deney A'da lockout bütün hücrelerde 3'te sabittir ve yalnızca B "
    "değişmektedir; her hücre N = 10 000 denemedir [b_sweep.csv, lockout ve N sütunları]."
)

TBL(
    "Tablo 7. Deney A: issuance bütçesi süpürmesi. Kilitleme eşiği bütün satırlarda 3, "
    "|Ω| = 24, kol A3, her hücre N = 10 000.",
    ["B", "Başarı", "P_gözlenen", "%95 GA", "P_öngörülen", "Δ", "Uyum"],
    [
        ["1", "392", "0.0392", "[0.035570, 0.043184]", "0.041667", "−0.002467", "MATCH"],
        ["2", "798", "0.0798", "[0.074649, 0.085274]", "0.081597", "−0.001797", "MATCH"],
        ["3", "1190", "0.1190", "[0.112800, 0.125493]", "0.119864", "−0.000864", "MATCH"],
        ["5", "1874", "0.1874", "[0.179872, 0.195168]", "0.191681", "−0.004281", "MATCH"],
        ["10", "3507", "0.3507", "[0.341406, 0.360109]", "0.346620", "+0.004080", "MATCH"],
    ],
    widths=[1.2, 1.6, 2.0, 3.4, 2.4, 2.0, 1.6],
)
NOTE("Kaynak: b_sweep.csv, satır 2–6.")

P(
    "Tablo beş satırdır. Altıncı bir hücre — B = UNLIMITED — ayrı bir DOYGUNLUK KONTROLÜ "
    "olarak koşuldu: bütçe kaldırıldığında saldırgan 10 000 denemenin 10 000'ini kazandı, "
    "yani 1.000, %95 GA [0.999616, 1.0] [b_sweep.csv, satır 7]. Bu hücre ayırt edici güç "
    "taşımaz — 0.9997'nin üstünde öngören her model orada uyumlu çıkar — ve verdict'i, "
    "§4.3'te beyan edilen ve gözlem commit'inde eklenen 1e−9 toleransına bağlıdır "
    "[deviations.md R1, etki tablosu]. Bu nedenle beş bilgi taşıyan hücreyi ve doygunluk "
    "kontrolünü ayrı ayrı raporluyoruz; beş hücrenin uyumu toleranstan bağımsızdır."
)

P(
    "Bulgunun ifadesi şudur. Issuance muhasebesi, deneme kilitlemesinden ayrı bir "
    "kontroldür. Shopping saldırganı hiç cevap göndermediği için kilitleme mekanizması "
    "yapısal olarak devreye giremez — kilitleme başarısız DENEMELERİ sayar, saldırgan ise "
    "yalnızca challenge İSTER ve elverişli bir kural görene kadar hiç cevap göndermez. "
    "Kilit 3'te sabitken issuance bütçesi B tek başına sonucu belirliyor: B = 1'de 0.039, "
    "B = 10'da 0.351 [b_sweep.csv, satır 2 ve satır 6]."
)

P(
    "Şekil 6 aynı bulgunun ikinci yüzünü gösteriyor: savunma kapalıyken başarı, "
    "saldırganın gözlem yeteneğiyle ölçekleniyor (A1'de 0.12, A2'de 0.83, A3'te 1.00); M1 "
    "açıksa düz kalıp kör saldırganın tavanında oturuyor [fig6_defenses.png]. Bu eğrinin "
    "ölçülen ucu, M1 ve M1′ birlikte açıkken A3 saldırganının başarı oranıdır: 0.114, "
    "%95 GA [0.095761, 0.135193], N = 1000 [attack_results.csv, shopping_capped satırı]."
)

FIG(
    "[FİGÜR 6 BURAYA — fig6_defenses.pdf]",
    "Şekil 6. Savunmanın etkisi, saldırganın gözlem yeteneğine karşı. Savunma yokken "
    "başarı kolla birlikte yükselir (0.12 / 0.83 / 1.00); M1 açıksa üçü de kör saldırganın "
    "seviyesinde kalır. Dolu işaretçiler ölçüm, içi boş işaretçiler gecikme/kilitleme "
    "modelinden türetilmiş değerlerdir. A2 noktasının tek bir değer olmadığına dikkat "
    "edilmelidir: aynı A2 saldırganı loopback'te 1.00, enjekte gecikmeli ortamda 0.80 "
    "alıyor (§6.6)."
)

H2("6.5 Rotasyon")

P(
    "TSW rotasyonu bağımsız bir savunma değildir; uygulanabilirliği segment politikasına "
    "koşulludur. Düzeltilmiş M2 modeli üç konfigürasyon için Monte-Carlo ile hesaplandı, "
    "hücre başına 100 000 deneme [m2_viability.csv, mc_trials sütunu, 60 satırın tamamı]."
)

P(
    "Saldırgan başarısını %10'un altında tutan en büyük rotasyon periyodu prefix/suffix "
    "L = 6 altında r = 2'dir: r = 2'de 0.000, r = 3'te 0.336 [m2_viability.csv, "
    "PREFIX_SUFFIX/6 satırları]. Contiguous L = 10 altında r = 5'tir: r = 5'te 0.043, "
    "r = 6'da 0.109 [m2_viability.csv, CONTIGUOUS/10 satırları]. Arbitrary L = 10 altında "
    "yine r = 5'tir: r = 5'te 0.030, r = 6'da 0.112 [m2_viability.csv, ARBITRARY/10 "
    "satırları]. Yani sevk edilen konfigürasyonda TSW'nin iki başarılı kullanımdan sonra "
    "değiştirilmesi gerekir; diğer iki politikada beş."
)

P(
    "Bu bulgunun kanıt tabanı eşitsizdir ve böyle raporlanmalıdır. Üç eğrinin de kendisi "
    "modeldir; ölçülen noktalar yalnızca prefix/suffix L = 6 için vardır (r = 2, 3, 4, 5, "
    "7, 10; hücre başına 500 deneme) [tableA1_calibration.csv, altı collector M2_ON "
    "satırı]. Arbitrary L = 10 ve contiguous L = 10 konfigürasyonlarının rotasyon "
    "davranışı ne ölçüldü ne ön-kaydedildi; bu iki eğri tümüyle Monte-Carlo'dur "
    "[m2_viability.csv, measured sütunu: PREFIX_SUFFIX satırlarında \"yes\", diğer 40 "
    "satırda \"no\"]. Ayrıca eğrileri üreten düzeltilmiş form, prefix/suffix verisinden "
    "post-hoc türetilip diğer iki politikaya taşınmıştır. Kullanıcının r = 2'lik bir "
    "rotasyon periyodunu kabul edip etmeyeceği bu pakette ölçülmemiştir; kullanıcı "
    "çalışması yapılmamıştır."
)

FIG(
    "[FİGÜR 5 BURAYA — fig5_rotation_viability.pdf]",
    "Şekil 5. Rotasyon fizibilitesi, segment politikasına göre. Dikey eksen, saldırganın "
    "rotasyondan önce TSW desteğini kurtarma olasılığıdır; yatay eksen rotasyon periyodu "
    "r'dir. %10 eşiği çizilidir. Prefix/suffix L = 6 eğrisi eşiği r = 3'te aşar; contiguous "
    "ve arbitrary L = 10 eğrileri r = 6'da aşar. Üç eğri de modeldir; yalnızca "
    "prefix/suffix L = 6 için ölçülen noktalar mevcuttur ve bunlar panelde çizili değildir."
)

H2("6.6 Teslim hızı ve kapasite oynaması")

P(
    "A2 saldırganının bir TOTP penceresi içindeki başarı olasılığı, o pencerede kaç "
    "challenge örnekleyebildiğine bağlıdır; bu sayı da issuance turunun süresine bağlıdır. "
    "Şekil 4 bu ilişkiyi ölçülen tur süresine karşı çizer ve altı ölçülen noktayı %95 "
    "aralıklarıyla birlikte taşır."
)

H3("6.6.1 Üç çalışma noktası ve kapasite oynaması")

P("Aynı hücre, aynı kod ve aynı makinede üç ayrı oturumda üç ayrı kapasite verdi.")

TBL(
    "Tablo 8. Ölçülen pencere kapasitesi, üç oturum. Bütün satırlar local_sink ortamında, "
    "90 s'lik gerçek pencerelerde.",
    ["Oturum", "Konfigürasyon", "Pencere", "N_pencere", "T_tur (medyan)", "Host yükü"],
    [
        ["Deney C (kayıtlı)", "prefix/suffix L = 6", "20", "1918", "0.046964 s",
         "kaydedilmemiş"],
        ["R8 regresyonu (soğuk makine)", "prefix/suffix L = 6", "4", "4327.5",
         "0.020813 s", "kaydedilmemiş"],
        ["İkinci çalışma noktası", "prefix/suffix L = 6", "5", "2544", "0.035388 s",
         "%16.1"],
        ["İkinci çalışma noktası", "contiguous L = 8", "5", "2324", "0.038744 s", "%35.8"],
        ["İkinci çalışma noktası", "arbitrary L = 6", "5", "2479", "0.036309 s", "%17.0"],
    ],
    widths=[4.2, 3.4, 1.6, 2.2, 2.6, 2.4],
)
NOTE(
    "Kaynaklar: satır 1 rate_enforced_windows.csv (local_sink, 20 pencere); satır 2 "
    "r8_regression_windows.csv (yeni ikili, 4 pencere: 3770 · 4224 · 4431 · 4460); "
    "satır 3–5 r8_second_point_windows.csv (konfigürasyon başına 5 pencere) ve "
    "r8_second_point_attack.csv (host_cpu_load_pct). Deney C ve R8 regresyon "
    "koşumlarının host durumu kaydedilmemiştir; host_* sütunları o satırlarda "
    "\"unrecorded\" taşır ve bu, \"sıfır\" ya da \"normal\" demek değildir "
    "[EVIDENCE_INDEX.md, host_* sütunları notu]."
)

P(
    "İkinci satırdaki fark bir yazılım farkı değildir ve bunu ölçtük. Enjekte-gecikme "
    "düğmesini içeren yeni ikili ile düğmeden önceki eski ikili, aynı makinede aynı saat "
    "içinde aynı dört pencerede koşuldu: medyanlar 4327.5'e karşı 4334.5, yani 7 issuance "
    "= %0.16 fark; tur süreleri 41 µs (%0.2) fark [r8_regression_windows.csv, sekiz satırın "
    "tamamı; deviations.md R8]. Düğme aklanmıştır. Farkı taşıyan şey hosttur: saldırganın "
    "posta yoluna hiç dokunmayan HTTP gidiş-dönüşü de aynı oranda düştü, 0.0164 s'den "
    "0.0075 s'ye [deviations.md R8, bacaklar tablosu] — EmailService içinde kalan bir "
    "değişiklik bir HTTP GET'i hızlandıramaz."
)

P(
    "Oynamanın büyüklüğü 2.26 kattır (4327.5 / 1918) ve bu, aynı oturum içinde "
    "konfigürasyonlar arasında ölçülen 1.37 kattan (2623 / 1918) büyüktür "
    "[model_corrections.md §9.7; deviations.md R8]. Sonuç, paketin kendi kuralını "
    "sıkılaştırır: N_pencere bir dağıtımın ya da bir oturumun türetilebilir sabiti "
    "değildir; koşum başına ölçülmelidir ve alıntılanan her kapasitenin yanında ait olduğu "
    "oturum yazmalıdır."
)

P(
    "Bu iki bulgu birlikte K3'ün ifadesini belirliyor. Saldırganın tazelik penceresinde "
    "elde ettiği issuance sayısı teslim gecikmesinden türetilemez ve aynı "
    "donanım/yazılımda koşumlar arası 2.26 kat oynar. Ölçülen issuance sayısından başarı "
    "oranını öngörmek de yetersizdir: iki oturumdan birinde gözlem, ölçülen her kapasitenin "
    "ima ettiği aralığın altına düştü (§6.3.3). Bu nedenle öngörücü bir model önermiyoruz."
)

H3("6.6.2 Kamu SMTP hızında saldırı: kalibre edilmiş bir ikame")

P(
    "Kamu relay'i kolunun saldırı adımı HİÇ KOŞULMADI. Üç hücrenin her biri için 50 deneme "
    "ön-kaydedilmişti; üçü de koşulmadı, çünkü sağlayıcının günlük gönderim kotası "
    "bağlayıcı hâle geldi [deviations.md D2]. Bir hücre denemesi bu ortamda yaklaşık 42 "
    "mesaj tüketiyor; kotanın altında anlamlı bir aralık verecek deneme sayısı mümkün "
    "değildi [deviations.md D2, \"Why the cells were not run anyway\"]."
)

P(
    "Boşluğu kısmen kapatmak için, teslim gecikmesini sunucu tarafında enjekte eden bir "
    "ikame ortam kurduk ve üç hücreyi orada koştuk. Gecikme, kamu p50'sinin ölçüldüğü aynı "
    "çağrı noktasında — javaMailSender.send() içinde, istek yolunda — 2131 ms olarak "
    "bloklar; saldırgan tarafında hiçbir bekleme yoktur [deviations.md D2, \"The "
    "instrument\"]. Bu bir simülasyondur: sürenin kendisini ve konumunu taşır, nedenini "
    "taşımaz — TCP bağlantısı, STARTTLS el sıkışması, AUTH, sağlayıcı tarafı kuyruklama ve "
    "bunların varyansı yapı gereği yoktur."
)

P(
    "İkame, saldırı koşulmadan ÖNCE bir geçerlilik kontrolünden geçirildi. 20 gerçek 90 s "
    "penceresinde ölçülen kapasite medyanı 41 issuance oldu; gerçek kamu relay'inin "
    "geçerli 8 penceresinde de medyan 41'dir ve tur başına maliyet 2.239 s'ye karşı "
    "2.223 s, yani %0.7 farktır [injected_delay_windows.csv, 20 pencere; "
    "rate_enforced_windows.csv, public_smtp'nin geçerli pencereleri]. Enjekte edilen "
    "ortamın yayılımı daha dardır (40–41'e karşı 39–42) — bir Thread.sleep'in Gmail'in "
    "varyansı yoktur; bu, değişkenliği eksik göstermek yönünde bir sapmadır, saldırganı "
    "şişirmek yönünde değil [deviations.md D2, STEP 1 tablosu]."
)

TBL(
    "Tablo 9. Enjekte gecikmeli ortamda A2 saldırısı, hücre başına 50 deneme, gerçek 90 s "
    "pencereleri.",
    ["|Ω|", "Başarı", "P_gözlenen", "%95 GA", "P_öngörülen", "Δ", "Uyum",
     "GA'nın kabul ettiği bütçe aralığı"],
    [
        ["24", "40/50", "0.800", "[0.669626, 0.887564]", "0.825345", "−0.025345",
         "MATCH", "26 – 51"],
        ["140", "10/50", "0.200", "[0.112436, 0.330374]", "0.254655", "−0.054655",
         "MATCH", "17 – 56"],
        ["1700", "1/50", "0.020", "[0.003539, 0.104957]", "0.023836", "−0.003836",
         "MATCH", "6 – 188"],
    ],
    widths=[1.4, 1.6, 2.0, 3.2, 2.2, 2.0, 1.6, 3.0],
)
NOTE(
    "Kaynaklar: injected_delay_attack.csv (üç satır); bütçe aralıkları deviations.md D2, "
    "\"How much these three MATCHes are worth\" tablosu. Ölçülen kapasite üçünde de 41'dir "
    "[injected_delay_attack.csv, N_issuances_median_unsuccessful sütunu]."
)

P(
    "Bu üç uyumun ne kadar taşıdığını söylemek gerekiyor. n = 50'de aralıklar geniştir; "
    "ω = 1700 hücresinde aralık 6 ile 188 arasındaki her bütçeyi kabul eder, yani o hücre "
    "neredeyse hiçbir şeyi kısıtlamaz. Üç değer de modelle TUTARLIDIR; hiçbiri modeli "
    "doğrulamaz. Ayrıca üçü de öngörünün ALTINDA çıkmıştır, ki bu, okuma bacağının gerçek "
    "olmamasından gelen üst-sınır özelliğinin öngördüğü yöndür [deviations.md D2 STEP 3 ve "
    "S4]. Sonuç olarak bu üç oran, kalibre edilmiş bir ikame ortamda ölçümle "
    "desteklenmektedir; bir kamu relay'inde ölçülmüş DEĞİLDİR. Cümlenin iki yarısı da "
    "sayıyla birlikte seyahat etmek zorundadır [model_corrections.md §10.3]."
)

FIG(
    "[FİGÜR 4 BURAYA — fig4_shopping_feasibility.pdf]",
    "Şekil 4. Bir 90 s'lik TOTP penceresinde shopping başarısı, ölçülen issuance tur "
    "süresine karşı, üç challenge uzayı büyüklüğü için. Altı ölçülen nokta %95 Wilson "
    "aralıklarıyla çizilmiştir. Dolu işaretçiler gerçek gecikmede (loopback) ölçülen iki "
    "oturumu, içi boş işaretçiler enjekte gecikmeli ikame ortamı gösterir; sağdaki kesikli "
    "referans çizgisi bir kamu relay'i değil, simüle edilmiş bir hızdır. ω = 1700 için "
    "ikinci oturumun noktası model eğrisinin altında kalır: ön-kayıtlı model orada "
    "reddedilmiştir."
)

H2("6.7 Sapma kaydının özeti")

P(
    "Sapma kaydının tamamı ek olarak yayımlanmaktadır; burada yalnızca karnesi "
    "verilmektedir. Kayıt 18 madde taşır: 3 D (kaydedilmiş bir değerden ayrılma), 9 R "
    "(kayıttan sonra değiştirilen kural veya enstrüman) ve 6 S (kapsam veya raporlama "
    "boşluğu) [deviations.md, madde başlıkları]."
)

TBL(
    "Tablo 10. Sapma kaydı karnesi.",
    ["Madde", "Ne", "Bir verdict'i değiştiriyor mu", "Durum"],
    [
        ["D1", "Deney B ω = 1700 hücresi 1000 yerine 300 denemeyle koşuldu",
         "Hayır — her iki N'de de aynı verdict", "kapalı"],
        ["D2", "Kamu relay'i saldırı kolu hiç koşulmadı; kalibre ikame kuruldu",
         "İlgili üç oran kamu relay'inde ölçülmedi", "kısmen kapalı"],
        ["D3", "Kamu relay'i kapasite koşumunun 20 penceresinden 8'i geçerli",
         "Hayır — üç alt kümede de p50 = 41", "kapalı"],
        ["R1", "MATCH kuralı gözlem commit'inde ε = 1e−9 ile değişti",
         "Evet — bir satır (B = UNLIMITED)", "beyan edildi"],
        ["R2", "Deney B koşucusuna deneme başına yeniden deneme eklendi; sayısı kayıtlı "
               "değil", "Nicelenemiyor", "AÇIK"],
        ["R3", "Faz-3 ön-kayıt üreteci deterministik değildi",
         "Hayır — MC yayılımı GA yarı-genişliğinden 10.9 ve 5.7 kat küçük", "kapalı"],
        ["R4", "T_rtt fazlar arası yeniden ölçüldü, beyan edilmemişti",
         "Hayır — 0/21, 0/6, 0/3 verdict", "beyan edildi"],
        ["R5–R7", "Koşucu tadilatı, atılan ilk koşum, bütünüyle yeniden koşulan bir hücre",
         "Hayır", "kapalı"],
        ["R8", "Test edilen ikili değişti; kapasite oturumlar arası 2.26 kat oynuyor",
         "Evet — ölçülen bütçeli model ikinci noktada reddedildi", "AÇIK"],
        ["R9", "İki gözlem dosyasındaki baş satır banner'ı",
         "Hayır — hiçbir veri değişmedi", "kapalı"],
        ["S1–S6", "Kapsam ve raporlama boşlukları: ölçülen büyüklüğün kaydedilenden farklı "
                  "olduğu üç hücre ailesi; kapsam muhasebesinin Faz 3'te bitmesi; okuma "
                  "bacağının oracle olması; collector hücrelerinin savunmalar kapalıyken "
                  "koşulması", "Hayır", "beyan edildi"],
    ],
    widths=[1.4, 6.4, 4.6, 2.0],
)
NOTE("Kaynak: deviations.md, madde madde.")

P(
    "İki madde beyanla kapanmıyor ve bunu böyle yazıyoruz. R2'de yeniden deneme sayısı "
    "kaydedilmediği için olası sapmanın büyüklüğü bugünkü veriden sınırlanamıyor ve "
    "sapmanın yönü bilinmektedir: yeniden denemeler uzun denemelerle, uzun denemeler ise "
    "başarısız olanlarla koreledir, dolayısıyla mekanizma başarı yönünde sapma yapabilir; "
    "söz konusu hücre 300/300 gelmiştir [deviations.md R2 ve D1]. R8'de kapasite üç "
    "oturumda üç farklı değer vermiştir ve ölçülen bütçeli model ikinci çalışma noktasında "
    "reddedilmiştir [deviations.md R8]."
)

P(
    "Bir kapsam sınırını burada tekrar ediyoruz, çünkü sır kurtarma ölçümünün ifadesini "
    "doğrudan belirliyor: bütün collector hücreleri savunma mekanizmaları KAPALIYKEN "
    "koşuldu. attack_results.csv'deki dokuz CollectorAttacker satırının tamamı "
    "defenseMode = NONE taşır [attack_results.csv, collector_M2_OFF ×3 ve "
    "collector_M2_ON_r2/r3/r4/r5/r7/r10; deviations.md S6]. Dolayısıyla E[k] değerleri — "
    "3.44 (prefix/suffix L = 6, N = 500), 11.963 (contiguous L = 10, N = 300) ve 9.163 "
    "(arbitrary L = 10, N = 300) [attack_results.csv, collector_M2_OFF satırları] — canlı "
    "bir gerçeklenmede, savunma mekanizmaları kapalıyken ölçülmüştür. Üçü de analitik "
    "E[k] değerleriyle uyumludur (3.49296 / 12.582 / 8.9432) [tableA1_calibration.csv, üç "
    "collector M2_OFF satırı]. Kilitlemenin collector saldırganının gözlem maliyetini "
    "değiştirip değiştirmediği bu pakette ölçülmemiştir."
)

# =====================================================================
# §7
# =====================================================================
H1("7. Tasarım uzayı çıkarımları")

H2("7.1 Sevk edilen konfigürasyon her iki eksende de domine olmuştur")

P(
    "Tasarım uzayının iki güvenlik ekseni vardır: challenge uzayının büyüklüğü |Ω| — "
    "shopping saldırısına direncin belirleyicisi — ve TSW desteğini kurtarmak için gereken "
    "beklenen gözlem sayısı E[k] — sırrın ömrü. Sevk edilen konfigürasyon (prefix/suffix, "
    "L = 6) her ikisinde de kötü uçtadır: |Ω| = 24 uzaydaki en küçük değer, E[k] = 3.50 "
    "ise en kısa ömürdür [design_space.csv, agg satırları; kıyas için contiguous L = 6'da "
    "92 ve 5.81, arbitrary L = 6'da 1700 ve 4.20, contiguous L = 10'da 188 ve 12.58, "
    "arbitrary L = 10'da 12450 ve 8.94]. Başka bir deyişle konfigürasyon bir ödünleşmenin "
    "ucunda değil, domine edilmiş bir noktadadır: aynı gerçeklenmenin içinde her iki "
    "eksende de daha iyi olan seçenekler mevcuttur [fig3_design_space.png, panel (a)]."
)

P(
    "Ampirik karşılığı §6'dadır: |Ω| = 24'te bir A2 saldırganı loopback gecikmesinde 50 "
    "denemenin 50'sini [rate_enforced_attack.csv, ω = 24 satırı], kamu SMTP hızını simüle "
    "eden ortamda 40'ını kazanıyor; aynı gecikmede |Ω| = 1700'de bu oran 50'de 1'e "
    "düşüyor [injected_delay_attack.csv, ω = 24 ve ω = 1700 satırları]. Challenge "
    "uzayının büyüklüğü, ancak teslim gecikmesi saldırganı yavaşlattığında bir savunma "
    "hâline geliyor."
)

H2("7.2 Ölü karakter kuralı")

P(
    "Prefix/suffix politikasında L > 2·m_max olan karakterler hiçbir challenge'da "
    "istenmez: sıfır güvenlik katkısı, tam kullanılabilirlik maliyeti. Kural politikaya "
    "koşulludur — contiguous ve arbitrary altında ölü karakter sayısı her L için sıfırdır "
    "[design_space.csv, deadChars sütunu]. Sevk edilen L = 6'da ölü karakter yoktur; ama "
    "kural, TSW uzunluğunu artırma yönündeki en doğal iyileştirmeyi etkisiz kılar: "
    "prefix/suffix altında L'yi 6'dan 8'e ve 10'a çıkarmak |Ω| = 24'ü değiştirmez "
    "[design_space.csv, PREFIX_SUFFIX agg satırları] ve L = 10'da iki karakter hiçbir zaman "
    "sorulmaz [design_space.csv, PREFIX_SUFFIX/10/agg, deadChars = 2]."
)

P(
    "Maliyetin büyüklüğü ölçülmemiştir. Kullanıcının hiç sorulmayacak karakterleri "
    "ezberlemesinin yükü bir kullanılabilirlik büyüklüğüdür ve bu pakette kullanıcı "
    "çalışması yoktur; kural bu nedenle ölçülmüş bir maliyet iddiası olarak değil, bir "
    "tasarım uzayı bulgusu olarak sunulmaktadır."
)

H2("7.3 Rotasyon politikaya koşulludur")

P(
    "Aynı mekanizma — hangi TSW pozisyonlarının erişilebilir olduğu — hem ölü karakter "
    "kuralını hem rotasyon fizibilitesini belirler. Prefix/suffix altında erişilebilir "
    "destek küçük olduğu için saldırgan desteği çabuk kurtarır (E[k] = 3.50) ve rotasyon "
    "periyodunun %10 eşiğini aşmadan alabileceği en büyük değer r = 2'dir; contiguous ve "
    "arbitrary L = 10 altında destek büyük olduğu için (E[k] = 12.58 ve 8.94) aynı eşik "
    "r = 5'e kadar korunur [design_space.csv, ekFunctional sütunu; m2_viability.csv]."
)

P(
    "İki sınır birlikte durmalıdır: üç eğrinin ikisi ne ölçüldü ne ön-kaydedildi (§6.5), "
    "dolayısıyla bu çıkarımın karşılaştırma tarafı simülasyondur; ve r = 2'lik bir "
    "rotasyon periyodunun kullanıcı açısından kabul edilebilir olup olmadığı "
    "ölçülmemiştir."
)

H2("7.4 Tasarım uzayından çıkan tek cümle")

P(
    "Sevk edilen konfigürasyonun sorunu bir parametre seçimi değil, iki kararın aynı yönde "
    "üst üste binmesidir: dar bir segment politikası hem challenge uzayını 24'e indiriyor "
    "hem de erişilebilir desteği küçülterek sırrın ömrünü kısaltıyor. Bu iki etkiyi telafi "
    "edebilecek tek kontrol, §6.4'te ölçüldüğü gibi issuance muhasebesidir — ve o da "
    "kilitlemeden ayrı, ayrıca gerçeklenmesi gereken bir kontroldür."
)

doc.save(OUT)
print("YAZILDI:", OUT)
