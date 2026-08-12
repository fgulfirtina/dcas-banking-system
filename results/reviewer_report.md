# DCAS kanıt paketi — ön-hakem raporu

İncelenen: `figures/fig{1,2,3,4,6,7}*.png` (görüntü olarak açıldı), `results/*.csv`,
`results/*.md`, `analysis/*.py`, `attack-harness/analysis/*.py`, git geçmişi.
Makale metni pakette yok; metne atıf gerektiren her yerde "kontrol edemedim" yazdım.

İki pas koşuldu:
- **PAS 1 (ölçüm merceği)** — Bölüm 1–4.
- **PAS 2 (özgünlük merceği)** — ayrı bölüm.
- **ÇELİŞKİ** — iki pasın ayrıştığı yer; sizin gerçek zayıf noktanız.

---

# BÖLÜM 1 — SAYI TUTARLILIK DENETİMİ

Bu bölüm olgu. Yazıma başlamadan önce N1–N21 kapatılmalı.

## 1.0 Önce: TUTAN sayılar (bir daha tartışılmasın)

Aşağıdakileri tek tek yeniden hesapladım, hepsi tutuyor:

| Figür | Değer | Kaynak | Doğrulama |
|---|---|---|---|
| fig2 | 7.13 / 6.52 / 4.58 | `design_space.csv` ω=140/92/24 | log2 → 7.1293 / 6.5236 / 4.5850 ✓ |
| fig2 | 1.58 + 3.00 = 4.58 | log2(3)+log2(8) | 1.5850+3.0000=4.5850 ✓ |
| fig2 | "5.8× fewer" | 140/24 | 5.833 ✓ |
| fig3(a) | 9 noktanın tamamı | `design_space.csv` `m=agg` satırları | (ω, ekFunctional) çiftleri birebir ✓ |
| fig3(b) | dead 0/0/2/0 | `design_space.csv` deadChars | max(0, L−2·m_max) 9 agg satırında da tutuyor ✓ |
| fig4 | 0.83 / 0.26 / 0.02 | `shopping_feasibility.csv` t=2.131 | 0.8326 / 0.2600 / 0.0244 ✓ |
| fig6 | üç eğri, r≈6 kesişimi | `m2_viability.csv` | r=6'da ARB 0.11163 > CONT 0.10858 ✓ |
| fig7 | 0.114 | `attack_results.csv` shopping_capped | 114/1000 ✓ (ölçülmüş) |
| fig7 | 1.00 | `attack_results.csv` shopping_m1p | 300/300 ✓ (ölçülmüş) |
| fig7 | 0.83 / 0.12 | 1−(1−1/24)^42 / ^3 | 0.83262 / 0.11986 ✓ (türetilmiş) |

Ayrıca `design_space.csv` kendi içinde tutarlı: her `agg` satırı ilgili m=2,3,4
satırlarının toplamı (24, 92, 140, 188, 1700, 5180, 12450 — dokuzu da), ve
`hBits` = m·log2(62) + (6−m)·log2(10) (25.1965 / 27.83 / 30.46) ✓.

**Ancak** aşağıdaki 21 madde tutmuyor veya savunulamaz.

---

## N1 — [KRİTİK] Aynı büyüklük için üç farklı sayı

P(K≤3), paket içinde üç ayrı dosyada üç ayrı değerle kayıtlı; üçü de
"seeded MC, seed=0" etiketli:

| Dosya | Satır | Değer |
|---|---|---|
| `results/predictions.csv` | `M2_ON_r3`, PREFIX_SUFFIX, 6 | **0.61357** |
| `results/m2_viability.csv` | PREFIX_SUFFIX,6,**r=4** (düzeltilmiş = P(K≤3)) | **0.60979** |
| `results/predictions_phase4.csv` | `M2_ON_r4` | **0.60979** |
| `results/m2_corrected_curve.csv` | r=4, `p_corrected` | **0.60975** |

Aynı problem P(K≤2)'de: **0.33535** (`predictions.csv` r=2) /
**0.33619** (`m2_viability.csv` r=3) / **0.33376** (`m2_corrected_curve.csv` r=3).

Yayılım 0.0038; n=100 000'de MC standart hatası ≈0.0015, yani **≈2.5 σ**. Bu
yuvarlama değil. Beş ondalıkla raporlanıyor.

Bu tam olarak "abstract'ta 0.71%, gövdede 4.2%" hatasının aynısıdır — sadece
henüz metne geçmemiş hâli. `model_corrections.md` satır 28 `P(K≤2)=0.335`
yazarken fig6 aynı noktayı 0.33619'dan çiziyor.

## N2 — [ÖLÜMCÜL] Ön-kayıt betiği yeniden üretilemiyor

`analysis/make_predictions.py` (sim_K içinde):

```python
rng = random.Random(seed * 1_000_003 + hash((policy, L, tuple(ms))) % 997)
```

Python'da str/tuple `hash()` süreç başına rastgeleleştirilir (PYTHONHASHSEED).
Ölçtüm:

```
hash(('PREFIX_SUFFIX',6,(2,3,4))) % 997  →  513, 418, 215   (üç ayrı koşu)
```

Betiği üç kez koşturdum, P(K≤3) için:

```
koşu 1: 0.61196
koşu 2: 0.61134
koşu 3: 0.60774
commit'teki değer: 0.61357   →  3/3 koşuda yeniden üretilemedi
```

**K6'nın dayandığı tek artefakt yeniden üretilemiyor.** Hakem, ön-kayıt iddia eden
bir makalede bu betiği koşturur; koşturduğu an makale biter.

Adil olmak için: `make_predictions_phase4.py` ve `make_m2_curve.py`
`random.Random(seed)` kullanıyor ve **yeniden üretilebilir** (3/3 birebir aynı,
doğruladım). Kusur yalnızca Faz-3 ön-kaydında — yani model-düzeltme anlatısının
tam da dayandığı dosyada.

Düzeltme: `random.Random((seed, policy, L, tuple(ms)))` veya sabit bir
`PYTHONHASHSEED`. Sonra `predictions.csv` yeniden üretilecek ve **N1'deki 0.61357
değişecek** — yani düzeltme, ön-kayıt dosyasını değiştirmek anlamına geliyor.
Bunu nasıl anlatacağınız ayrı bir sorun.

## N3 — İki farklı hassasiyetteki eğri birbirine assert ediliyor

`make_m2_curve.py:15` → `trials=200_000`.
`make_predictions_phase4.py:10` → `MC_TRIALS = 100_000`.
`fig6_rotation_viability.py:54` bu ikisini `< 0.005` toleransla karşılaştırıyor.
`m2_viability.csv`'nin `mc_trials` kolonu 100000 yazıyor, ama assert edildiği
referans eğri 200k'dan geliyor. Tolerans, N1'deki 2.5σ'lık farkı gizleyecek
kadar geniş.

## N4 — `measured` kolonu uydurma

