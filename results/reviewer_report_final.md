# Hakem raporu — DCAS kanıt paketi (bağımsız üçüncü okuma)

Tarih: 2026-08-14. Branch: `dcas/phase-7-evidence`, HEAD `dcb7a15`, çalışma ağacı temiz.
Okunanlar: `EVIDENCE_INDEX.md`, `deviations.md`, `model_corrections.md`, `scoop_check.md`,
`discrepancy_note.md`, `preregistration/README.md`, altı figür (PNG olarak açıldı, hepsi),
`attack_results.csv`, `b_sweep.csv`, `local_relay.csv`, `rate_enforced_*.csv`,
`injected_delay_*.csv`, `r8_regression_windows.csv`, `table2_*.csv`, `coverage.csv`,
`design_space.csv`, `shopping_feasibility.csv`, `literature.csv`, `references.bib`,
`fig2/3/4/6/7` üreteç betikleri, `git log`.

Makale metni yok. Bu rapor kanıt paketinin **taşıyabileceği** iddialar hakkındadır;
metnin bunları nasıl yazdığı hakkında değil.

Kontrol edemediklerim, baştan: (a) `attack-harness/harness.py` ve Java tarafının tamamını
satır satır okumadım — `discrepancy_note.md` §1–§2'deki kod alıntılarını doğru varsaydım;
(b) `appC_pub_ps6.log` (D2'nin kota kanıtı) repoda bulunamadı, `deviations.md`'nin
alıntıladığı satırları doğrulayamadım; (c) `T_rtt`'nin iki ölçümünün ham çıktısı yok
(§7.2 zaten söylüyor), yani 0.0137 ve 0.0130164'ü bağımsız doğrulayamadım; (d) figürlerin
PDF sürümlerini açmadım, PNG'lere baktım.

---

# BÖLÜM 1 — SAPMA KAYDI NASIL OKUNUYOR

17 madde: D1–D3, R1–R9, S1–S5. Üç model düzeltmesi ayrı dosyada.

## 1.1 İlk izlenim: titizlik — ama kaydın kendisi bir yerde yalan söylüyor

Kaydın ezici çoğunluğu titizlik sinyali. R6'nın silinen dört satırı değerleriyle birlikte
tabloya konmuş (91/153, 111/223, 5/11, 67/132); R7 hücre başına deneme sayısını veriyor;
D3 kirli pencereleri silmeyip `send_failures` ile bırakıyor; S4 ve S5 hiç sorulmamış
soruları kendiliğinden açıyor. Bu, hakemin normalde kazımak zorunda kaldığı malzemenin
önüne konmuş hâli. Bu kadarını nadiren görürüm.

Ama tam da bu yüzden şu ölümcül: **`deviations.md` D2, artık doğru olmayan bir cümle
içeriyor.**

> "The figure is **not** regenerated here pending a decision (§8.6 keeps the same stance),
> and nothing in `attack-harness/analysis/fig4_shopping_feasibility.py` was touched."
> — `deviations.md`, D2 kapanış bölümü, HEAD'de hâlâ orada

`git log`: `967a78b "Fig 4 REBUILT on the measured budget: x is now the per-issuance round
time"`. Dosya damgaları: `fig4_shopping_feasibility.py` 14 Ağu 00:13,
`fig4_shopping_feasibility.png` 00:17. Figür **yeniden üretildi**, betik **değiştirildi**,
ve ölçülen altı nokta figürün içine kondu. `EVIDENCE_INDEX.md` bunu doğru yazıyor
(fig4'ün kaynakları arasında `injected_delay_*.csv` var). `model_corrections.md` §8.6 de
aynı eskimiş cümleyi taşıyor: "the figure is **not** regenerated in this round".

Bu bir sapma değil — kayıt hatası. Ama sapma kaydında kayıt hatası, sapmadan pahalıdır:
paketin tek savunması "her şeyi biz söyledik". Bir hakem bu tek cümleyi yakalarsa,
dosyanın kalan 41 KB'ını da doğrulamak zorunda hisseder ve doğrulayamaz. **Kabul öncesi
kapatılması zorunlu, maliyeti iki cümle.**

## 1.2 Madde madde: kabul edilebilir / kabulü bloke eder

**Kabul edilebilir (metinde bir cümleyle geçer, tartışma yaratmaz)**

| Madde | Neden kabul edilebilir |
|---|---|
| D1 (N 1000→300) | Güç analizi verilmiş: 0.951 vs 0.99996; her iki verdict de aynı. Etki yok, aralık genişliği maliyeti sayılmış. |
| D3 (20 pencere, 8 geçerli) | Post-hoc geçerlilik kuralı ilan edilmiş **ve** kuralın hiçbir şeyi değiştirmediği üç alt kümeyle gösterilmiş (p50 = 41 her üçünde). |
| R3 (üreteç non-determinist) | §6'da tam aritmetik; MC yayılımı CI yarı-genişliğinden 10.9× ve 5.7× küçük. Verdict bağımlılığı yok. |
| R4 (T_rtt yeniden ölçüldü) | 0/21, 0/6, 0/3 verdict etkilenmiş. Tek hareket eden sayı (0.85519→0.86921) hiçbir skorlanan hücrede yok. |
| R5 (STEP A koşucusu) | Gözlem yokken, commit mesajında ilan edilmiş. Düzeltme olmasaydı STEP A geometrik dağılımı kapasite diye raporlayacaktı — düzeltme kaydın lehine. |
| R6 (ilk deneme atıldı) | Silinen satırlar değerleriyle listeli. Temiz olan 42'lik pencerenin de atıldığı, üstelik tam olarak ön-kayıtlı değere eşit olduğu söylenmiş. Bu, gizlemenin tersi. |
| R7 (bir hücre bütünüyle yeniden koşuldu) | Bütün-hücre yeniden koşumu hangi denemenin hayatta kalacağını seçemez; R2 ile farkı doğru kurulmuş. |
| R9 (`#` banner) | Kapandı, satır silindi, veri değişmedi, provenans üç kolona taşındı. |
| S1, S3, S5 | Raporlama boşlukları; hepsi sayıyla ifade edilmiş (18 RUN / 178, 13 hesapsız hücre, `P_from_measured_N` verdict değil). |
| S4 | Kapsam beyanı, ön-kayıtta zaten var. Yönü doğru: okuma bacağı gerçek değilse ölçülen bütçe **üst sınır**. |

**Ciddi ama metinle kurtarılabilir**

- **R1** — aşağıda ayrı.
- **D2** — kamu relay kolu hiç koşulmadı; ikame ortam paketin kendi yaptığı bir ortam.
  Beyan tam, geçerlilik kontrolü (STEP 1) saldırıdan **önce** koşulmuş, ön-kayıt STEP 1
  ile saldırı arasında bir commit sınırında. Yöntem olarak doğru kurgulanmış. Sorun
  ölçüde değil, **etikette** (bkz. Bölüm 6, fig4).
- **S2** — `local_relay.csv` kol/savunma/politika kolonlarını taşımıyor, yani Deney B'nin
  ön-kayıtlı konfigürasyonda koştuğu **kayıttan doğrulanamıyor**, sadece `omega` eşleşiyor.
  Retro-fit doğru olarak reddedilmiş. Deney C dosyaları bunu kapatıyor; B kapatmıyor.

**Kabulü bloke eder**

- **R2 — Deney B'de deneme-başına retry, sayısı kayıtlı değil.** Retry bir denemeyi
  sıfırdan başlatıyor; retry'ler uzun denemelerle, uzun denemeler ω = 1700'de
  *başarısız* olanlarla korele. Yani mekanizma **başarı yönünde** bias yapabilir ve söz
  konusu hücre 300/300 gelmiş. `retries` kolonu yok, dolayısıyla **bugünkü veriden
  sınırlanamıyor**. Üstelik bu, D1'in de vurduğu hücre: tek hücrede iki sapma üst üste.
  Bu hücre `local_relay.csv`'nin tek ayırt edici hücresi (ω = 24 ve 140 zaten doygun).
  Beyan, ölçülemeyen bir biası ölçülebilir yapmaz.
- **R8 — sistem değişti, ve regresyon kaydı yeniden üretemedi.** Aynı hücre, aynı kod,
  aynı makine, farklı oturum: 1918 vs 4327.5 issuance (**2.26×**), 0.046964 s vs
  0.020813 s round time. Knob aklandı (yeni/eski ikili %0.16 fark) — sorulan soru buydu
  ve cevaplandı. Ama **kaydedilmiş Deney-C kapasitesi hiçbir ikili tarafından yeniden
  üretilemedi**, ve pakette hiçbir koşum host durumunu (saat hızı, termal, uptime, eş
  zamanlı yük) kaydetmiyor, yani iki koşum **sonradan uzlaştırılamıyor**. `deviations.md`
  bunu kendisi yazıyor: "R8 stays OPEN".

R2 ve R8'i bloke edici saymamın nedeni aynı: ikisi de **beyanla kapanmayan** türden.
D1'de "etkisi yok" gösterilebiliyor, R3'te aritmetik var, R4'te 0/30 verdict. R2'de
"sınırlanamıyor" yazıyor, R8'de "kapanmıyor" yazıyor. Dürüst — ve dürüstlük burada
sonucu kurtarmıyor.

## 1.3 R1 ne kadar ağır?

**Esasta hafif, süreçte ağır, ve paketin en kolay yanlış anlaşılacak maddesi.**

Esas: `EPS = 1e-9`, raporlanan 6 ondalık hassasiyetin yedi mertebe altında; gerçek bir
farkı maskeleyemez. Float64 artefaktı gösterilmiş ve n-bağımlılığı ile açıklanmış
(n = 300 ve 10000'de görünüyor, 1000'de görünmüyor). Bu düzeltme **doğru**.

Süreç: kural ön-kayıt commit'inde (`9e2b5c4`) bir şeydi, gözlem commit'inde (`fd7f3b6`)
başka bir şey. Yani skorlama ölçütü, gözlemle aynı commit'te değişti. Ön-kayıt disiplini
iddia eden bir pakette bu, ön-kayıtlı olması gereken en son şeyin ön-kayıtsız olması
demek. Ve etkilediği tek satır, Deney A'nın **manşet satırı**.

Ama ağırlığı sınırlayan iki şey var, ve bunlar `deviations.md`'de zaten yazılı:

1. Etkilenen satır (B = UNLIMITED) **zaten ayırt edici güç taşımıyor**: ≥ 0.9997 tahmin
   eden her model orada MATCH alır. Round-2 §2.3 bunu söylemiş.
2. Deney A'nın bilgi taşıyan beş satırı (B = 1, 2, 3, 5, 10, her biri N = 10 000) EPS'ten
   tamamen bağımsız MATCH. Rezidüeller: −0.0025, −0.0018, −0.0009, −0.0043, +0.0041.

**Yargı: R1 kabulü bloke etmez, ama "6/6 MATCH" manşetini bloke eder.** Doğru ifade:
"beş bilgi taşıyan hücrede 5/5; altıncı hücre (UNLIMITED) yapı gereği ayırt edici değil
ve verdict'i kayıt sonrası eklenen 1e-9 toleransına bağlı". Bu cümle yazılırsa R1
minör'e düşer. Yazılmazsa, hakem `b_sweep.csv`'nin `ci_high = 1.0` yazdığını ama gerçek
float'ın 0.9999999999999999 olduğunu keşfeder ve bunu "yayımlanan CSV'den doğrulanamayan
verdict" diye yazar — çünkü öyle.

## 1.4 Bu kaydı yayımlamak mı gizlemek mi?

**Yayımlayın. Tereddütsüz.** Dört gerekçe, güçlüden zayıfa:

1. **Gizlemek zaten mümkün değil.** R1 `exp_a_bsweep.py`'nin iki commit'i arasındaki
   diff'te; R2 `exp_b_localrelay.py`'de `one_trial_retry()` olarak duruyor; R8 `git log`'da
   `9ce71f8` olarak duruyor; D1 `predictions_localrelay.csv`'de 1000, `local_relay.csv`'de
   300 yazıyor. Artefakt değerlendirmesi olan her venue bunları bulur. Yayın sonrası
   bulunan beyansız sapma, düzeltme değil geri çekme maliyetidir.
2. **Kayıt, üç model hatasını "güvenilmez"den "denetlenmiş"e çeviren tek şey.** Bölüm 2'ye
   bakın: savunma kaydın kendisi.
3. **K6 zaten bu kayıt.** Gizlerseniz altı katkıdan birini silmiş olursunuz ve geriye
   kalan beşinin hiçbiri metodolojik değil.
4. **R2 ve R8'in tek savunması beyan.** İkisi de nicelenemiyor. Nicelenemeyen bir riski
   yazmamak, onu yok etmiyor; sadece hakemin bulmasını bekliyor.

Dürüst olmak gerekirse maliyeti de söyleyeyim: **R8'i bu netlikte yayımlamak, bu turda
üst düzey bir venue'da kabul şansını düşürür.** Doğru tepki kaydı kısaltmak değil,
**iddiaları kaydın taşıyabileceği boyuta indirmek** (Bölüm 3).

Bir uyarı: kaydın **uzunluğu** bir risk. 42 KB'lık bir sapma dosyası, aceleci bir hakemde
"bu kadar sapma varsa çalışma dağınık" izlenimi yaratır. Çözüm silmek değil, **kaydın
başına 10 satırlık bir karne koymak**: kaç madde, kaçı verdict'i etkiliyor (cevap: R1 → 1
satır, §8 → 1 satır, geri kalan 0), kaçı açık (cevap: R2, R8). Şu an bu özet yok;
`EVIDENCE_INDEX.md`'nin "What an artefact evaluation should not miss" bölümü en yakını ve
`deviations.md`'de değil.

---

# BÖLÜM 2 — ÜÇ MODEL HATASI

| # | Hata | Yön | OOS doğrulama |
|---|---|---|---|
| M2 | P(K ≤ r) → **P(K ≤ r−1)**; saldırganın kendi başarılı auth'u bir rotasyon slotu yiyor | saldırgan abartılmış (r=2: 0.335 → 0.000) | **Var** — r ∈ {4,7}, ayrı commit'te ön-kayıtlı |
| §8 A2 relay | N = T/T_delivery → N = T/max(T_delivery, T_rtt); 15000 → 6914 | saldırgan abartılmış (ω=1700: 0.999853 → 0.982893) | **Yok** |
| §9 N budget | max → **ölçülen** T_round; 6914 → 1918 | saldırgan abartılmış (ω=1700: 0.982893 → 0.6765) | **Yok** |

## 2.1 "Sonuçlar muhafazakâr" savunması — geçersiz, ve ters yönde geçersiz

Yazarların planladığı savunmanın mantık hatası şu: **bu makalenin iddiası bir saldırının
işlediğidir.** Saldırganı abartan bir model, savunmayı test eden bir makalede muhafazakâr
olur; **saldırıyı raporlayan bir makalede sonucu şişirir.**

Somut olarak, üç hatanın da düzeltilmesi paketin kendi iddialarını **zayıflattı**:

- K3'ün taşıdığı sayı 6914 → 1918'e düştü; ω = 1700'de saldırgan kazanma olasılığı
  0.982893 → 0.6765'e düştü. Yani "shopping her yerde çalışıyor" iddiası, düzeltmelerden
  sonra "shopping loopback'te bile ω = 1700'de üçte bir oranında başarısız" hâline geldi.
- M2 düzeltmesi rotasyonu **daha uygulanabilir** yaptı (eğri bir r sağa kaydı), yani
  K5'in "rotasyon yetmez" tarafını zayıflattı.

Buna ek olarak `deviations.md` S4 aynı yöne bir dördüncü katman ekliyor: okuma bacağı
gerçek IMAP değil, oracle endpoint'i; yani **ölçülen bütçeler de üst sınır**, gerçek
saldırgan daha yavaş. Enjekte gecikme koşusunda üç gözlemin üçünün de tahminin **altında**
çıkması (0.800/0.200/0.020 vs 0.825/0.255/0.024) bu sınırla tutarlı.

Dolayısıyla doğru cümle "sonuçlarımız muhafazakâr" değil:

> **"Modellerimiz saldırganı sistematik olarak fazla kredilendirdi; her düzeltme
> saldırganı zayıflattı; ölçülen bütçeler hâlâ üst sınır. Raporladığımız saldırı başarı
> oranları bu nedenle üst sınırdır, ve gerçek dağıtımlarda daha düşük olacaktır."**

Bu cümle savunulabilir, doğru ve pakette zaten kanıtlı. "Muhafazakâr" kelimesi
savunulamaz ve hakemi kışkırtır.

## 2.2 "Modelleriniz güvenilmez" denir mi? — Kısmen, ve hangi kısımda önemli

Üç hata **bağımsız değil**. §9.3 kendisi söylüyor: "This is the same class of error §8
corrected, one level down." İkisi de bütçeyi bacaklardan kapalı formla bestemekten
kaynaklandı. M2 farklı bir sınıf (durum makinesi semantiği), ama o da aynı kökten:
**model sunucunun ne yaptığından değil, protokolün ne olması gerektiğinden türetilmiş.**
Saldırganın kendi auth'unun rotasyon sayacını artırdığını hiçbir kağıt-üstü model
söylemez; ancak koda bakan söyler.

Bu, benim gözümde **paketin en ilginç ve en az sahiplenilmiş bulgusu**. Üç hata birden
şunu kanıtlıyor: *bu tür şemalarda analitik saldırı modeli sistematik olarak yanlıştır ve
yanlışlığın yönü öngörülebilir.* K1'in gerçek deltası bu — Aspinall & Just'ın rekürsiyonu
değil, rekürsiyonun implementasyonda tutmadığı yer.

Ama iki sert kısıt var:

1. **Üçünden ikisinin out-of-sample doğrulaması yok.** §8 ve §9 gözlemden türetildi ve
   aynı gözlemle "doğrulandı". §9.6'daki binom testleri (N = 6914 için p ≈ 4×10⁻¹¹,
   N = 1918 ve 2623 için sıradan) modeli reddetmeye yeter, **kabul etmeye yetmez** —
   ölçülen N zaten o veriden geldi. `deviations.md` ve §9 bunu ikisi de açıkça yazıyor,
   ama figür ve tablo yazmıyor (Bölüm 6).
