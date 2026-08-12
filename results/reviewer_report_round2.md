# DCAS kanıt paketi — 2. tur hakem notu

Kapsam: yalnız iki yeni deney (A: B-süpürmesi, B: yerel relay) ve
`model_corrections.md` §6. Paketin geri kalanı yeniden incelenmedi.
Referans: `results/reviewer_report.md` (1. tur).

---

# BÖLÜM 1 — SAYI DENETİMİ (yalnız yeni dosyalar)

## 1.1 Deney A — `b_sweep.csv`

`P = 1 − (1 − 1/24)^B`'yi bağımsız hesapladım. **Altı satırın altısı da tutuyor.**

| B | P_pred (benim) | dosyadaki | gözlem | Wilson %95 GA | pred GA içinde? | delta (benim) | dosyadaki | z |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.041667 | 0.041667 ✓ | 392/10000 = 0.0392 | [0.035570, 0.043184] ✓ | evet | −0.002467 | −0.002467 ✓ | −1.234 |
| 2 | 0.081597 | 0.081597 ✓ | 798/10000 = 0.0798 | [0.074649, 0.085274] ✓ | evet | −0.001797 | −0.001797 ✓ | −0.657 |
| 3 | 0.119864 | 0.119864 ✓ | 1190/10000 = 0.1190 | [0.112800, 0.125493] ✓ | evet | −0.000864 | −0.000864 ✓ | −0.266 |
| 5 | 0.191681 | 0.191681 ✓ | 1874/10000 = 0.1874 | [0.179872, 0.195168] ✓ | evet | −0.004281 | −0.004281 ✓ | −1.088 |
| 10 | 0.346620 | 0.346620 ✓ | 3507/10000 = 0.3507 | [0.341406, 0.360108] ✓ | evet | +0.004080 | +0.004080 ✓ | +0.857 |
| UNL | 1.0 (N_A3=3457) | 1.0 ✓ | 10000/10000 | [0.999616, 1.0] ✓ | evet | 0.0 | 0.0 ✓ | — |

`N_A3 = floor(90 / (2 × 0.0130164)) = 3457` ✓; `1 − (1−1/24)^3457 = 1.0` (float) ✓.

Beş sonlu-B hücresinin z'leri: −1.234, −0.657, −0.266, −1.088, +0.857. Hepsi
|z| < 1.3, toplam z/√5 = −1.07. **Sistematik sapma yok.** Bu, paketteki en temiz
kalibrasyon; 1. turda şikâyet ettiğim `shopping_p_sample` hücresinden (z = +1.92,
p = 0.057) belirgin şekilde iyi. **Uyuşmazlık yok.**

## 1.2 Deney B — `local_relay.csv`

`N_window = 90 / 0.006 = 15000` ✓ (dosyada 15000).
`P = 1 − (1 − 1/ω)^15000`:

| ω | P_pred (benim) | dosyadaki | gözlem | Wilson %95 GA | GA içinde? |
|---|---|---|---|---|---|
| 24 | 1.000000 | 1.0 ✓ | 1000/1000 | [0.996173, 1.0] ✓ | evet |
| 140 | 1.000000 | 1.0 ✓ | 1000/1000 | [0.996173, 1.0] ✓ | evet |
| 1700 | 0.999853 | 0.999853 ✓ | 300/300 | [0.987357, 1.0] ✓ | evet |

delta ω=1700: 1.0 − 0.999853 = 0.000147 ✓. **Uyuşmazlık yok.**

## 1.3 Güven aralığı yöntemi

**Wilson skor aralığı, z = 1.959964.** Tersine mühendislikle doğruladım:
B=1 hücresi için elle hesap [0.035569862, 0.043184018] → dosyadaki
[0.03557, 0.043184] ile **birebir**. Kod da bunu doğruluyor
(`exp_a_bsweep.py`: `H.wilson(succ, a.N)`).

Yöntem paketin geri kalanıyla **tutarlı**: `attack_results.csv`'deki
`shopping_capped` 114/1000 → [0.095761, 0.135193] de aynı formülden çıkıyor.

`P = 1.000` hücrelerinde (k = n) Wilson doğru davranıyor:
alt sınır = `(1 + z²/2n)/(1 + z²/n) − (z²/2n)/(1 + z²/n)`, yani
n=300 → 0.987356, n=1000 → 0.996174, n=10000 → 0.999616 — üçü de dosyadakiyle
uyuşuyor. **P=1.000 gözlemlerinin GA'sı doğru hesaplanmış.**