`fig6_rotation_viability.py:66`:

```python
"yes" if pol == "PREFIX_SUFFIX" else "no"
```

`m2_viability.csv`'deki `measured` kolonu **politikanın adına bakıyor**, ölçüm
olup olmadığına değil. Dosyadaki 60 satırın tamamı Monte-Carlo; hiçbiri ölçüm
değil. Okuyucu (ve hakem) `measured=yes`'i veri sanır. Kolonu silin veya
`has_measured_counterpart` diye yeniden adlandırın.

## N5 — fig4 anotasyonu: doğru, ama yalnızca tek bir okumada

> "at production latency, |Ω| = 1700 fails worse than |Ω| = 140 does on the measured path"

Hesapladım:

| Durum | N | P |
|---|---|---|
| T=0.05 s (üretim), ω=1700 | 1800 | **0.6532** |
| T=0.10 s (üretim), ω=1700 | 900 | **0.4111** |
| T=2.131 s (ölçülen), ω=140 | 42 | **0.2600** |

"**Savunma** daha kötü başarısız oluyor" okumasında **DOĞRU** (0.65 > 0.26).
"|Ω|=1700 **saldırısı** daha kötü başarısız oluyor" okumasında **YANLIŞ**.
İngilizce cümle iki okumaya da açık ve figürde hangi yönün kastedildiği yazmıyor.
Sayıyla yazın: "0.65 vs 0.26" deyin, "fails worse" demeyin.

## N6 — fig4 verinin altına ekstrapole ediyor

`shopping_feasibility.csv`'deki en küçük T = **0.05 s**. fig4'ün x ekseni ve üç
eğrisi 10⁻² s'ye kadar uzanıyor; gölgeli "production relay" bandı (10⁻²–10⁻¹)
büyük ölçüde ızgarasız. T=0.01'de model P(ω=1700)=0.9950 veriyor — arkasında
tek satır CSV yok. Ya ızgarayı 0.01'e indirin ya bandı 0.05'te başlatın.

## N7 — [KRİTİK] fig4 hangi saldırgan kolunda olduğunu söylemiyor

`make_predictions.py:10-12`:

```
N_A2 = floor(T_window / T_delivery)      = 42
N_A3 = floor(T_window / (2 * T_rtt))     = 3284   (ORACLE: e-posta yok)
```

fig4'ün tüm eğrileri N = floor(90/T), yani **A2** formülü. Ama
`attack_results.csv`'deki 19 satırın **18'i arm=A3**. A3'te teslim gecikmesi
saldırıya girmiyor; N=3284'te hesapladım:

| ω | P (A3, N=3284) |
|---|---|
| 24 | **1.000000** |
| 140 | **1.000000** |
| 1700 | 0.855190 |

Yani fig4'ün eksenini üreten parametre, ölçümlerin yapıldığı kolda **etkisiz**.
fig4 kolunu ilan etmediği sürece figür yanıltıcıdır; ilan ettiği anda K3'ün
kapsamı "yalnızca A2" olur.

## N8 — fig2'nin "claimed (Eq. 12) = 140"ü yeniden atfedilmiş

`fig2_entropy_budget.py:33` kendi yorumunda itiraf ediyor:

> `# Eq. 12's 140 is the manuscript's own figure; design_space.csv shows the only cell`

`OM_CLAIM = omega("CONTIGUOUS", 8, "agg")` — yani 140, **140'a eşit tek hücre
olduğu için** CONTIGUOUS L=8'e atanmış. Eq. 12'nin hangi konfigürasyon için
yazıldığını **kontrol edemedim** (makale metni pakette yok). Eğer Eq. 12 sevk
edilen prefix/suffix L=6 için yazıldıysa, bu grafik bir **aritmetik hatayı**
sessizce bir **politika karşılaştırmasına** dönüştürüyor. Hakem metni okuyacak;
siz okumadınız.

## N9 — fig2'nin üç çubuğu aynı anda iki değişken değiştiriyor

- çubuk 1: CONTIGUOUS, L=8 (ω=140)
- çubuk 2: CONTIGUOUS, L=6 (ω=92)
- çubuk 3: PREFIX_SUFFIX, L=6 (ω=24)

Manşet "5.8× fewer" çubuk 1 ile çubuk 3'ü karşılaştırıyor: **politika ve uzunluk
birlikte** değişiyor. Pakette tek değişkenli bir karşılaştırma (ör. CONTIGUOUS
L=6 → PREFIX_SUFFIX L=6 = 92 → 24, yani 3.8×) hiçbir yerde yok. Merdiven gibi
görünüyor, merdiven değil.

## N10 — fig6 tek ampirik içeriğini kasıtlı olarak gizliyor

`fig6_rotation_viability.py:88-95` altı gözlemi yüklüyor ve **çizmek yerine
assert ediyor**. Yorumdaki gerekçe:

> "every residual is <= 0.038 and four of six are under 0.008, so the points sat
> on their own curve and only thickened it"

Bu, en önemli noktayı küçültüyor. r=4'te:

- gözlem 0.648 [0.605153, 0.688590], N=500
- model 0.60979 → CI alt sınırının **0.0046 üstünde**
- 324/500'ün 0.60979'a karşı iki yanlı tam binom testi: **p = 0.082**

Paketin manşet out-of-sample noktası bu; ve mürekkeple çizilmeyen tek nokta bu.
Görev tanımı fig6'da "gözlem noktaları" istiyordu — **yok**.

## N11 — fig6'nın üç eğrisinden ikisi ne ön-kayıtlı ne ölçülü

`predictions.csv`'de ARBITRARY/CONTIGUOUS L=10 için M2 satırları yalnızca
`m_config ∈ {2,4}` (per-m) olarak var; **`agg` yok**. fig6 `agg` çiziyor.
`coverage.csv`'de bu koleksiyoncu hücreleri `DROPPED — "(time)"`.

Yani K5'in tüm dayanağı olan iki eğri: ön-kayıtsız, ölçümsüz, yalnızca simülasyon.

## N12 — [KRİTİK] fig7, "savunmasız" noktayı M1 bütçesinden hesaplıyor

`fig7_defenses.py:54,60`:

```python
BUDGET = int([r for r in OBS if r["cell"] == "m1_budget_enforcement"][0]["B"])   # 3
assert abs((1 - (1 - 1/OMEGA) ** BUDGET) - predicted("A1", "NONE")) < 1e-4
```

`NONE` (savunma yok) kolundaki A1 noktası, **M1 issuance bütçesi B ile**
hesaplanıyor. Deneylerde B = 3 **ve** kilitleme eşiği = 3.

K2'nin tüm iddiası bu ikisinin **ayrı kontroller** olduğu. `attack_results.csv`'nin
hiçbir satırı bunları ayırt edemez, çünkü hepsinde B = lockout = 3.
`shopping_capped` = 0.114 [0.096, 0.135] sonucu "3 issuance" ile de "3 deneme"
ile de birebir uyumlu.