2. **Düzeltilmiş modelin tek gerçek sınavı D2 kapanış koşusu**, ve o da paketin kendi
   inşa ettiği ortamda, n = 50 ile. ω = 1700 hücresinde aralık 6–188 arası her bütçeyi
   kabul ediyor: bu bir doğrulama değil, bir tutarlılık gözlemi.

**Yargı:** "modelleriniz güvenilmez" denmez; **"model kuruculuğunuz güvenilmez, ölçümünüz
güvenilir"** denir. Ve bu, doğru çerçevelenirse bir kusur değil bir bulgudur — ama
ancak K1/K3 bu şekilde yeniden yazılırsa. Şu anki hâlinde (`table2_summary.csv`:
"corrected model, same cells: 21/21") tam tersini söylüyor: düzeltilmiş modelin türetildiği
veriye uyduğunu bir başarı olarak raporluyor. Bu **döngüsel** ve bir hakem bunu ilk
sayfada yakalar. Round-1 N14 bunu zaten söylemiş; hâlâ dosyada.

---

# BÖLÜM 3 — KATKI BAŞINA VERDICT

## K1 — Kısmi-kimlik-bilgisi şemasında sır kurtarmanın canlı ölçümü
### **DEFENSIBLE**, ama iddia edildiği cümleyle değil