Tek not: `exp_a_bsweep.py`'de gözlem commit'inde eklenen `EPS = 1e-9` toleransının
gerekçesi — "Wilson üst sınırı k=n'de float64'te 1−1.1e−16 çıkıyor" — benim
uygulamamda **yeniden üretilmedi**: üst sınır tam olarak 1.0 çıkıyor (hi−1 = 0.0).
Onların float sırası farklı olabilir, **kontrol edemedim**; ama bkz. Bölüm 5.9 —
bu kural ön-kayıttan *sonra* değişti.

---

# BÖLÜM 2 — CONFOUND GERÇEKTEN KIRILDI MI

## 2.1 Evet, kırıldı — ve kırılışı ampirik, yapısal değil

- `lockout` kolonu **altı satırın altısında da 3** ✓.
- B beş kat üzerinden değişiyor (1 → 10) ve P ile birlikte hareket ediyor:
  0.0392 → 0.3507.
- **Ayırt edici gözlem B=1 satırı.** Eğer P'yi bağlayan kaynak deneme kilitlemesi
  olsaydı, lockout=3 iken P ≈ 1−(1−1/24)³ = **0.1199** olurdu. Ölçülen
  **0.0392**, GA [0.035570, 0.043184]. 0.1199 bu aralığın **çok dışında**.
  Yani veri, "P'yi sınırlayan şey deneme kilitlemesidir" hipotezini **reddediyor**.

1. turdaki N12 itirazım ("hiçbir ölçüm ikisini ayırt edemiyor") bu satırla
kapanıyor. Bu, gerçek bir ilerleme.

## 2.2 Ama iddia edilenden dar bir şey kanıtlanıyor

`predictions_bsweep.csv`'nin kendi notu: *"lockout fixed=3, **never exercised**"*.
Kodu okudum, sebebi yapısal: `exp_a_bsweep.py`'deki `one_trial`, `H.issue` +
`H.oracle` çağırıp kuralı hedefle karşılaştırıyor ve **hiçbir zaman bir cevap
göndermiyor**. Yanlış cevap gönderilmediği için kilitleme sayacı hiç ilerlemiyor.

Sonuç: "lockout sabit tutuldu" ifadesi kontrollü bir karşılaştırma çağrıştırıyor;
gerçekte lockout **hiç devreye girmedi**. Deney şunu gösteriyor: *shopping
saldırganı için deneme kilitlemesi tanım gereği bağlayıcı olamaz, çünkü bu
saldırgan hiç yanlış cevap vermez.* Bu doğru ve K2 için yeterli — **ama makalede
bu cümleyle yazılmak zorunda.** "lockout=3 sabit tutuldu" diye yazılırsa,
yapılmamış bir kontrol yapılmış gibi görünür.

**Eksik kalan tek ölçüm:** transpoze. B sabit, lockout ∈ {1, 3, 30} ve P'nin
**değişmediğinin** gösterilmesi. Shopping saldırganı için bu vakum (hiç cevap
göndermiyor), dolayısıyla doğru deney farklı bir saldırganla yapılmalı:
`BruteForceAttacker` lockout ∈ {3, 30} ile — deneme-tarafı kontrolün *başka bir*
saldırganı bağladığını gösterir. Bir hücre. Bu olmadan "iki ayrı kontrol
sınıfı" ifadesi tek kanatlı kalır: issuance'ın bağladığı ölçüldü,
lockout'un neyi bağladığı hiç ölçülmedi.

## 2.3 B=UNLIMITED satırı: meşru operasyonelleştirme, ama tablo tutarsızlığı

Üç ayrı sorun, birbirinden ayrılmalı:

1. **Aynı satırda iki değişken birden değişiyor:** B (10 → ∞) *ve*
   defenseMode (`M1_BUDGET` → `NONE`). "Sınırsız bütçe = M1 kapalı" kavramsal
   olarak savunulabilir, ama satır artık süpürmenin bir noktası değil.