## N13 — MATCH ölçütü, testin geçirmeyeceği hücreleri geçiriyor

`tableA1_calibration.csv` verdict'leri **CI içerme** ile veriliyor. Üç yük taşıyan
hücrede tam binom testi:

| Hücre | N | gözlem | tahmin | ci_low | pay | tam binom p | verdict |
|---|---|---|---|---|---|---|---|
| shopping A3, PS L=6 | 10000 | 0.0455 | 0.041667 | 0.041587 | **8×10⁻⁵** | **0.057** | MATCH |
| shopping **A2, REAL mail** | 100 | 0.08 (1.92×) | 0.041667 | 0.041093 | 6×10⁻⁴ | **0.072** | MATCH |
| collector r=4 (out-of-sample) | 500 | 0.648 | 0.60979 | 0.605153 | 0.0046 | **0.082** | MATCH |

Üçü de p ∈ [0.05, 0.09] bandında ve üçü de MATCH. 21 hücrede çoklu karşılaştırma
düzeltmesi yok. "18/21 agreed" bir kalibrasyon sonucu değil, bir sayım.

Özellikle ikinci satır: **gerçek posta yolundaki tek ölçüm**, N=100, tahminin
1.92 katı, ve MATCH damgalı. Bu satır tek başına K3'ün ampirik temeli.

## N14 — `table2_summary.csv` düzeltilmiş modeli şişiriyor

```
pre-registered model,21,18
"corrected model, same cells",21,21
```

Düzeltme **3 hücreyi** değiştiriyor (r=2,3,5). Dokunulmamış 18 hücreyi
"düzeltilmiş modelin başarısı" olarak saymak, 3/3'ü 21/21 gibi göstermek demek.

## N15 — Kapsam: 178 hücrenin %89.3'ü koşulmamış

`coverage.csv`, 178 satır:

| status | adet | oran |
|---|---|---|
| DROPPED | **159** | 89.3% |
| RUN | 18 | 10.1% |
| PARTIAL | 1 | 0.6% |

Düşme gerekçelerinin dağılımı:

- 48 — "diagnostic; E=|Omega| not directly timed"
- 32 — "A2 computed analytically (guardrail #1); validated by p under REAL mail"
- 20 + 16 + 14 + 14 + 10 = **74 hücre, gerekçe kelimesi kelimesine "(time)"**

32 A2 hücresinin tamamı, N13'teki **tek bir N=100 hücresine** dayanıyor.
"178 hücrenin hesabı verildi" muhasebedir, kapsam değildir. Abstract'ta 178
görünüp gövdede 18 çıkarsa, batıran hata tam olarak budur.

## N16 — Belgelenen yeniden üretim yolu çalışmıyor

`Makefile` `figures:` hedefi şunları çağırıyor:

```
attack-harness/analysis/fig2_design_space.py
attack-harness/analysis/fig3_rotation.py
attack-harness/analysis/fig4_defenses.py
```

Dizinin gerçek içeriği: `fig1_protocol.py`, `fig2_entropy_budget.py`,
`fig3_design_space.py`, `fig4_shopping_feasibility.py`,
`fig6_rotation_viability.py`, `fig7_defenses.py`, `make_calibration_tables.py`.

**Üç betiğin üçü de yok.** `make figures` ilk satırda düşer. Ayrıca
`make_calibration_tables.py` hiç çağrılmıyor, fig1/fig2/fig4 hiç üretilmiyor.
README "Fully offline; no server needed. Figures are reproducible" diyor.
(Bu makinede `make` kurulu değil, hedefi koşturamadım; ama betik adlarının
yokluğu statik olarak kesin.)

## N17 — İncelenen artefaktların hiçbiri commit'li değil

`git status`:

```
 D figures/fig2_design_space.{pdf,png}      (silinmiş, commit edilmemiş)
 D figures/fig3_rotation.{pdf,png}
 D figures/fig4_defenses.{pdf,png}
?? figures/fig1_protocol.{pdf,png}          (untracked)
?? figures/fig2_entropy_budget.{pdf,png}
?? ... altı figürün tamamı untracked ...
?? results/m2_viability.csv
?? results/tableA1_calibration.csv
?? results/table2_summary.csv
?? results/scoop_check.md
?? results/gaps.md
?? results/literature.csv
```

Son commit **b1bd528, 2026-08-01**. Figürler 2026-08-06 / 08-11 tarihli.
K6'nın kanıtı **commit sırasının kendisi**; incelediğim malzemenin hiçbiri
commit'te değil. fig6'nın kaynak dosyası `m2_viability.csv` dahil.

## N18 — "Out-of-sample" ön-kayıt penceresi 15 dakika 40 saniye

```
40ff0a3  2026-08-01 09:15:10 +0300  Phase 4 PRE-REGISTRATION (before run)
aaaebe6  2026-08-01 09:30:50 +0300  Phase 4 OBSERVATIONS (all MATCH)
```

Faz-3 penceresi savunulabilir (18:41 → 23:11, 4.5 saat). Faz-4'ünki değil.
Her ikisi de **yerel commit**, aynı taraf tarafından, kendi saatiyle damgalanmış;
arada bir push makbuzu yok, üçüncü taraf zaman damgası yok. Yerel commit sırası
ön-kayıt değildir — bu cümleyi hakem yazacak.