Kanıt sağlam: `attack_results.csv` üç konfigürasyonda `obs_to_first_live_auth` ölçüyor —
3.44 (PS L=6, N=500), 11.963 (CONT L=10, N=300), 9.163 (ARB L=10, N=300) — ve
`design_space.csv`'nin analitik E[k] değerleriyle (3.50 / 12.582 / 8.9432) üçü de MATCH.
İkisi (CONT L=10, ARB L=10) `predictions_phase4.csv`'de **önceden kayıtlı**. Bu, canlı bir
implementasyonda alınmış, ön-kayıtlı, model-eşleşen bir ölçüm.

**İki düzeltme zorunlu:**

1. `scoop_check.md`'nin K1 delta cümlesi "**canlı kilitleme altında** ölçülmesi" diyor.
   **Bu veriyle desteklenmiyor.** `attack_results.csv`'deki *her* collector satırında
   `defenseMode = NONE`. Kilitleme altında ölçülen tek şey `shopping_capped`
   (`defenseMode = BOTH`, 0.114) ve o bir collector hücresi değil. "Canlı kilitleme
   altında" ibaresi silinmeli.
2. Delta'nın gerçek içeriği E[k]'nin ölçülmesi değil — o zaten modele uyuyor, yani
   2013'ün rekürsiyonunu tekrar ediyor. Gerçek delta **M2 bulgusudur**: saldırganın kendi
   başarılı auth'u bir rotasyon slotu tüketiyor, dolayısıyla efektif bütçe r değil r−1.
   Bu, analitik modelin veremeyeceği, yalnızca çalışan sistemden çıkan bir bulgu, ve
   out-of-sample doğrulaması olan tek düzeltme. K1'in manşeti bu olmalı.

`scoop_check.md`'nin uyarıları geçerli ve `references.bib` onları kapatmış görünüyor:
`aspinall2013partial`, `just2012dual`, `mourouzis2016partial`, `hopper2001human`,
`asghar2015linearization`, `ding2025htotp` hepsi var (45 kayıt, `literature.csv`'nin
`must_cite = yes` sayısı da 45 — birebir örtüşüyor).

## K2 — Issuance muhasebesi, deneme kilitlemesinden ayrı bir kontrol sınıfıdır
### **DEFENSIBLE** — paketin en güçlü ampirik bloğu

`b_sweep.csv`, lockout **3'te sabit** tutulup B ∈ {1,2,3,5,10} taranıyor, her hücre
N = 10 000. Gözlenen 0.0392 / 0.0798 / 0.1190 / 0.1874 / 0.3507; model
1−(1−1/24)^B = 0.041667 / 0.081597 / 0.119864 / 0.191681 / 0.346620. Beşinde de MATCH,
rezidüeller ±0.004 içinde ve `discrepancy_note.md` §5'e göre işaretleri sürüklenme
göstermiyor (toplam −1.07σ). Kilitleme sabitken başarının **yalnız B ile** hareket
etmesi, tam olarak iddia edilen ayrımdır. Bu blok EPS'ten (R1), retry'den (R2), host
durumundan (R8) ve D2'den **bağımsız** — pakette bunu söyleyebildiğim tek blok.