2. **Farklı model, aynı kolon.** Satır 2–6 `P = 1−(1−1/24)^B` kullanıyor;
   satır 7 `P = 1−(1−1/24)^N_A3`, N_A3 = 3457. Yani kısıtlayıcı kaynak bütçeden
   pencere/RTT'ye geçiyor. İkisi aynı `P_predicted` kolonunda, aynı `MATCH`
   damgasıyla sunulunca tek bir eğri izlenimi doğuyor. **Değil.**
3. **Bu satırın ayırt edici gücü sıfır.** P_pred = 1.0, gözlem 10000/10000,
   GA alt sınırı 0.999616. ≥ 0.9997 öngören *herhangi* bir model MATCH alır.
   "6/6 MATCH" başlığında bu satır bir kanıt taşımıyor.

**Öneri:** satır 7'yi tabloda ayırın (ayrı blok veya `model` kolonu), ve
"6/6 MATCH" yerine "5/5 bütçe-modeli hücresi MATCH; ayrıca sınırsız-bütçe
kontrolü P=1.000" yazın.

## 2.4 Süpürme yalnız A3 kolunda — sınırlama, ama doğru sınırlama

A3 (oracle) burada **en muhafazakâr** koldur: saldırgan kuralı doğrudan
okuyabildiği için issuance bütçesi dışında hiçbir şey onu yavaşlatmıyor. Bütçenin
bu kolda bağladığını göstermek, A1/A2'de de bağlayacağını ima eder (A1/A2'de
saldırgan daha zayıf). Yani A1/A2 tekrarı **gerekli değil**; bir cümlelik gerekçe
yeterli.

Karşı taraf: bu, K2'nin kapsamını A3'e sabitliyor. 1. turda fig4/fig7 için
"kol ilan edilmiyor" (N7) demiştim; `b_sweep.csv` kolu **ilan ediyor**
(`arm` kolonu = A3, altı satırda da). Bu düzelmiş.

## 2.5 B ile birlikte değişmiş olabilecek başka değişkenler

Kontrol ettiklerim:
- `lockout` = 3, `arm` = A3, `omega` = 24, `N` = 10000, `seed` = 0 — **hepsi
  altı satırda sabit** ✓. `defenseMode` yalnız satır 7'de değişiyor (2.3).