(Ayrıca: figür numaralandırmasında **fig5 yok**. Metinde açıklanmazsa "eksik
figür" olarak sorulur.)

## N19 — fig1 protokolü, makalenin kendi katkısını göstermiyor

fig1 `|Ω| = 24`'ü "protokol" olarak sabitliyor (dokuz konfigürasyondan biri) ve
adım (6)'da yalnızca `3 failed attempts → lockout` gösteriyor. **Issuance bütçesi
(M1) figürde yok** — yani K2, paketin en güçlü iddiası, protokol figüründe
görünmüyor.

Ayrıca altyazı: "the challenge travels out-of-band; it is never returned in the
HTTP response". Ölçümlerin 18/19'u **A3 = oracle** kolunda, yani saldırganın
kuralı öğrendiği varsayımıyla yapıldı. Altyazı, ölçüm kolunu yalanlıyor.

## N20 — E[k] iki dosyada iki değer

| Konfigürasyon | `design_space.csv` | `m2_viability.csv` |
|---|---|---|
| CONTIGUOUS L=10 agg | **12.5820** | **12.5603** |
| ARBITRARY L=10 agg | **8.9432** | **8.9451** |

fig3(a) design_space değerini, fig6 m2_viability değerini kullanıyor.
`fig6_rotation_viability.py:52`'deki assert toleransı `< 0.05` — farkı görmüyor.
Dört-beş ondalıkla raporlanan bir büyüklükte ikinci ondalık oynuyor.

## N21 — 0.0455 açıklanmamış ve açıklanabilir

`shopping_p_sample`, PS L=6, N=10 000: gözlem **0.0455**, model 1/24 = 0.041667.
%9.2 fazla, tam binom p = 0.057 (N13). Bunun bir hipotezi var ve **veriniz zaten
elinizde**: sunucunun ürettiği Q kuralları Ω üzerinde tekdüze dağılmıyor olabilir.
10 000 örneklik dağılım üzerinde bir χ² uyum testi ya farkı açıklar ya
tekdüzeliği doğrular. Yapılmamış.

---

# BÖLÜM 2 — KATKILARA SALDIRI

## K1 — Kısmi-kimlik-bilgisi + TOTP kompozisyonunun ampirik karakterizasyonu

**Verdict: WEAK**

1. **"Ölçüldü" iddiası büyük ölçüde yanlış.** `design_space.csv`'deki `ekFunctional`
   kolonu sunucu-hesaplı Monte-Carlo. Dokuz konfigürasyondan **üçünde** ölçülmüş
   `obs_to_first_live_auth` var (PS L=6: 3.44; CONT L=10: 11.96; ARB L=10: 9.16);
   kalan altısı `coverage.csv`'de `DROPPED — "(time)"`.
2. **TOTP kompozisyonu modelde hiçbir yere girmiyor.** E[k] ve |Ω| ayrıştırması
   yalnızca TSW pozisyonları üzerinden. TOTP haneleri `hBits`'e sabit bir terim
   ekliyor (6−m hane) ve başka hiçbir yerde geçmiyor. `make_predictions.py`'deki
   `sim_K`/`support_size` fonksiyonlarında TOTP yok. **Modelden TOTP'yi silin:
   her E[k], |Ω| ayrıştırması ve fig6'nın tamamı değişmez.** Delta cümlesi
   ("TOTP kompozisyonu altında ölçüldü") hiçbir sayıda görünmüyor.
3. `scoop_check.md` zaten teslim ediyor: Aspinall & Just (FC 2013) rekürsiyonu
   tam metinden alıntılıyor.

Geriye kalan: bilinen bir rekürsiyonun simülasyonu, üç canlı hücreye karşı
kontrol edilmiş.

**Bu iddia hangi deney olmadan yazılamaz:**
(a) TOTP hane sayısını (6−m) değiştiren bir kol — E[k] hareket ediyor mu?
Etmiyorsa K1'in deltası boştur ve bunu makalede yazmak zorundasınız.
(b) `coverage.csv`'de "(time)" ile düşürülen altı koleksiyoncu hücresi.

## K2 — Issuance muhasebesi, deneme kilitlemesinden ayrı bir kontroldür

**Verdict: WEAK** (fikir DEFENSIBLE, kanıt fikri izole etmiyor)

Paketin en iyi fikri ve en kötü ayrıştırılmış ölçümü.

1. **N12: her hücrede B = lockout = 3.** İki kontrolün ayrı olduğunu iddia
   ediyorsunuz ve deney tasarımı ikisini sayısal olarak özdeş kılıyor.
   `shopping_capped` = 0.114 her iki açıklamayla da uyumlu. fig7'nin "savunmasız"
   A1 noktası bile M1 bütçesinden hesaplanıyor.
2. `m1_budget_enforcement` hücresi **N=1**. Bir hız sınırlayıcının tek gözlemi.
3. Delta cümlesi savunulabilir ama incelmiş: `scoop_check.md`'nin kendisi Bond
   et al. (S&P 2014), Berkman & Ostrovsky (FC 2007) ve Focardi & Luccio (ToCS
   2012) ile aynı yapıyı kabul ediyor. Kalan fark "kısmi-kimlik-bilgisi
   bağlamında" — bu bir bağlam taşıması, mekanizma değil.

**Bu iddia hangi deney olmadan yazılamaz:** B ∈ {1, 10} × lockout ∈ {3, 30}
2×2'si. Mevcut harness'ın konfigürasyon süpürmesi; pahalı değil. Bu olmadan
hakemin tek cümlelik infazı hazır: *"B'niz lockout'unuza eşit."*

## K3 — Bant-dışı teslim gecikmesi denemeleri sınırlar; üretimde sıfıra düşer

**Verdict: NOT SUPPORTED** (yazıldığı savunmacı hâliyle)

1. **Paketin kendi kolu çürütüyor.** N = T_window/T_delivery yalnızca A2 formülü;
   A3'te N = 3284 ve ω=24 ile ω=140 için P = 1.000000. Ölçümlerin 18/19'u A3.
2. **fig4 kolunu ilan etmiyor** (N7).
3. **T_delivery = 2.131 s bir tek p50** ve `results/` altında dağılımı,
   n'i, p95'i, sağlayıcısı hiçbir yerde yok. fig4'ün tamamı ve N=42 sabiti buna
   asılı. **Kontrol edemedim:** Faz-2 ölçüm raporu pakette yok.
4. Gerçek posta yolundaki tek ölçüm N=100, 8 başarı, tahminin 1.92 katı,
   MATCH damgalı (N13).
5. `gaps.md` madde 1 zaten teslim ediyor: "gecikme bir güvenlik parametresidir"
   Brands & Chaum 1993'ten beri yayınlanmış ve Clulow et al. (2006) gecikme
   temelli güvencelerin nasıl kırıldığını gösteriyor.

**Ama:** iddianın *ikinci yarısı* — parametrenin üretimde sessizce sıfıra
düşmesi — hem doğru hem de pakette en ilginç bulgu. Yalnız o, DCAS **lehine**
değil **aleyhine** bir sonuç. Savunma olarak sunulduğu sürece çürütülür;
"tasarımın dayandığı parametre test koşumunun bir artefaktıdır" diye sunulursa
savunulabilir.

**Bu iddia hangi deney olmadan yazılamaz:** teslim gecikmesi dağılımı
(n, p50/p95/p99, sağlayıcı, gün-saat) ve A2 kolunda ω üzerinde P_success
süpürmesi — şu anda 32 analitik hücre tek bir N=100 ölçümüne dayanıyor.

## K4 — Ölü karakter kuralı (L > 2·m_max)

**Verdict: DEFENSIBLE (küçük gözlem olarak) / NOT SUPPORTED (fig3'ün yarısını
taşıyan bir katkı olarak)**

1. Aritmetiği temiz: dokuz `agg` satırının dokuzunda da deadChars =
   max(0, L−2·m_max) tutuyor, fig3(b) doğru. Paketin **sayıca en sağlam** yeri.
2. `scoop_check.md` kendi uyarısını yazmış: *"Bu bir gözlem, teorem değil."*
   L > 2·m_max ise bazı pozisyonların hiç örneklenmemesi küme aritmetiğinin
   sonucu.
3. **Ölçüm yok.** Kullanıcı maliyeti sıfır satır veri. Kullanıcının ezberlediği
   sırrın hangi oranının atıl olduğunu ölçen hiçbir şey yok.
4. **Tek politikaya özgü.** `make_predictions.py`'deki `support_size`,
   CONTIGUOUS ve ARBITRARY için tanım gereği `set(range(L))` döndürüyor — bu iki
   politikada deadChars her satırda 0. K4, üç politikadan biri hakkında.
5. Etkilenen tek konfigürasyonda büyüklük 2/10 karakter.

**Bu iddia hangi deney olmadan yazılamaz:** prefix/suffix L=10 kohortunda
kullanılabilirlik ölçümü (`scoop_check.md` çerçeveyi zaten veriyor: Bonneau et
al. S&P 2012). O olmadan K4, tasarım-değerlendirmeleri paragrafında bir not.

## K5 — Rotasyon periyodunun uygulanabilirliği segment politikasına bağlı

**Verdict: NOT SUPPORTED** (veri ters manşeti destekliyor)

fig6'nın kendi çizdiği %10 eşiğini kullanarak:

| Konfigürasyon | %10'un altında kalmak için | `m2_viability.csv` |
|---|---|---|
| prefix/suffix L=6 | **r ≤ 2** | r=3 → 0.33619 |
| arbitrary L=10 | r ≤ 5 | r=6 → 0.11163 |
| contiguous L=10 | r ≤ 5 | r=6 → 0.10858 |

r=2, kullanıcının gizli kelimesini **her iki işlemde bir** yeniden ezberlemesi
demek. r=5 de bir bankacılık ürününde uygulanabilir değil. Yani "uygulanabilirlik
politikaya bağlı" ifadesi, veride "hiçbir politika uygulanabilir değil"e
indirgeniyor.

Ek olarak:
- Üç eğriden ikisi ne ön-kayıtlı ne ölçülü (N11).
- İki L=10 eğrisi r≈6'da kesişiyor — sıralama politika-monoton bile değil.
- %10 eşiği iddia edilmiş, türetilmemiş; kaynağı yok.
- `gaps.md` madde 5: rotasyon literatürünün genel sonucu zorunlu rotasyonun
  beklenenden az işe yaradığı — atıf yok.

**Bu iddia hangi deney olmadan yazılamaz:** CONTIGUOUS/ARBITRARY L=10 için M2
altında ölçülmüş koleksiyoncu hücreleri (`coverage.csv`'de ön-kayıtlı ve
"(time)" ile düşürülmüş) + kaynaklı bir tolere edilebilir risk eşiği.

## K6 — Metodoloji: ön-kayıt + out-of-sample doğrulama

**Verdict: NOT SUPPORTED**

En iddialı ve denetim altında en hızlı çöken madde.

1. **Ön-kayıt betiği yeniden üretilemiyor** (N2). 0/3.
2. **Ön-kayıtlı tasarımın %89.3'ü koşulmamış**, 74 hücre "(time)" (N15).
3. **Düzeltme bir model düzeltmesi değil.** `model_corrections.md` §3'ün kendisi
   söylüyor: `TswRotationService.recordSuccessfulUse` saldırganın kendi
   kimlik doğrulamasını da sayıyor, dolayısıyla bütçe r−1. Bu bir **enstrümantasyon
   hatası**. "Bir off-by-one bulduk ve iki noktayı yeniden koştuk" bir hata
   ayıklama kaydıdır, model doğrulaması değil.
4. **Out-of-sample = 2 nokta**, tek serbest parametreli (bir tam sayı kaydırma)
   bir düzeltme için, 3 nokta üzerinde uydurulmuş. Adil olmak gerekirse ikisi de
   ayırt edici (r=7'de düzeltilmemiş model 0.96905, ölçülen CI [0.909, 0.953]'ün
   dışında) — ama n=2 ve biri p=0.082'de (N10).
5. **Faz-4 ön-kayıt penceresi 15 dk 40 sn**, yerel, üçüncü taraf damgası yok (N18).
6. **"corrected model 21/21"** 18 dokunulmamış hücreyi sayıyor (N14).
7. **İncelenen artefaktların hiçbiri commit'li değil** (N17) — K6'nın kanıtı
   commit sırası olduğu hâlde.
8. **Belgelenen `make figures` yolu çalışmıyor** (N16).

`scoop_check.md`'nin kendi tavsiyesi doğru ("ilk demeyin, uyguladık deyin") ama
yeterli değil: uygulanan şeyin kendisi şu an denetimi geçmiyor.

**Bu iddia hangi deney olmadan yazılamaz:** (a) `PYTHONHASHSEED` sabitlenmiş,
bit-bit yeniden üretilebilir `predictions.csv` + dosya özetinin dış bir yere
(OSF / Zenodo / OpenTimestamps) kaydı; (b) "(time)" ile düşen 74 hücrenin
koşulması **veya** kapsamın %10 olduğunun abstract'ta yazılması; (c) her şeyin
commit'lenmesi.

---

# BÖLÜM 3 — MAJOR REVİZYON TAHMİNİ

Kısa kabul: paket, gördüğüm çoğu gönderiden **dürüst**. `coverage.csv`,
`model_corrections.md`, `scoop_check.md` ve `gaps.md`'nin varlığı — özellikle
kendi aleyhine yazılmış olmaları — gerçek bir güçtür ve aşağıdaki iki kararın da
"reject" yerine "major revision" tarafına yaslanmasının tek sebebidir. Bunun
dışında övgü yok.

## PAS A — Q3 dergi hakemi

**Karar: Major revision**

### MAJOR (kabulü bloke eder)

**A-M1.** `analysis/make_predictions.py` yeniden üretilemiyor (N2). Ön-kayıt iddia
eden bir makalede bu tek başına bloke eder. Düzeltin, `predictions.csv`'yi
yeniden üretin, değişen değerleri (N1) bildirin.

**A-M2.** Aynı büyüklük için üç değer (N1): P(K≤3) = 0.61357 / 0.60979 / 0.60975.
Tek kanonik kaynak seçin, diğerlerini ondan türetin.

**A-M3.** Kapsam abstract'ta olmalı (N15). "178 ön-kayıtlı hücre" yazılıp 18
koşulduğu gövdeye saklanırsa makale batar. Cümle şu olmalı: *"178 hücre
ön-kayıtlandı; 18'i koşuldu, 159'u düşürüldü (74'ü zaman kısıtı), tam muhasebe
`coverage.csv`'de."*

**A-M4.** K2 ölçülemiyor çünkü B = lockout = 3 (N12). B ∈ {1,10} × lockout ∈
{3,30} süpürmesi yapın ya da K2'yi ölçülmüş bir iddia olarak sunmayı bırakın.

**A-M5.** fig4 saldırgan kolunu ilan etmiyor (N7) ve A3'te eksen anlamsız.
Kolu figüre yazın; K3'ün kapsamını A2 ile sınırlayın.

**A-M6.** `make figures` çalışmıyor (N16), figürler commit'li değil (N17).
Yeniden üretilebilirlik bölümü şu anda yanlış beyan.

**A-M7.** Eksik literatür aileleri: mesafe sınırlama (K3'ü doğrudan vuruyor),
uyarlamalı oracle sorgulama / pre-play (K2'nin atası), HTOTP TIFS 2025 (doğrudan
rakip). `gaps.md` maddeleri 1, 2, 6 — kendi dosyanız söylüyor, uygulanmamış.

### MINOR

- A-m1. fig4 anotasyonunu sayıyla yazın (N5): "0.65 vs 0.26".
- A-m2. fig4'ün x eksenini 0.05'te başlatın veya ızgarayı genişletin (N6).
- A-m3. `m2_viability.csv`'deki `measured` kolonunu silin/yeniden adlandırın (N4).
- A-m4. E[k] iki dosyada iki değer (N20).
- A-m5. fig1'e M1'i ekleyin; altyazıyı A3 koluyla uyumlu hâle getirin (N19).
- A-m6. fig5 yok; numaralandırmayı düzeltin (N18).
- A-m7. `table2_summary.csv`'nin "21/21"i (N14).
- A-m8. Q dağılımı için χ² uyum testi (N21) — veri elinizde.

## PAS B — Q2 dergi hakemi

**Karar: Major revision, reject'e yakın.** İkinci turda A-M1…A-M7 ile birlikte
B-M1…B-M5 kapanmazsa reject.

Q3'ün tüm MAJOR'ları geçerli. Ek olarak:

### MAJOR

**B-M1. Delta yetersiz (K1).** "Analitik olarak biliniyordu, biz ölçtük" Q2 için
katkı değildir — özellikle ölçüm dokuz konfigürasyondan üçünde yapıldığında ve
TOTP kompozisyonu modele hiç girmediğinde (K1, madde 2). Bir Q2 hakemi
`sim_K`/`support_size`'a bakıp TOTP'nin yokluğunu görecek ve şunu soracak:
*"TOTP'yi kaldırırsam hangi sayı değişir?"* Şu an cevap: hiçbiri.

**B-M2. İstatistiksel geçerlilik çerçevesi yok.** MATCH = CI içerme, 21 hücrede
çoklu karşılaştırma düzeltmesi yok, üç yük taşıyan hücre p ∈ [0.05, 0.09]
bandında MATCH damgalı (N13). Blocki & Liu (S&P 2023) ve Bonneau (S&P 2012)
α-guesswork çerçevesi `gaps.md` madde 7'de zaten adlandırılmış; uygulanmamış.
Q3'te "CI içeriyor" geçer, Q2'de geçmez.

**B-M3. Tehdit modeli 2026'da güncel değil.** Tam senkron AiTM kapsam dışı
bırakılmış; `gaps.md` madde 3, Kondracki et al. (CCS 2021) ve 2023–2026 arası 19
takip makalesinin taslakta sıfır kez geçtiğini söylüyor. "Kapsam dışı" cümlesi
Q2'de geçmez; DCAS'in tam senkron AiTM altında T_delivery cinsinden ne kazandırdığı
**ölçülmeli**.

**B-M4. Doğrudan rakiple karşılaştırma yok.** Ding & Wang, HTOTP, IEEE TIFS 2025
— aynı hedef, farklı mekanizma, Q1 dergi, geçen yıl. Karşılaştırma tablosu
olmadan Q2 hakemi bunu bulur ve bulduğu an makale değerlendirme dışı kalır.
Ayrıca FIDO2/passkey ailesi (`gaps.md` madde 4) olmadan "OTP altyapısı yaşıyor,
ona yamıyoruz" gerekçesi boşta.

**B-M5. K5 ters yönde sonuçlanıyor** ve K6'nın metodoloji iddiası N2 + N15 + N17
üçlüsünden sonra savunulamaz. Q2'de metodoloji iddiası, denetime dayanmak
zorundadır; şu anda dayanmıyor.

### MINOR
Q3'ün tüm MINOR'ları + K4'ün kullanılabilirlik ölçümü olmadan fig3'ün yarısını
işgal edemeyeceği + `literature.csv`'de DOI doğrulanamayan 5 `FLAG-` satırı
(`gaps.md` sonu) temizlenmeli.

## Q2 ile Q3 arasındaki fark

Q3'te **süreç kalitesi**, Q2'de **katkı büyüklüğü** değerlendirilir. Somut olarak:

| Konu | Q3'te | Q2'de |
|---|---|---|
| K1: bilinen rekürsiyonun ölçümü | kabul edilebilir katkı | **katkı değil** (B-M1) |
| 178'de 18 hücre + dürüst muhasebe | takdir edilen şeffaflık | **güçsüz çalışma** |
| MATCH = CI içerme | yeterli | **reddedilir** (B-M2) |
| AiTM'nin kapsam dışı bırakılması | bir cümlelik gerekçe yeter | **ölçüm istenir** (B-M3) |
| HTOTP karşılaştırması | "eklenmeli" (minor) | **bloke eder** (B-M4) |
| K4 (aritmetik gözlem) | kabul edilebilir küçük katkı | fig3'ün yarısını hak etmiyor |
| K6 | düzeltilebilir | denetimi geçmedikçe iddia edilemez |

Tek cümlede: **Q3 hakemi paketin iç tutarlılığını sorar, Q2 hakemi paketin
gerekliliğini sorar.** Q3'ün MAJOR'ları düzeltilebilir; Q2'nin B-M1, B-M3, B-M4'ü
yeni deney ve yeni konumlandırma gerektirir.

---

# BÖLÜM 4 — EN ZAYIF HALKA

Tek şey seçmem gerekseydi: **`analysis/make_predictions.py`'nin ön-kayıt
dosyasını yeniden üretememesi (N2).** Sebep, ürettiği sayının yanlış olması değil
— fark üçüncü ondalıkta ve hiçbir sonucu tersine çevirmiyor. Sebep, bu makalenin
kendini *ne olarak* sattığı. K6, paketin diğer beş iddiasının güvenilirliğini
taşıyan yapıdır: K1'in E[k]'si, K5'in eğrileri ve K2'nin 0.114'ü, "biz bunları
görmeden önce yazdık" cümlesiyle ağırlık kazanıyor. O cümlenin tek maddi kanıtı
`predictions.csv`; ve o dosya, kendi üretici betiği koşturulduğunda geri
gelmiyor — üç denemede üç farklı sayı, hiçbiri commit'teki değil, çünkü tohum
Python'un süreç-başına rastgeleleştirilen `hash()`'ine bağlanmış. Ön-kayıt iddia
eden bir makalede hakemin koşturacağı ilk betik budur, ve koşturduğu anda elinde
şu kalır: yeniden üretilemeyen bir ön-kayıt, commit'lenmemiş figürler (N17),
çalışmayan bir `make figures` (N16), ve ön-kayıtlı 178 hücrenin 159'unun
düşürülmüş olması (N15). Bu dördü aynı cümleye girdiğinde tartışma artık
"model doğru mu" değil, "bu insanlara güvenebilir miyim" olur — ve o tartışmayı
kazanamazsınız. Diğer her bulgu yeniden yazımla düzelir; bu, bir güvenilirlik
olayıdır.

---
---

# PAS 2 — ÖZGÜNLÜK ÖNCELİKLİ HAKEM

*Ek talimat: "kimlik doğrulama literatürünü çok iyi bilen bir hakemsin,
önceliğin özgünlük."*

Bu mercekte sorular değişiyor: "sayı tutuyor mu" değil, **"bu daha önce
yazılmadı mı, ve yazılmadıysa neden yazılmaya değer"**.

## Ö1 — Paketin özgünlük dağılımı, katkı sıralamasının tersi

`scoop_check.md`'yi kendi verdict'leriyle sıralayın:

| İddia | scoop verdict | Pakette kapladığı yer | Ölçüm durumu |
|---|---|---|---|
| K4 | **NOVEL** | fig3(b), yarım figür | **sıfır ölçüm** |
| K3 (ikinci yarı) | bulunamadı (N=T_w/T_d) | fig4, tam figür | **tek p50, n bilinmiyor** |
| K2 | PARTIALLY COVERED | fig7, tam figür | B=lockout, ayrıştırılamıyor |
| K5 | PARTIALLY COVERED | fig6, tam figür | 3 eğriden 1'i ölçülü |
| K1 | PARTIALLY COVERED | fig2+fig3(a) | 9 konfigden 3'ü ölçülü |
| K6 | PARTIALLY COVERED | metodoloji bölümü | denetimi geçmiyor |

Tek `NOVEL` verdict'i olan iddia (K4) hiç ölçülmemiş; en çok ölçülmüş iddia (K1)
2013'te analitik olarak yayınlanmış. Bu, özgünlük merceğinde paketin **birinci**
problemi.

## Ö2 — K1'in delta cümlesi, özgünlük merceğinde çöküyor

`scoop_check.md` deltayı iki parçaya bölüyor: (i) kısmi statik sırrın
*zaman-değişken* TOTP ile kompozisyonu, (ii) E[k]'nin canlı kilitleme altında
ölçülmesi.

Parça (i) **kodda yok**. `make_predictions.py`'nin `sim_K` ve `support_size`
fonksiyonları yalnızca TSW pozisyonları üzerinde çalışıyor; TOTP hiçbir
rekürsiyona girmiyor. Kompozisyon iddia ediliyor, modellenmiyor. Aspinall &
Just'un rekürsiyonu ile sizin `sim_K`'niz arasında **kompozisyondan gelen tek
bir fark yok**.

Parça (ii) — "canlı kilitleme altında ölçüldü" — üç konfigürasyon, ve
kilitlemenin kendisi (lockout=3) bütçeyle (B=3) özdeş olduğu için ayrıştırılamıyor
(N12).

Özgünlük merceğinde K1 **NOT SUPPORTED**. Ölçüm merceğinde WEAK demiştim; bu
mercek daha sert.

## Ö3 — K2'nin gerçek özgünlüğü mekanizmada değil, boşlukta

`scoop_check.md` K2'nin altında en değerli cümleyi gömmüş:

> "MFA fatigue / push bombing için hakemli akademik literatür pratikte yok —
> OpenAlex `title.search` ve hedefli web araması yalnız endüstri raporu döndürdü."

Bu doğruysa (yöntemi makul: başlık araması + hedefli arama, ve dosya sınırını
kendisi yazıyor), K2'nin konumlandırılması "Bond et al.'in ilkesini kısmi
kimlik bilgisine taşıdık" değil, **"endüstrinin dört yıldır yaşadığı bir saldırı
sınıfının ilk niceliksel modeli"** olmalı. Birincisi kozmetik bir delta;
ikincisi Q2'de savunulabilir bir katkı.

Ama bu konumlandırma B=lockout sorununu daha da kritik yapıyor: issuance-tarafı
muhasebeyi bir kontrol sınıfı olarak *adlandıracaksanız*, onu deneme-tarafı
kilitlemeden ayıran **en az bir ölçüm** vermek zorundasınız. Şu an sıfır tane var.

## Ö4 — K3'ün özgün yarısı, savunmacı yarısının altında gömülü

Mesafe sınırlama ailesi (Brands & Chaum 1993 → Boureanu et al. 2015) "gecikme
güvenlik parametresidir"i sahipleniyor; `gaps.md` madde 1 bunu kabul ediyor ve
havuzunuzda **tek referans olmadığını** söylüyor. Yani K3'ün savunmacı yarısı
özgün değil, üstelik literatür aleyhinize (Clulow et al. 2006).

Özgün olan: `N = T_window / T_delivery` ve **bu parametrenin üretimde sıfıra
düşmesi**. Bu ikincisi, kimlik doğrulama literatüründe "test ortamının güvenlik
sağladığı, üretimin sağlamadığı" tipinde bir gözlem ve gerçekten seyrek.

Özgünlük merceğinin verdiği tavsiye, ölçüm merceğininkiyle aynı yöne çıkıyor:
K3'ü savunma iddiası olmaktan çıkarıp **DCAS'in bir kırılganlık bulgusu** olarak
yeniden yazın. O hâlde hem özgün hem de veriyle uyumlu olur.

## Ö5 — K4, özgünlük merceğinde paketin merkezine taşınmalı

Tek `NOVEL` verdict'i bu, ve arama izi ciddi: S1 tam metin anahtar kelime
taraması, Mourouzis tam metin, DBLP `"partial password"` (tüm zamanlarda 6 kayıt,
altısı da okunmuş), S1'in ileri atıfları (OpenAlex 8 + Semantic Scholar 4),
"positional password" (0), "grid card authentication" (2, ilgisiz).

Buna rağmen K4'ün kanıt tarafı boş: aritmetik + fig3(b), sıfır ölçüm.

Bu, **paketin en büyük kaçırılmış fırsatı**. `deadChars` = 2/10 bir kullanıcının
ezberlediği sırrın %20'sinin hiç sorulmadığı anlamına geliyor; Bonneau et al.
(S&P 2012) çerçevesinde bu ölçülebilir bir kullanılabilirlik maliyeti ve
ölçülmesi ucuz. Şu anda paketteki en özgün iddia, en ucuz deneyle kanıtlanabilecek
iddia, ve yapılmamış olan iddia — aynı iddia.

## Ö6 — K6: "ilk" demeyin doğru ama yetmez

Özgünlük merceğinde K6 zaten `PARTIALLY COVERED`: ön-kayıt bir fikir olarak
fazlasıyla yayınlanmış, güvenlikte argüman olarak Herley & van Oorschot (S&P
2017) yazmış. `scoop_check.md`'nin kendi sınırı dürüst: *"ön-kayıt metodoloji
bölümünde geçer, başlık araması bunu bulamaz."* Yani boşluk iddiası zayıf.

Zayıf bir özgünlük iddiası + denetimi geçmeyen bir uygulama (N2, N15, N17) =
K6 makalenin katkı listesinden **çıkarılmalı** ve metodoloji bölümüne
indirilmeli. Katkı olarak kaldığı sürece hakemi tam da denetleyeceği yere
davet ediyor.

## Ö7 — Özgünlük merceğinin kararı

**Q2: Reject (yeniden gönderim teşvikiyle).** Sebep sayı hataları değil —
katkı yapısı. Şu anda paket, en ölçülmüş iddiasını (K1) 2013'te yayınlanmış bir
sonucun tekrarına, en özgün iddiasını (K4) ölçülmemiş bir aritmetik gözleme
dayandırıyor, ve doğrudan rakibiyle (HTOTP, TIFS 2025) karşılaştırma içermiyor.

**Q3: Major revision.** `gaps.md`'nin 1, 2, 4, 6 numaralı maddeleri uygulanır
ve K1'in delta cümlesi dürüstleştirilirse Q3 için yeterli katkı kalır.

**Yeniden yapılandırma önerisi (özgünlük merceği):**
başlık ve abstract K4 + K3-ikinci-yarı üzerine kurulmalı — "kısmi kimlik bilgisi
şemalarında segment politikası, sırrın erişilebilir kısmını ve rotasyonun
uygulanabilirliğini belirler; ve bu şemaların dayandığı bant-dışı gecikme
üretimde kaybolur". K1 arka plan/doğrulama, K2 ayrı bir bulgu, K6 metodoloji
bölümü olur. Bu yapıda hiçbir iddia için 2013'e karşı savunma yapmanız gerekmez.

---
---

# İKİ PASIN ÇELİŞTİĞİ YER

Talimat: *"İki rapor birbiriyle çelişirse, çelişen yer senin gerçek zayıf
noktan."* Üç yerde çelişiyorlar.

## Ç1 — K4'ün ağırlığı (ana çelişki)

- **Ölçüm merceği:** K4 = "aritmetik gözlem, sıfır ölçüm, üç politikadan birine
  özgü, 2/10 karakter" → fig3'ün yarısını hak etmiyor, kısılmalı.
- **Özgünlük merceği:** K4 = paketin **tek** NOVEL verdict'i → merkeze taşınmalı.

İkisi de doğru, ve çelişki tam olarak sizin zayıf noktanız:

> **Paketin en özgün iddiası en az ölçülmüş olanı; en çok ölçülmüş iddiası en az
> özgün olanı.**

Bu, kanıt bütçenizin yanlış yere harcandığı anlamına geliyor. `coverage.csv`'de
"(time)" ile düşen 74 hücrenin büyük kısmı K1/K5'in ek konfigürasyonları — yani
zaten kısmen kapsanmış iddiaların genişletilmesi. K4'ün kanıtı için gereken şey
(prefix/suffix L=10 kohortunda "sırrınızın hangi karakterleri hiç soruldu"
ölçümü) hiç ön-kayıtlanmamış bile.

**Yapılması gereken tek şey:** K4 için bir kullanılabilirlik/farkındalık ölçümü
ekleyin. Bu tek deney, hem özgünlük merceğinin "kanıtsız" itirazını hem ölçüm
merceğinin "ağırlığı hak etmiyor" itirazını aynı anda kapatır. Paketteki en
yüksek getirili tek iş bu.

## Ç2 — K3'ün yönü (çelişki değil, örtüşme — ama karar gerektiriyor)

İki mercek de aynı yere geliyor: K3 savunma iddiası olarak çürük, kırılganlık
bulgusu olarak sağlam. Ama sonuçları farklı:

- **Ölçüm merceği:** T_delivery'nin dağılımı ölçülmeden hiçbir yönde yazılamaz
  (tek p50, n bilinmiyor).
- **Özgünlük merceği:** yön değişikliği K3'ü mesafe-sınırlama ailesine karşı
  savunulabilir kılan **tek** hamle.

Yani: yön değişikliği zorunlu **ve** ölçüm olmadan yön değişikliği de yazılamaz.
İki mercek birleşince K3 tek bir şeye bağlanıyor — teslim gecikmesi dağılımının
ölçülmesi. Bu, `results/` altında hiç bulunmayan tek veridir.

## Ç3 — Kapsam muhasebesinin (`coverage.csv`) değeri

- **Ölçüm merceği (Q3):** dürüst muhasebe bir güç; kararı reject'ten major
  revision'a çeken şey.
- **Özgünlük merceği (Q2):** aynı dosya, çalışmanın **%89'unun yapılmadığını
  belgeleyen** birincil kanıt.

Aynı artefakt, bir mercekte lehinize, diğerinde aleyhinize. Bu yönetilebilir bir
çelişki ama **yönetilmesi gerekiyor**: `coverage.csv`'yi bir şeffaflık ekinde
gömerseniz Q2 hakemi "gizlemişler" der; abstract'a koyarsanız Q3 hakemi
"dürüst ama zayıf" der. Doğru hamle, kapsam sayısını abstract'a koymak **ve**
düşürülen hücrelerin hangi iddiayı etkilemediğini tek cümleyle söylemek —
şu anda `coverage.csv`'de o eşleme yok, sadece "(time)" var.

---

## Yazıma başlamadan önce kapatılacaklar (sıralı)

1. **N2** — tohumu düzeltin, `predictions.csv`'yi yeniden üretin, değişen
   değerleri N1 ile birlikte tek kanonik kaynağa indirin.
2. **N17 / N16** — her şeyi commit'leyin, `Makefile`'daki üç ölü betik adını
   düzeltin, `make figures`'ı koşturun.
3. **N12** — B ∈ {1,10} × lockout ∈ {3,30} süpürmesi; K2 buna bağlı.
4. **N7 / N15** — fig4'e kolu yazın; kapsam sayısını abstract'a koyun.
5. **Ç1** — K4 için kullanılabilirlik ölçümü (en yüksek getirili tek iş).
6. **N8** — Eq. 12'nin hangi konfigürasyon için yazıldığını metinden doğrulayın;
   fig2'yi ya tek değişkenli yapın ya manşeti değiştirin.
7. `gaps.md` 1, 2, 3, 4, 6 — kendi dosyanız, uygulanmamış.

**Kontrol edemediklerim:** Eq. 12'nin içeriği ve hangi konfigürasyona ait olduğu
(makale metni pakette yok); T_delivery = 2.131 s'nin ölçüm protokolü, n'i ve
dağılımı (Faz-2 raporu pakette yok); `literature.csv`'deki atıfların doğruluğu
(yalnızca `scoop_check.md`/`gaps.md`'nin kendi beyanına dayandım); `make figures`
hedefinin çalıştırılması (bu makinede `make` kurulu değil — betik adlarının
yokluğu statik olarak doğrulandı).