İki kısıt metinde durmalı: (a) süpürme yalnız A3 (oracle) kolunda; (b) UNLIMITED satırı
ayırt edici değil ve R1'e bağlı — atın ya da "bilgi taşımıyor" diye işaretleyin.

Öncelik riski: `bond2014preplay` ile ilkenin aynı olduğu `scoop_check.md`'de kabul
edilmiş. Delta ("issuance-tarafı bütçe, deneme-tarafı kilitlemeden ayrı bir kontrol
sınıfıdır ve kilitleme körken belirleyici olan odur") bu veriyle ölçülmüş durumda. Delta
cümlesi bu hâliyle savunulabilir.

## K3 — Shopping direnci pencere başına issuance sayısına bağlıdır; bu sayı türetilemez, ölçülmelidir
### Negatif hâli **DEFENSIBLE**; herhangi bir sayı alıntılandığı anda **WEAK**

"Türetilemez" iddiası pakette **üç bağımsız kez** kanıtlanmış, ve ironik biçimde paketin
kendi başarısızlıklarıyla:

- kapalı form 6914 dedi, ölçüm 1918 dedi (**3.6×**), ve ön-kayıtlı P ω = 1700'de
  reddedildi (38/50 gözlem, p ≈ 4×10⁻¹¹);
- aynı ortamda aynı oturumda iki farklı konfigürasyon 1918 ve 2623 verdi (**1.37×**, §9.7);
- aynı hücre aynı makinede farklı oturumda 1918 ve 4327.5 verdi (**2.26×**, R8).

Bu üçlü, "N bir dağıtımın türetilebilir sabiti değildir" iddiasını benim gözümde
kanıtlanmış sayar. **Ama aynı üçlü, K3'ün pozitif tarafını yok ediyor:** R8'den sonra
`fig4`'ün başlık anotasyonu ("N must be measured per deployment") paketin kendi verisiyle
çelişiyor — `deviations.md` R8 açıkça "it must be measured *per run*" diyor. Koşum başına
ölçülmesi gereken bir büyüklük, bir güvenlik parametresi olarak neredeyse kullanışsızdır,
ve makale bunu sahiplenmek zorunda.

Somut sonuç, hesaplayarak: R8 oturumunun T_round'u (0.020813 s) ile N = 4324 ve
ω = 1700 için model P = **0.9217**. Gözlenen 0.760, CI [0.6259, 0.8570]. Yani **saldırı o
oturumda koşulsaydı model yine reddedilirdi** — veya nokta eğrinin çok üstüne çıkardı.
Fig4'ün loopback noktasının eğrisiyle uyumu, oturuma bağlı bir tesadüftür. Bu, K3'ün
DEFENSIBLE/WEAK sınırındaki yerini belirliyor.

**WEAK'i DEFENSIBLE yapacak ek kanıt (net):** ω = 1700 `local_sink` STEP B hücresini
(50 deneme) **iki farklı oturumda**, her seferinde aynı oturumun STEP A kapasitesiyle
eşleştirerek koşun ve host durumunu (uptime, CPU frekansı, termal, eş zamanlı yük)
kaydedin. İddia şu olur ve ölçülür: *N oturuma göre 2×'ten fazla değişir, ama
P = 1−(1−1/ω)^N ilişkisi her oturumda kendi ölçülen N'siyle tutar.* Bu, K3'ü "kaotik bir
sayı" olmaktan çıkarıp "form doğru, parametre yerel" hâline getirir. Şu an bu koşu yok;
R8 sadece STEP A'yı, sadece ω = 24'te, 4 pencerede koştu.

## K4 — Ölü karakter kuralı: L > 2·m_max olan karakterler hiç istenmez
### **WEAK** — kural yazıldığı genellikte **yanlış**

`scoop_check.md` K4'e NOVEL verdi ve muhtemelen haklı (DBLP `"partial password"` tüm
zamanlarda 6 kayıt, hepsi okunmuş). Ama katkı, ifade edildiği hâliyle paketin kendi
verisiyle çelişiyor:

`design_space.csv`, `m = agg` (m_max = 4, yani 2·m_max = 8) satırları:

| policy | L | deadChars | max(0, L − 2·m_max) |
|---|---|---|---|
| PREFIX_SUFFIX | 10 | **2** | 2 ✓ |
| CONTIGUOUS | 10 | **0** | 2 ✗ |
| ARBITRARY | 10 | **0** | 2 ✗ |

Kural yalnız PREFIX_SUFFIX altında geçerli — ki mekanizması bu: prefix/suffix seçici
`range(0,k)` veya `range(n−k,k)` döndürüyor, ortadaki pozisyonlara hiç erişemiyor.
CONTIGUOUS ve ARBITRARY tüm pozisyonlara erişebiliyor, ölü karakter yok. **Ve `fig3(b)`
bu çelişkiyi panelin içinde taşıyor**: alt satırda "contiguous L = 10" on karesi de dolu,
sağında `dead 0` yazıyor, hemen altında ise `dead characters = max(0, L − 2m_max)` formülü
duruyor. Formül o satır için 2 verir. Okuyucu paneli 10 saniye incelerse formülün
yanlışlandığını görür.

**WEAK'i DEFENSIBLE yapacak iki şey:**

1. **Ücretsiz ve zorunlu:** kuralı politikaya koşullayın — "PREFIX_SUFFIX altında ölü
   karakter sayısı max(0, L − 2·m_max)'tir; CONTIGUOUS ve ARBITRARY altında sıfırdır" —
   ve fig3(b)'nin altındaki formülü buna göre düzeltin. Bu düzeltilince K4 zaten
   `design_space.csv`'nin üç satırıyla kanıtlı hâle gelir.
2. **Katkı ağırlığı için:** `scoop_check.md`'nin kendi uyarısı geçerli — bu bir aritmetik
   sonuç, teorem değil. Katkı olarak taşıması **ölçülmüş kullanılabilirlik maliyetine**
   bağlı ("kullanıcı L=10 karakter ezberliyor, %20'si hiç sorulmuyor" → ezberleme yükü
   boşa). Pakette hiç kullanıcı verisi yok ve bu turda üretilemez. Bu yüzden K4'ü
   **tasarım-uzayı bulgusu** olarak sunun, ana katkı olarak değil.

## K5 — Rotasyon periyodunun uygulanabilirliği segment politikasına bağlıdır
### **WEAK**

Kanıt zinciri: `fig6` üç eğri çiziyor; **üçü de model**. Betiğin kendi yorumu: "All three
curves are MODEL". Ölçüm yalnız PREFIX_SUFFIX L=6 için var (6 r değeri, `table2_calibration.csv`),
ve o da figürde **kasıtlı olarak çizilmiyor** (`fig6_rotation_viability.py:90–96`:
"The observations are NOT drawn"). Yani K5'in karşılaştırdığı üç konfigürasyondan ikisinin
(ARBITRARY L=10, CONTIGUOUS L=10) rotasyon davranışı ne ölçülmüş ne ön-kayıtlı; sadece
Monte-Carlo. Üstelik eğrileri üreten model (P(K ≤ r−1)) PS L=6 verisinden **post-hoc
türetilmiş** ve diğer iki politikaya **varsayımla** taşınmış.