- **`seed` = 0, altı hücrede de aynı.** Her hücre farklı bir konfigürasyon
  olduğu için bu tek başına hata değil; ama aynı tohum aynı kural dizisini
  üretiyorsa B=1…B=10 hücreleri **iç içe/korelasyonlu** olur (B=1'in tek çekilişi,
  B=10'un ilk çekilişiyle aynı olabilir). Delta'lar bağımsız değildir; bir trend
  testi yapılacaksa bu beyan edilmeli. Harness'ın tohumu hücre başına nasıl
  türettiğini **kontrol edemedim**.
- **Hata/iptal sayısı kayıtlı değil.** Gözlem commit'inde eklenen integrity
  gate (`if errs: ... NO ROW WRITTEN`, `sys.exit(2)`) bir hücreyi sessizce
  iptal ediyor. `b_sweep.csv`'de `errs` kolonu yok. Kaç koşumun iptal edilip
  yeniden başlatıldığını **kontrol edemedim** — kayıt yok. Bir `errs` (veya
  `aborted_runs`) kolonu eklenmeli.

---

# BÖLÜM 3 — YEREL RELAY SONUCU

## 3.1 6 ms neyi ölçüyor: gönderim tarafı, loopback

Kaynağı takip ettim:
`TransferRestController.java:111` → `log.info("DCAS_EMAIL_SEND_MS {}", emailMs)`,
`measure_relay_latency.py:6-7` → *"each of which calls `javaMailSender.send()`
**synchronously in the request path**. The server logs the send() wall time"*.

Yani 6 ms = **sunucunun loopback SMTP sink'ine mesajı teslim etme süresi**.
Alıcının challenge'ı **okuyabilir hâle gelme** süresi değil. A2 tehdit modelinde
T_delivery, saldırganın posta kutusundan okuyabildiği ana kadar geçen süredir;
bu ölçüm o zincirin yalnız ilk halkasını kapsıyor (kuyruk, sağlayıcı işleme,
IMAP/webhook yoklama aralığı yok).

**Bu bir loopback artefaktıdır, gerçekçi bir üretim değeri değildir.** Ama işe
yaramaz değil: geçerli bir **alt sınır** ve bir uç noktadır.

Ek ölçüm kalitesi notları:
- Çözünürlük **tam sayı milisaniye** (`int(m.group(1))`). p50 = 6 ms, min 4,
  max 11 → çözünürlük ölçülen büyüklüğün ~%17'si. Sub-10ms bir niceliği ms
  hassasiyetiyle raporlamak zayıf.
- N = 100.
- Duyarlılık (hesapladım, ω=1700): p50=6ms → N=15000, P=0.999853;
  mean=6.02ms → 0.999849; p95=8ms → 0.998666; max=11ms → 0.991883.
  **Sonuç medyan seçimine karşı dayanıklı** — bu iyi ve yazılmalı.

**Kontrol edemedim:** orijinal 2.131 s'nin (Gmail yolu) aynı
`DCAS_EMAIL_SEND_MS` işaretçisiyle mi yoksa uçtan uca mı ölçüldüğü — Faz-2
raporu pakette yok. Aynı işaretçiyse [6 ms, 2131 ms] aralığı **tutarlı bir
gönderim-tarafı aralığıdır** ve makalenin omurgası olabilir. Uçtan uca ölçüldüyse
iki sayı karşılaştırılamaz ve tüm Deney B geçersizdir. **Bu, yazımdan önce
cevaplanması gereken tek en önemli soru.**

## 3.2 Deney B gecikmeyi bir müdahale olarak uygulamıyor

Kodu okudum. `exp_b_localrelay.py:95,123`:

```python
n_window = int(T_WINDOW / a.T_median)         # 15000
futs = [ex.submit(one_trial_retry, tgt, rcv, a.L, n_window) for _ in range(this)]
```

`one_trial` içinde **issuance başına hiçbir bekleme yok** — döngü 15000
issuance'ı elden geldiğince hızlı çekiyor. 6 ms değeri koşuma yalnızca
`n_window` sayısını *hesaplamak* için giriyor.

Yani Deney B'nin ölçtüğü şey: **"saldırgana 15000 issuance verilirse kazanır."**
Ölçmediği şey: "6 ms teslim gecikmesi altında saldırgan kazanır."
Nedensel zincirin ilk halkası (düşük gecikme → çok deneme) hâlâ kâğıt üstünde bir
hesap. İkinci halka (çok deneme → P=1) ölçüldü, ama zaten analitik olarak
aşikârdı: ω=24 için 15000 deneme, beklenen 24 denemenin 625 katı.

Bu, 1. turdaki fig4 eleştirisinin (N7) aynısıdır, yeni dosyada.
**Doğru deney:** issuance başına gerçek gecikme enjekte edip
T ∈ {0.006, 0.1, 0.5, 2.131} için P'yi ölçmek. O zaman fig4'ün eğrisi ölçülmüş
olur; şu an eğrinin yalnız iki ucu, ikisi de doygun bölgede.

## 3.3 ω=1700 hücresinin N=300 olması

**Evet, sorun — ama istatistik yüzünden değil, beyan yüzünden.**

İstatistiksel olarak N=300 yeterli: P_pred = 0.999853, gözlem 300/300, Wilson
GA [0.987357, 1.0]. P<1 hipotezini reddetmek için 300 fazlasıyla yeter.

Asıl sorun: `predictions_localrelay.csv` **üç hücrenin üçü için de
`N_trials = 1000` ön-kaydediyor** (`make_predictions_localrelay.py:41`:
`"N_trials": 1000`). `local_relay.csv` ω=1700'ü **300** ile koşmuş.
**Ön-kayıttan sapma, hiçbir yerde beyan edilmemiş.** Ne `local_relay.csv`'de
bir not kolonu var, ne `model_corrections.md`'de bir madde.

Bu, K6'nın tam da iddia ettiği disiplinin ihlali. Sapmanın kendisi zararsız;
beyan edilmemiş olması değil. Tek satırlık bir not yeter ("ω=1700 hücresi
issuance başına ~1700 çekiliş gerektirdiğinden N 1000→300 düşürüldü; güç
analizi: P<0.99 tespiti için 300 yeterli").

**Ek endişe (kontrol edemedim):** gözlem commit'inden sonra eklenen ve **hâlâ
commit'lenmemiş** `one_trial_retry`, bir denemeyi transport hatasında 4 kez
yeniden koşuyor. Yeniden koşum, yarıda kalan denemeyi **sıfırdan** başlatıyor.
Hatalar uzun süren denemelerle (ω=1700'de çok issuance tüketenler, yani
*başarısız* olanlar) korelasyonluysa, yeniden koşum başarı yönünde sapma yaratır
— ve bu hücrenin sonucu tam olarak 300/300. Kaç retry olduğu kayıtlı değil.
Bir `retries` kolonu eklenmeli.

## 3.4 K3 şimdi hangi ifadeyle savunulabilir

**Savunulabilir (ölçülmüş):**
> "Referans implementasyon, e-postayı istek yolunda eşzamanlı olarak gönderir.
> Yerel bir SMTP sink'e karşı ölçülen gönderim gecikmesi 6 ms'dir (p50, n=100,
> min 4 / maks 11). Bu gecikmeden türetilen pencere bütçesi altında
> (N = 90 s / 6 ms = 15000) shopping saldırganı |Ω| = 24 ve 140'ta
> 1000/1000, |Ω| = 1700'de 300/300 başarılı olur. Aynı saldırgan, ölçülen
> genel SMTP yolunda (2.131 s, N = 42) sırasıyla 0.83 / 0.26 / 0.02'ye düşer."

**Savunulamaz (ölçülmemiş):**
> "Üretim ortamında teslim gecikmesi sıfıra düşer." — 6 ms bir loopback sink'in
> gönderim tarafıdır; hiçbir üretim relay'i ölçülmedi (3.1).
> "Gecikme, deneme sayısını sınırlayan güvenlik parametresidir." — gecikme
> deneyde bir müdahale olarak uygulanmadı (3.2); üstelik bu cümlenin sahibi
> Brands & Chaum 1993'ten beri mesafe sınırlama ailesidir (`gaps.md` madde 1).

**Doğru çerçeve:** K3'ü bir savunma iddiası olarak değil, bir **dağıtım
kırılganlığı** olarak yazın: *"DCAS'in güvenlik marjı, tasarımın kontrol
etmediği ve dağıtımdan dağıtıma iki buçuk büyüklük mertebesi değişen bir
parametreye (6 ms – 2131 ms) asılıdır."* Bu cümle ölçülmüş iki uca dayanır,
nedensellik iddia etmez ve mesafe sınırlama literatürüyle çakışmaz.

---

# BÖLÜM 4 — GÜNCELLENMİŞ VERDICT

## K2 — issuance muhasebesi ayrı bir kontroldür
### WEAK → **DEFENSIBLE**

**Neden değişti:** N12'nin dayanağı yok oldu. B artık {1,2,3,5,10} üzerinde
değişiyor, lockout altı satırda da 3, ve B=1 hücresi (0.0392, GA
[0.03557, 0.043184]) lockout-tabanlı açıklamanın öngördüğü 0.1199'u **veriyle
reddediyor**. Beş hücrenin kalibrasyonu temiz (|z| < 1.3, sistematik sapma yok).
Kol ilan edilmiş (A3), tahminler ayrı bir commit'te ön-kayıtlı
(9e2b5c4, 20:18:50 → gözlemler fd7f3b6, 21:55:13; **1 sa 36 dk** ara — Faz-4'ün
15 dk 40 sn'lik penceresinden ciddi biçimde iyi).

**Verdict'in bağlı olduğu iki yazım şartı** (yerine getirilmezse WEAK'e döner):
1. "lockout sabit tutuldu" değil, **"shopping saldırganı hiç yanlış cevap
   göndermez, dolayısıyla deneme kilitlemesi yapısal olarak devreye giremez"**
   yazılacak (2.2).
2. `b_sweep.csv` satır 7 (UNLIMITED) tablodan ayrılacak veya `model` kolonu
   eklenecek; "6/6 MATCH" ifadesi kullanılmayacak (2.3).

**Hâlâ eksik olan tek deney:** lockout ∈ {3, 30} × `BruteForceAttacker`, tek
hücre — deneme-tarafı kontrolün *hangi* saldırganı bağladığını gösterir. Bu
olmadan "iki ayrı kontrol sınıfı" ifadesinin yalnız bir kanadı ölçülmüştür.

## K3 — bant-dışı teslim gecikmesi üretimde sıfıra düşer
### NOT SUPPORTED → **WEAK**

**Neden değişti:** 1. turdaki gerekçem *"yalnız modelden hesaplanmış, düşük
gecikmede ölçüm yok"* idi. Artık ölçüm var: `local_relay_latency.csv`
(n=100) ve 2300 gerçek deneme (`local_relay.csv`). Bu itiraz kapandı.

**Neden DEFENSIBLE değil — üç madde, hiçbiri kozmetik:**
1. Ölçülen 6 ms, loopback sink'e **gönderim** süresidir; üretim teslim
   gecikmesi değildir (3.1). "Üretimde" kelimesi hâlâ hiçbir ölçüme dayanmıyor.
2. Gecikme deneyde **müdahale olarak uygulanmadı**; yalnız N=15000 sayısını
   hesaplamakta kullanıldı (3.2). Nedensel iddia ölçülmedi.
3. Ön-kayıtlı N=1000 yerine ω=1700 hücresi N=300 ile koşuldu, **beyan
   edilmeden** (3.3); ve Deney B'nin gözlemleri **hiç commit'lenmedi**
   (Bölüm 5.3).

3.4'teki dar ifadeyle yazılırsa o cümle DEFENSIBLE'dır; K3 başlığı olduğu gibi
kalırsa NOT SUPPORTED'a geri döner.

## N1 / N2 — ön-kayıt üretecinin determinizmi
### N2: **kodda düzeltildi, depoda düzeltilmedi.** N1: **kısmen kapandı.**

**Düzeltilen (doğruladım):** `analysis/make_predictions.py:61` artık
`hashlib.sha256(f"{seed}|{policy}|{L}|{tuple(ms)}")` kullanıyor. Betiği üç
bağımsız süreçte koşturdum: **0.61079 / 0.61079 / 0.61079.** Determinizm gerçek.
§6'nın "fixed deterministic generator now returns 0.61079" beyanı doğru.

**§6'nın duyarlılık analizi — yöntemi sağlam, aritmetiği bir yerde yanlış:**
- r=4 GA yarı-genişliği 0.0417185 ✓ ("0.0417"), 0.0417/0.0038 = 10.97 ✓ ("11×").
- r=7 GA yarı-genişliği 0.021931 ✓ ("0.0219"), 0.0219/0.0038 = 5.76 ✓ ("5.8×");
  0.94144 ± 0.0038 = [0.93764, 0.94524] ✓, GA içinde ✓.
- MC se ≈ 0.0015 ✓, yayılım 0.0038 ≈ 2.5σ ✓.
- **HATA:** *"the low end 0.60975 clears the CI floor 0.605153 by 0.0006"* —
  gerçek değer **0.004597**. 7.7 kat küçük yazılmış. (Kendi marjını olduğundan
  düşük gösteriyor, yani muhafazakâr bir hata; ama sayı tutarsızlığı
  şikâyetine cevaben yazılmış bir dosyada yanlış bir sayı.)

**Yeterli mi? Hayır, üç sebeple:**
1. **Düzeltme commit'li değil.** `git status`: ` M analysis/make_predictions.py`,
   ` M results/model_corrections.md`. Bu dosyaya dokunan son commit
   9e46967 (2026-07-31) ve orada `hash()` hatası **duruyor**. HEAD'i klonlayan
   hakem bozuk üreteci alır. §6'nın "The bug is now fixed" cümlesi çalışma
   ağacı için doğru, **depo için yanlış**.
2. **§6 yalnız P(K≤3)'ü ele alıyor.** 1. turdaki N20 açık kalıyor:
   `design_space.csv` CONTIGUOUS L=10 agg E[k] = **12.5820** vs
   `m2_viability.csv` E_K = **12.5603** (ve ARBITRARY 8.9432 vs 8.9451).
   Aynı büyüklük, iki dosya, iki değer — hiçbir yerde açıklanmıyor.
3. Bkz. Bölüm 5.1 — belgelenen yeniden üretim yolu, "authoritative" dediğiniz
   dosyayı siliyor.

"Committed values are authoritative and are not regenerated" **doğru bir ön-kayıt
duruşudur** ve savunulabilir; ama ancak (a) commit'lendiğinde ve (b) hiçbir
belgelenen komut onları üzerine yazmadığında.

---

# BÖLÜM 5 — YENİ SORUNLAR

Var. On bir tane; ilk üçü ciddi.

## 5.1 [CİDDİ] `make figures`, "authoritative" ön-kayıt dosyasını üzerine yazıyor

`analysis/make_predictions.py:145-147` `results/predictions.csv`'yi **yazıyor**.
`Makefile`'ın `figures:` hedefinin **ilk satırı** bu betiği çağırıyor.

Bunu deneysel olarak gösterdim: betiği koşturdum, `predictions.csv`'deki
`M2_ON_r3` değeri 0.61357 → **0.61079** oldu; `git checkout` ile geri almak
zorunda kaldım.

Yani `model_corrections.md` §6'nın *"the committed pre-registration values …
are not regenerated"* cümlesi ile `Makefile` **doğrudan çelişiyor**. Belgelenen
yeniden üretim komutunu koşturan hakem, ön-kayıt kaydını yok eder ve makalede
yazan 0.61357 yerine 0.61079 bulur. Bu, N2'nin yerine geçen yeni ve daha kötü
bir hâl: eskiden dosya yeniden üretilemiyordu; şimdi yeniden üretiliyor ve
**farklı bir değerle üzerine yazılıyor**.

Düzeltme: `make_predictions.py`'yi `--out` zorunlu hâle getirin veya
`predictions.csv` varsa yazmayı reddettirin; `Makefile`'dan çıkarın.

## 5.2 [CİDDİ] Düzeltmenin kendisi commit'li değil

` M analysis/make_predictions.py` (SHA-256 düzeltmesi),
` M results/model_corrections.md` (§6 notu). İkisi de çalışma ağacında.
HEAD (`fe0bdb9`) bozuk üreteci ve §6'sız notu içeriyor.

## 5.3 [CİDDİ] Deney B'nin gözlemleri commit'lenmemiş

- `9e2b5c4` (20:18:50) Exp A ön-kayıt → yalnız `predictions_bsweep.csv` ✓
- `fd7f3b6` (21:55:13) Exp A gözlemler → `b_sweep.csv` ✓ **(temiz)**
- `fe0bdb9` (21:59:19) Exp B ön-kayıt → `local_relay_latency.csv`,
  `predictions_localrelay.csv` ✓
- **`local_relay.csv` = `??` (untracked).** HEAD, Deney B'nin ön-kayıt commit'i.

Yani şu an depoda Deney B'nin **ön-kaydı var, sonucu yok**. K3'ün tüm yeni
kanıtı commit dışı.

## 5.4 Deney B'nin koşucusu ön-kayıttan sonra değiştirilmiş, ve commit'lenmemiş

` M attack-harness/analysis/exp_b_localrelay.py` — `fe0bdb9`'dan sonra
`one_trial_retry` (4 denemeli retry + backoff) eklenmiş, `--restart-cmd`
`--restart-script` olmuş. Ölçüm aleti ön-kayıttan sonra değişti ve değişiklik
commit'lenmedi. (Retry'nin yön yanlılığı için bkz. 3.3.)

## 5.5 [YENİ SAYI ÇAKIŞMASI] Aynı büyüklük, iki N=10000 ölçümü, uyuşmuyor

`attack_results.csv` `shopping_p_sample` (PS L=6, A3, `p_per_sample`) ile
`b_sweep.csv` B=1 satırı **aynı büyüklüğü** ölçüyor: tek bir issuance'ın
cevaplanabilir olma olasılığı.

| kaynak | N | gözlem |
|---|---|---|
| `attack_results.csv` shopping_p_sample | 10000 | **0.0455** |
| `b_sweep.csv` B=1 | 10000 | **0.0392** |

İki oran farkı testi: fark 0.0063, se 0.002848, **z = 2.21 (p ≈ 0.027)**.
İkisi de model değeri 0.041667'ye karşı **MATCH** damgalı, ama modeli iki
taraftan kuşatıyorlar ve birbirleriyle bağdaşmıyorlar.

1. turda `shopping_p_sample`'ın 0.0455'ini "açıklanmamış" diye işaretlemiştim
(N21). Yeni deney onu açıklamadı; **onunla çelişen ikinci bir sayı üretti** ve
eskisinin artık aykırı göründüğünü hiçbir yerde belirtmiyor. Kalibrasyon
tablosunda iki satır yan yana durursa hakem bunu bulur.

## 5.6 [YENİ SAYI ÇAKIŞMASI] T_rtt ve N_A3 sessizce değişmiş

| kaynak | T_rtt | N_A3 |
|---|---|---|
| `analysis/make_predictions.py` | 0.0137 s | 3284 |
| `results/predictions_bsweep.csv` | 0.0130164 s | 3457 |

%5.3 değişim, hiçbir yerde beyan edilmemiş. Aritmetiği doğru
(floor(90/(2×0.0130164)) = 3457 ✓), ama pakette artık iki N_A3 var — 1. turdaki
N1 kusurunun aynısı, yeni dosyada.

## 5.7 Ön-kayıttan beyan edilmemiş sapma: N_trials 1000 → 300

`predictions_localrelay.csv` üç hücre için de `N_trials = 1000`;
`local_relay.csv` ω=1700'ü **300** ile koşmuş. Not yok. (3.3)

## 5.8 `model_corrections.md` §6'da aritmetik hata

"clears the CI floor 0.605153 by **0.0006**" → gerçek **0.004597**.

## 5.9 Verdict kuralı ön-kayıttan sonra değişti

`exp_a_bsweep.py`, gözlem commit'inde (`fd7f3b6`):
`lo <= P_pred <= hi` → `lo - EPS <= P_pred <= hi + EPS`, EPS = 1e-9.

Gerekçe kodda yazılı ve makul (k=n'de Wilson üst sınırının float artefaktı),
büyüklük zararsız. **Ama:** belirtilen gerekçe bende yeniden üretilmedi
(üst sınır tam 1.0 çıkıyor, hi−1 = 0.0), ve kural değişikliğinden sınıf
değiştiren tek satır — gerekçeye göre — manşet `UNLIMITED` satırı. Skorlama
kuralının ön-kayıttan sonra düzenlendiği, tek cümleyle beyan edilmeli.

## 5.10 `local_relay.csv` kolu ve savunma modunu ilan etmiyor

`b_sweep.csv`'de `arm` ve `defenseMode` kolonları var (iyi). `local_relay.csv`'de
**ikisi de yok** — yalnız `predictions_localrelay.csv`'de (`A2`, `NONE`).
Gözlem dosyası tek başına okunduğunda hangi tehdit modelinde olduğu belirsiz.
1. turdaki N7'nin (fig4 kolunu ilan etmiyor) tekrarı.

## 5.11 Hata/retry sayıları hiçbir gözlem dosyasında yok

Her iki deneyde de integrity gate ve (B'de) retry mantığı var; `b_sweep.csv` ve
`local_relay.csv`'de `errs` / `retries` / `aborted_runs` kolonu yok. Kaç koşumun
iptal edilip yeniden başlatıldığını **kontrol edemedim**. Bir "biz yalnız temiz
koşumları kaydediyoruz" politikası, kaç kirli koşum olduğu yazılmadan
denetlenemez.

---

## Özet

| | 1. tur | 2. tur | Not |
|---|---|---|---|
| K2 | WEAK | **DEFENSIBLE** | B=1 satırı lockout hipotezini reddediyor; iki yazım şartı ve bir eksik hücre var |
| K3 | NOT SUPPORTED | **WEAK** | ölçüm var, ama gönderim-tarafı loopback ve gecikme müdahale olarak uygulanmadı |
| N2 | açık | **kodda kapalı, depoda açık** | SHA-256 doğrulandı (3/3 = 0.61079); commit'lenmemiş |
| N1 | açık | **kısmen kapalı** | P(K≤3) belgelendi ve sınırlandı; E[k] (N20) açık |

**Yazımdan önce, sırayla:** (1) 5.1 — `Makefile`'ın ön-kaydı silmesini durdurun;
(2) 5.2/5.3 — düzeltmeyi ve Deney B sonuçlarını commit'leyin; (3) 3.1 — 2.131 s'nin
aynı işaretçiyle ölçülüp ölçülmediğini metinden doğrulayın (tüm Deney B buna
bağlı); (4) 5.5 — 0.0455 / 0.0392 çakışmasını çözün; (5) 5.6/5.7/5.8 — üç sayı
düzeltmesi ve bir sapma beyanı.

**Kontrol edemediklerim:** 2.131 s'nin ölçüm yöntemi (Faz-2 raporu pakette yok);
harness'ın hücre başına tohum türetimi; iptal edilen/yeniden koşulan hücre
sayısı; `H.wilson`'ın float yolu (EPS gerekçesi).