Ayrıca K5'in mekanizma iddiası ("aynı mekanizma, yani erişilebilir pozisyon kümesi, hem
K4'ü hem rotasyon fizibilitesini belirliyor") pakette hiçbir yerde **test edilmiyor** —
sadece iki ayrı analiz yan yana konuyor.

**WEAK'i DEFENSIBLE yapacak ek kanıt (ucuz, bu hafta koşulabilir):** collector M2_ON
hücrelerini ARBITRARY L=10 ve CONTIGUOUS L=10 için r ∈ {5, 6, 8} 'de, her hücre 300–500
deneme, **ön-kayıtlı** olarak koşun. Bu 6 hücre; mevcut r=4/7 hücreleri 500 denemeyle
koşuldu ve `mailMode = NOOP` olduğu için ucuzlar. Sonuç ölçülürse fig6'nın üç eğrisi de
en az bir ampirik noktaya oturur ve K5 model-karşılaştırması olmaktan çıkar. Bu koşu
yapılmadan K5 bir simülasyon sonucudur ve makale bunu böyle demek zorundadır.

## K6 — Metodoloji: ön-kayıt + out-of-sample doğrulama + tam sapma kaydı
### **WEAK**

Uygulamanın kendisi ciddi ve pakette görünür: `prereg_guard.py` `preregistration/`'a
`--force` ile bile yazmayı reddediyor; blob id'leri taşımanın byte-özdeş olduğunu
kanıtlıyor; `Makefile`'ın `figures:` hedefi artık hiçbir üreteci çağırmıyor. Round-2
5.1'in açtığı deliğin kapanışı temiz.

Ama "ön-kayıt" kelimesinin taşıdığı iddia, kaydın taşıyabileceğinden büyük — ve
`preregistration/README.md` bunu **kendisi** listeliyor:

- **Üçüncü taraf zaman damgası yok.** Tek partinin kendi saatindeki lokal commit'ler.
  Commit tarihleri yeniden yazılabilir; push receipt yok, OSF/Zenodo/OpenTimestamps yok.
  Bir hakem için "pre-registration" kelimesinin anlamı budur ve bu kayıt onu karşılamıyor.
- **Phase-4 penceresi 15 dk 40 sn.** Tek out-of-sample doğrulama bu pencerede; ve K1'in
  tek OOS'u, K5'in tek dolaylı desteği, "düzeltilmiş model bağımsız veriyle sınandı"
  cümlesinin tamamı buna dayanıyor.
- **178 hücrenin 18'i koşuldu (%10.1).** 159 DROPPED, 74'ü çıplak "(time)" gerekçesiyle.
  Ön-kayıtlı hücre sayısını çalışmanın boyutu diye sunmak 159 hücre şişirir; `coverage.csv`'yi
  kapsama diye sunmak 13 hücre eksiltir (S3).
- Skorlama kuralı (R1) ve test edilen ikili (R8) kayıttan **sonra** değişti. İkincisi
  regresyonla aklandı ama kaydedilmiş sayıları yeniden üretemedi.

**WEAK'i DEFENSIBLE yapacak ek kanıt:** (a) mevcut `preregistration/` ağacının blob
hash'lerini bugün OpenTimestamps ya da OSF'e mühürleyin — geçmişi kanıtlamaz ama
"kayıt bu tarihten sonra değişmedi"i kanıtlar ve bunu dürüstçe böyle yazın; (b) K6'yı
"ön-kayıt yaptık" yerine **"ön-kaydın güvenlik ölçümünde neye mal olduğunu raporladık"**
diye çerçeveleyin — çünkü paketin gerçekten yeni olan tarafı budur: üç model hatası,
bir yanlışlanmış manşet, %10 kapsama ve 17 maddelik sapma kaydı. `herley2017sok`'a
dayanan bu çerçeve savunulabilir. "İlk kez" ya da "tam ön-kayıt disiplini" savunulamaz.

## Özet tablo

| İddia | Verdict | Bloke eden tek şey |
|---|---|---|
| K1 | **DEFENSIBLE** (delta yeniden yazılırsa) | "canlı kilitleme altında" ibaresi veriyle çelişiyor |
| K2 | **DEFENSIBLE** | — (UNLIMITED satırını manşetten çıkarın) |
| K3 | **DEFENSIBLE** (negatif hâl) / **WEAK** (her sayı) | R8: kapasite oturumdan oturuma 2.26× |
| K4 | **WEAK** | kural politikaya koşullanmamış; fig3(b) formülü kendi panelini yanlışlıyor |
| K5 | **WEAK** | üç eğrinin ikisi ne ölçülü ne ön-kayıtlı |
| K6 | **WEAK** | üçüncü taraf zaman damgası yok; %10.1 kapsama |

---

# BÖLÜM 4 — HAKEM RAPORU, İKİ PAS

## PAS A — Q3 dergi hakemi (ör. *Computers & Security*, *IEEE Access*, *JISA*)

Bu hakem uygulamalı bir sistem çalışması bekler, ölçüm titizliğini ödüllendirir, negatif
sonucu kabul eder, ve "tek dağıtım" itirazını sınırlama bölümüyle geçirir.

### MAJOR (revizyon şart)

**A-M1. `deviations.md` D2 ve `model_corrections.md` §8.6, fig4 hakkında yanlış beyanda
bulunuyor.** İkisi de "figür yeniden üretilmedi, betiğe dokunulmadı" diyor; `967a78b`
figürü yeniden üretti, betik 14 Ağu 00:13'te değişti, PNG 00:17'de yazıldı. Sapma kaydında
yanlış beyan, kaydın tamamının güvenilirliğini sorgulatır. Düzeltin.

**A-M2. Fig4'teki sağ referans çizgisi "public SMTP rate" etiketli, ama oradaki üç ölçüm
noktası kamu relay'inden değil.** Enjekte edilen `Thread.sleep` ile üretilmiş ikame
ortamdan geliyorlar (`environment = local_sink_injected_delay`). Betik bu tercihi
gerekçelendiriyor ("it marks the rate, not the provider") ama **figürde bu ayrım yok**.
Figürü tek başına okuyan hakem "Gmail üzerinde 0.80/0.20/0.02 ölçtüler" diye anlar. Etiket
"public SMTP rate (**simüle edilmiş, `deviations.md` D2**)" olmalı ve o üç işaretçi
diğerlerinden görsel olarak ayrılmalı (içi boş / kesikli).

**A-M3. `table2_summary.csv` döngüsel bir başarı raporluyor.** "corrected model, same
cells: 21/21" — düzeltilmiş model bu 21 hücrenin 4'ünden türetildi. Türetildiği veriye
uyması bir doğrulama değil. Tablo iki satıra ayrılmalı: *ön-kayıtlı model 18/21*,
*out-of-sample doğrulama 2/2*. "21/21" satırı ya silinmeli ya da "in-sample fit, not a
test" diye etiketlenmeli.

**A-M4. Fig3(b)'nin formülü kendi panelini yanlışlıyor.** `dead = max(0, L − 2m_max)`,
gösterilen "contiguous L = 10" satırı için 2 verir; panel 0 gösteriyor ve
`design_space.csv` de 0 diyor. Formül PREFIX_SUFFIX'e koşullanmalı (K4).

**A-M5. Deney C'nin sayıları yeniden üretilemiyor ve makale bunu manşette taşımalı.**
R8: 1918 vs 4327.5 issuance, aynı hücre/kod/makine, farklı oturum. Bu, `fig4`'ün loopback
noktasının x konumunun oturuma bağlı olduğu anlamına gelir; hesapladım, R8 oturumunun
round time'ıyla ω=1700 modeli 0.9217 verir ve gözlenen 0.760'ın CI'sinin (üst sınır
0.857) dışında kalır. "N per deployment" anotasyonu "per run" olmalı.

**A-M6. R2 nicelenemiyor ve etkilediği hücre paketin tek ayırt edici Deney-B hücresi.**
Retry sayısı kayıtlı değil; ω = 1700 hücresi 300/300. `local_relay.csv`'nin ω = 1700
satırı, retry bias'ı sınırlanana kadar bir kanıt olarak kullanılmamalı. En ucuz çözüm:
hücreyi `retries`/`errs` kolonlarıyla yeniden koşun (300 deneme).

### MINOR

- `coverage.csv` 178 hücrenin 18'ini kapsıyor; Phase 4 / Exp A / Exp B'nin 13 koşulan
  hücresini kapsamıyor (S3). Her iki sayı da metinde birlikte durmalı.
- `local_relay.csv` kol / savunma modu / segment politikası kolonlarını taşımıyor (S2);
  Deney B'nin konfigürasyonu kayıttan doğrulanamıyor.
- B = UNLIMITED satırı ayırt edici değil ve verdict'i kayıt-sonrası EPS'e bağlı (R1);
  "6/6 MATCH" yerine "5/5 bilgi taşıyan hücre" yazın.
- Fig6 tek ampirik içeriğini kasıtlı olarak gizliyor (6 ölçülmüş r noktası, CI'lı).
  Rezidüellerin küçük olması onları çizmemenin gerekçesi değil — düzeltilmiş modelin
  ön-kayıtlı hâlinin r=2,3,5'te yanlışlandığı ancak noktalar çizilirse görülür.
- Fig2'nin üç çubuğu aynı anda hem politikayı hem L'yi değiştiriyor (CONTIGUOUS L=8 →
  CONTIGUOUS L=6 → PREFIX_SUFFIX L=6). "5.8× fewer than Eq. 12 claims" ifadesi farkın
  tamamını iddiaya yüklüyor; oysa farkın bir kısmı konfigürasyon seçimi.
- İki `T_rtt` ölçümünün ham artefaktı yok (§7.2), yalnız üreteç başlığında literal.
- `shopping_feasibility.csv`'nin en küçük t değeri 0.05 s; fig4'ün loopback noktası
  0.047 s'de, yani tablo-karşı-eğri assert'inin **dışında**. Tabloya 0.047 satırı eklenmeli.

### Karar
**MAJOR REVISION.** A-M1 ile A-M4 masa başında düzeltilebilir (yeni koşu gerektirmez);
A-M5 ve A-M6 iddia daraltmasıyla veya iki ucuz yeniden koşumla kapatılabilir. Bu venue'da
kabul edilebilir bir çalışma var.

## PAS B — Q2 dergi hakemi (ör. *IEEE TIFS*, *ACM TOPS*, *Computers & Security* üst bandı)

Bu hakem "tek sistem üzerinde ölçüm" için genellenebilirlik ister, ön-kayıt iddiasını
kelimesi kelimesine test eder, ve novelty'yi `scoop_check.md`'nin kendi tablosundan okur.

### MAJOR

**B-M1. Ölçümler yeniden üretilebilir değil ve bunu paketin kendisi kanıtlıyor.** R8
tablosu: aynı hücre, aynı ikili, aynı makine, 2.26× fark; ve pakette hiçbir koşum host
durumunu kaydetmiyor, yani iki koşum sonradan uzlaştırılamıyor. Ölçüm makalesinin merkezi
niceliği (N_window) bu durumda bir güvenlik parametresi değil, bir oturum artefaktıdır.
Kabul için: kaydedilmiş host durumu altında, en az iki oturumda, tam hücre regresyonu.

**B-M2. Manşet sayıların üretildiği ortamı yazarlar kendileri inşa etti.** 0.83/0.26/0.02
kamu relay'inde ölçülmedi (D2); ölçüldüğü ortam `Thread.sleep` ile kalibre edilmiş bir
ikame. Geçerlilik kontrolü (STEP 1, p50 = 41 vs 41) ciddi ve saldırıdan önce koşulmuş —
bunu takdir ediyorum — ama ikame, provider'ın kendi davranışını (kuyruklama, throttling,
yük altında gecikme sürüklenmesi, ve kotanın kendisi ki o da bir savunmadır) yapı gereği
gösteremez. Kamu relay'i olmadan bu sayılar bir dağıtım hakkında değil, bir simülasyon
hakkındadır.

**B-M3. Ön-kayıt iddiası üçüncü taraf kanıtı taşımıyor.** Tek partinin lokal commit'leri,
tek saat, push receipt yok. Phase-4 out-of-sample penceresi 15 dk 40 sn ve paketin tek
gerçek OOS doğrulaması o pencerede. K6 bu hâliyle bir metodoloji katkısı değil, bir
metodoloji **niyeti**.

**B-M4. Üç model hatası, ikisi out-of-sample doğrulamasız, üçü aynı yönde.** §8 ve §9
gözlemden türetildi ve aynı gözlemle sınandı. §9.6'nın binom testleri modeli reddeder,
kabul etmez. "Muhafazakâr" savunması bu makale için ters yönde geçersizdir (saldırı
raporlayan bir çalışmada saldırganı abartmak sonucu şişirir, korumaz).

**B-M5. Kapsama %10.1 ve iddialar kapsamanın üstünde konuşuyor.** 178 ön-kayıtlı hücrenin
18'i koşuldu; K5'in üç konfigürasyonundan ikisi hiç ölçülmedi; K1'in üç E[k] noktasından
biri ölçüldü diğer ikisi 300 denemeyle; K4'ün tek kanıtı sunucunun startup'ta yazdığı bir
türev tablo.

**B-M6. Novelty, yazarların kendi taramasına göre altı iddianın beşinde kısmi.**
`scoop_check.md` K1/K2/K3/K5/K6 için PARTIALLY COVERED veriyor; tek NOVEL olan K4 ise
(bkz. Bölüm 3) yazıldığı genellikte yanlış ve kullanılabilirlik maliyeti ölçülmemiş.
Delta cümleleri makalenin merkezine konmadıkça bu paket "bilinen bir zafiyet ailesinin
bir implementasyonda tekrar gösterilmesi" olarak okunur.

### MINOR
Q3'ün MINOR listesinin tamamı, artı: `discrepancy_note.md`'nin kendi kabul ettiği açık
uç (24 kural sınıfı üzerinde χ² koşulamıyor, ham `rule_key` loglanmamış); Deney B'nin
hız sınırını bir müdahale olarak uygulamaması (§8.5) — yani `local_relay.csv`'nin
tamamının bir model sınavı olarak değeri sıfır.

### Karar
**REJECT**, yeniden gönderim teşvikiyle. Bu venue için eksik olan revizyon değil, koşu:
B-M1 (kaydedilmiş host durumu altında çok-oturumlu regresyon) ve B-M2 (gerçek kamu relay'i
ya da ikinci bağımsız bir sağlayıcı) yeni deney gerektiriyor. Bunlar olmadan çalışma Q3
bandındadır ve orada iyi bir makaledir.

## İki pasın ayrıştığı yer

Q3 hakemi kanıt paketini **belge** olarak okuyor: eksikler yazılmışsa yönetilebilir.
Q2 hakemi **iddia** olarak okuyor: eksik yazılmış olması eksik olmadığı anlamına gelmiyor.
Fark tek bir maddede kristalleşiyor — R8. Q3 için R8 dürüst bir açık madde; Q2 için R8,
merkezi niceliğin ölçülemediğinin itirafı.

---

# BÖLÜM 5 — TEK CÜMLE

**Paketi reddettirecek tek şey R8'dir: paketin taşıyıcı niceliği olan pencere kapasitesi,
aynı kodda, aynı makinede, aynı hafta içinde 2.26× değişiyor, hiçbir koşum bunu
uzlaştıracak host durumunu kaydetmemiş, ve dolayısıyla Deney C'nin hiçbir sayısı — yazarlar
tarafından bile — yeniden üretilebilir değil.**

(İkinci sırada, ve daha kolay düzelen: fig4'ün "public SMTP rate" etiketli çizgisinin
altındaki üç noktanın kamu relay'inden gelmemesi.)

---

# BÖLÜM 6 — FİGÜRLER

Her figür için: kanıtladığı cümle, ve okuyucunun o cümleyi **figüre bakarak** kurup
kuramadığı.

## fig1_protocol — protokol şeması
**Cümle:** "Challenge e-postayla gidiyor ve HTTP yanıtında hiç dönmüyor."
**Kurulabiliyor mu: EVET.** (3) numaralı ok kesikli ve sunucudan kullanıcıya; (5)'te
yanıt HTTPS ile geri gidiyor; alt yazı bunu tekrar ediyor. Şema tek bakışta okunuyor.

**Ama figür makalenin katkısını göstermiyor** (round-1 N19 ile aynı görüş, bağımsız
vardım). Panelde |Ω| = 24 bir kutunun içinde tek sayı olarak duruyor; challenge'ın
*neden* 24 olduğu, segment seçiminin ne olduğu, saldırganın nereye girdiği yok. A2 ve A3
kollarının farkı — paketin yarısı bunun üzerine kurulu — şemada temsil edilmiyor.
Öneri: (3)'ün yanına A2'nin (mailbox) ve (1)-(2) arasına A3'ün (oracle) giriş noktalarını
koyun; şema o zaman hem protokolü hem tehdit modelini taşır.

## fig2_entropy_budget — challenge entropi bütçesi
**Cümle:** "İddia edilen 140 (7.13 bit), implemente edilen 92 (6.52), sevk edilen 24 (4.58);
sevk edilenin 3.00 biti mekanizmadan geliyor."
**Kurulabiliyor mu: HAYIR — okuyucu yanlış cümleyi kurar.**

Üç çubuk bir "bozulma merdiveni" gibi sunuluyor ama üçü aynı konfigürasyonun aşamaları
değil. `design_space.csv`'den, üreteç betiğinin kendi satırlarıyla:
`OM_CLAIM = CONTIGUOUS, L=8` (140), `OM_DESIGN = CONTIGUOUS, L=6` (92),
`OM_SHIP = PREFIX_SUFFIX, L=6` (24). Yani çubuklar arasında **hem politika hem L**
değişiyor. Sağdaki "5.8× fewer challenges than Eq. 12 claims" anotasyonu farkın tamamını
"iddia şişirilmiş"e yüklüyor; oysa 140 → 92 bir L farkı (8→6), 92 → 24 bir politika farkı
(contiguous → prefix/suffix). Betik bunu biliyor ve yorumunda yazıyor
("the claim silently assumes an 8-character TSW with contiguous segments") — **figürde
yazmıyor.**

Düzeltme: her çubuğun etiketine (politika, L) çiftini koyun, ve iki farkı ayrı ayrı
etiketleyin ("L: 8→6" ve "policy: contiguous→prefix/suffix"). Alt çubuğun 1.58/3.00
ayrışması iyi ve korunmalı.

## fig3_design_space — tasarım uzayı, iki panel
**Cümle:** "Sevk edilen konfigürasyon her iki güvenlik ekseninde de en kötüdür; ve
prefix/suffix'te L>2·m_max olan karakterler hiç sorulmaz."
**Panel (a): EVET.** Kesikli daire içindeki nokta sol-altta, yani hem en küçük |Ω| hem en
kısa sır ömrü. Eksen etiketleri yönü açıkça yazıyor ("higher = more shopping resistance",
"higher = longer secret lifetime"). Prefix/suffix serisinin L=8 ve L=10'da üst üste
binmesi ve yanındaki anotasyon ("L = 10 lands on L = 8") ölü karakter bulgusunu görsel
olarak kanıtlıyor. Bu paketin en iyi paneli.
**Panel (b): HAYIR — panel kendi formülünü yanlışlıyor.** Alt satır "contiguous L = 10",
on karesi de dolu, sağında `dead 0`; hemen altında `dead characters = max(0, L − 2m_max)`.
m_max = 4 için formül 2 verir, panel 0 gösteriyor. Okuyucu ya formülü ya paneli yanlış
sayar. Formül PREFIX_SUFFIX'e koşullanmalı (Bölüm 3, K4).

Küçük bir ek: panel (a)'da prefix/suffix L=8 ve L=10 aynı noktada; "L = 8, 10" etiketi bunu
söylüyor ama iki nokta üst üste olduğu için okuyucu tek gözlem sanabilir.

## fig4_shopping_feasibility — shopping fizibilitesi vs round time
**Cümle:** "A2 saldırganını hızlandıran şey teslim bacağı değil, tüm issuance turudur;
ölçülen tur süresine karşı çizildiğinde N = floor(90/T_round) modeli iki ortamda da tutar."
**Kurulabiliyor mu: HAYIR — iki ayrı nedenle, ve bu paketin en riskli figürü.**

1. **Etiket yanlış yönlendiriyor.** Sağdaki gri çizgi "public SMTP rate" diyor ve altındaki
   üç nokta `injected_delay_attack.csv`'den, yani paketin kendi inşa ettiği ikame ortamdan.
   Figürde "simulated" / "substitute" kelimesi **geçmiyor**. Okuyucunun kuracağı cümle
   "Gmail'de ölçtüler" olur; kuramayacağı cümle "2.131 s'lik bir `Thread.sleep` ile
   ölçtüler" olur. Betik gerekçeyi yorumda veriyor, figür vermiyor. **Bölüm 5'in ikinci
   maddesi budur.**
2. **Loopback'teki üç nokta aynı x'i paylaşıyor ama üçü aynı konfigürasyondan değil.**
   `rate_enforced_attack.csv`: ω=24 → PREFIX_SUFFIX L=6, ω=140 → CONTIGUOUS L=8,
   ω=1700 → ARBITRARY L=6. Ortak x, STEP A'nın PREFIX_SUFFIX L=6 medyanı (0.047 s). Ama
   §9.7 kapasitenin politikaya göre 1.37× değiştiğini ölçmüş: ω=1700 hücresi kendi içinde
   2623 issuance ölçtü, bu da T_round ≈ 0.0343 s demek. O noktanın doğru x'i 0.0343'tür;
   0.047'ye konduğu için eğrinin **üstünde** duruyor (+0.084). Betik bunu biliyor ve
   yorumunda açıklıyor; figür yine sessiz. Okuyucu "model sapıyor" der; doğrusu "nokta
   yanlış x'te".

Ayrıca `shopping_feasibility.csv`'nin en küçük satırı t = 0.05 s, yani loopback bölgesi
(0.047) tablo-karşı-eğri assert'inin dışında kalıyor — figürün doğrulama zinciri tam sol
uçta kopuyor.

Düzeltme, üçü de ucuz: (a) sağ çizgiyi "public-SMTP rate (simulated, D2)" yapın ve o üç
işaretçiyi içi boş çizin; (b) her noktanın yanına kendi politikasını yazın veya ω=1700
noktasını kendi ölçülen x'inde (0.0343) çizip x-hata çubuğu ekleyin; (c) tabloya 0.047
satırı ekleyin.

## fig6_rotation_viability — rotasyon fizibilitesi
**Cümle:** "Rotasyon bağımsız bir savunma değildir; uygulanabilirliği segment politikasına
bağlıdır — sevk edilen konfigürasyonda yalnız r = 2 koruyor."
**Kurulabiliyor mu: KISMEN — cümle kurulabiliyor ama dayanağı kurulamıyor.**

Üç eğri net ayrışıyor, %10 eşiği çizili, prefix/suffix eğrisi r=3'te eşiği kat kat aşıyor.
Görsel olarak cümle okunuyor. Sorun şu: **panelde tek bir ölçüm yok**, ve bu bir tercih —
betik satır 90–96: "The observations are NOT drawn." Gerekçe ("rezidüeller ≤ 0.038,
noktalar eğriyi kalınlaştırmaktan başka bir şey yapmıyor") bir okuyucu için geçerli
olabilir; bir hakem için değil, çünkü:

- prefix/suffix eğrisi bu 6 gözlemden **post-hoc türetildi** (M2 düzeltmesi). Noktalar
  çizilmediği için okuyucu, ön-kayıtlı eğrinin r=2,3,5'te yanlışlandığını ve şimdiki
  eğrinin bir düzeltme olduğunu figürden **göremez**;
- diğer iki eğri (arbitrary L=10, contiguous L=10) hiç ölçülmedi; hepsi aynı kalınlıkta
  ve aynı stilde çizildiği için okuyucu üçünün epistemik statüsünü ayıramaz.

Düzeltme: prefix/suffix eğrisine 6 gözlemi CI'larıyla koyun (r=2 noktası tam olarak
ön-kayıtlı modelin nerede öldüğünü gösterir); diğer iki eğriyi kesikli çizin ve legend'a
"model only" yazın.

## fig7_defenses — savunma etkisi, gözlem yeteneğine karşı
**Cümle:** "Issuance muhasebesi olmadan başarı gözlem yeteneğiyle ölçekleniyor
(0.12 / 0.83 / 1.00); M1 açıkken düz kalıyor."
**Kurulabiliyor mu: HAYIR — orta nokta bir gözlem-yeteneği sonucu değil, bir dağıtım
parametresi.**

Alt yazı dürüst: "filled = measured, open = derived". Ama A2/no-defence noktası (0.83)
`1−(1−1/24)^42` ve **42 = floor(90 / 2.131 s)**, yani kamu SMTP teslim gecikmesi. Aynı A2
saldırganı loopback'te 1.00 alıyor (`rate_enforced_attack.csv`, 50/50), enjekte gecikmede
0.80 alıyor. Yani figürün x ekseninde "A2" diye tek bir nokta yok; K3'ün tüm içeriği o
noktanın 0.80 ile 1.00 arasında dağıtıma göre gezmesi. Figür, paketin en büyük bulgusunu
tek bir işaretçiye sıkıştırıp yok ediyor.

İkinci mesele: A3 noktası (1.00) `N_A3 = 3284`'ten geliyor, ki bu dondurulmuş kayıttaki
`T_rtt = 0.0137 s`'nin türevi ve o ölçümün **ham artefaktı yok** (§7.2). Betiğin yorumu
her iki T_rtt değerinin de |Ω| = 24'te 1.0 verdiğini doğru söylüyor, yani sonuç etkilenmiyor
— ama figür 6 noktasının 4'ü türev, 2'si ölçüm, ve türevlerden biri artefaktsız bir
parametreye dayanıyor.

Düzeltme: A2 noktasını **aralık** olarak çizin (0.80–1.00, iki ölçülen uç) ve yanına
"deployment-dependent, see Fig 4" yazın. Bu, figürü zayıflatmaz — K3'ü figüre sokar.

## Figür özeti

| Figür | Cümle kuruluyor mu | En ciddi sorun |
|---|---|---|
| fig1 | Evet | tehdit modeli (A2/A3) şemada yok |
| fig2 | **Hayır** | üç çubuk iki değişkeni birden değiştiriyor; "5.8×" farkın tamamını iddiaya yüklüyor |
| fig3(a) | Evet | — (paketin en iyi paneli) |
| fig3(b) | **Hayır** | formül `max(0, L−2m_max)` kendi panelindeki contiguous satırıyla çelişiyor |
| fig4 | **Hayır** | "public SMTP rate" etiketi ikame ortamı işaretliyor; ω=1700 noktası yanlış x'te |
| fig6 | Kısmen | tek ampirik içerik kasıtlı çizilmemiş; üç eğrinin statüsü ayrılmıyor |
| fig7 | **Hayır** | A2 noktası tek değer olarak çizilmiş, oysa 0.80–1.00 arası dağıtıma bağlı |

Altı figürden dördü, kanıtlaması gereken cümleyi okuyucuya kurdurmuyor. Hepsinde gerekçe
üreteç betiğinin docstring'inde yazılı — yani yazarlar sorunları biliyor ve figüre değil
koda yazmışlar. Bir hakem docstring okumaz.

---

# KAPANIŞ

Bu paket, gördüğüm güvenlik ölçüm paketlerinin üst yüzdelik diliminde bir **denetim
kaydına** sahip ve alt yüzdelik dilimde bir **yeniden üretilebilirlik kaydına**. İkisi
aynı anda doğru ve çelişmiyorlar: her şeyi yazmışlar, yazdıkları şeylerden biri de
sayıların tutmadığı.

Yayınlanabilir mi: **evet, Q3 bandında, altı masa-başı düzeltmesi ve iki ucuz yeniden
koşumla.** Q2 bandında değil — orada eksik olan yazım değil, koşu.

Yapılacaklar, ucuzdan pahalıya:

1. `deviations.md` D2 ve `model_corrections.md` §8.6'daki fig4 cümlesini düzeltin. *(2 cümle)*
2. `table2_summary.csv`'nin "21/21" satırını "in-sample fit" diye etiketleyin. *(1 satır)*
3. fig3(b) formülünü politikaya koşullayın; K4'ü aynı şekilde yeniden yazın. *(1 satır + 1 paragraf)*
4. fig4'ün sağ çizgisini "simulated" diye işaretleyin, o üç noktayı içi boş çizin. *(betikte 3 satır)*
5. fig7'nin A2 noktasını 0.80–1.00 aralığı yapın. *(betikte ~5 satır)*
6. fig6'ya 6 gözlemi CI'larıyla koyun, model eğrilerini kesikli yapın. *(betikte ~8 satır)*
7. `deviations.md`'nin başına 10 satırlık karne ekleyin. *(1 tablo)*
8. Deney B ω=1700 hücresini `retries`/`errs` kolonlarıyla yeniden koşun (R2). *(300 deneme)*
9. K5 için ARBITRARY L=10 ve CONTIGUOUS L=10'da r ∈ {5,6,8} collector hücrelerini
   **ön-kayıtlı** koşun. *(6 hücre × 300–500 deneme, NOOP mail — ucuz)*
10. ω=1700 `local_sink` STEP B'yi iki ayrı oturumda, host durumu kaydedilerek koşun (R8/K3).
    *(en pahalı madde; Q2 için zorunlu, Q3 için opsiyonel)*
