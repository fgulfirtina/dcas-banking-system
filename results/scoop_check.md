# Scoop kontrolü — K1–K6

Tarih: 2026-08-06. Yöntem: önce atıf grafiği (OpenAlex `cites:` + Semantic Scholar
`citations` + DBLP), sonra aile-aile anahtar kelime. Tohumlar S1–S5 çözümlendi;
S1 ve S2'nin **tüm** ileri atıfları tek tek okundu. S1 (Aspinall & Just) ve
Mourouzis et al. **tam metin** indirilip anahtar kelime taramasından geçirildi —
verdict'ler başlıktan/özetten değil, metinden.

Bir uyarı: bu bir kanıt-yokluğu taraması. "NOVEL" = *aradığım yerlerde bulamadım*,
"kimse yapmamış" değil. Her verdict'in altında nerede aradığım yazıyor.

---

## K1 — Kısmi-kimlik-bilgisi + TOTP kompozisyonunun ampirik güvenlik karakterizasyonu
### Verdict: **PARTIALLY COVERED**

İddianın iki ekseni var ve ikisi de ayrı ayrı yayınlanmış:

**Sır ömrü ekseni — YAYINLANMIŞ (2013, analitik).** Aspinall & Just (FC 2013)
"recording attack" başlığı altında tam olarak bunu veriyor. Tam metinden:

> "And once k > 1 runs have been recorded, an attacker can respond to an increasing
> number of challenges. […] How quickly are positions learned? The following
> recurrence defines the probability p^m_n …"

Bu bizim E[k]'mizin ta kendisi — 13 yıl önce, analitik olarak. Hopper & Blum
(ASIACRYPT 2001) aynı sorunun kanonik teorik formülasyonu; Asghar et al.
(TIFS 2015) lineerleştirme ile alt sınırı sıkıştırıyor.

**Sorgu uzayı ekseni — YAYINLANMIŞ (2016, preprint).** Mourouzis, Wójcik &
Komninos challenge uzayını iadeli/iadesiz olarak açıkça sayıyor (C(n,m) ve
multiset katsayısı) ve `p_k(X=i)` dağılımını veriyor. Ancak hakemli venue'da
değil (sadece arXiv:1701.00104) — bu bir fırsat: alıntılanabilir ama "yayınlanmış
literatür" olarak sizi bloklamaz.

**Bizim eklediğimiz fark (tek cümle):** Kısmi statik sırrın *zaman-değişken* bir
TOTP ile kompoze edilmesi — yani her oturumda cevabın bir kısmının zaten taze
olması — ve E[k]'nin analitik değil **canlı bir gerçeklenmede, savunma mekanizmaları
kapalıyken ölçülmesi**; ikisi de literatürde yok.

> **Düzeltme (son tur, madde 4).** Bu cümle önceden *"çalışan bir implementasyonda,
> **canlı kilitleme altında** ölçülmesi"* diyordu. **Veri bunu desteklemiyor ve ifade
> daraltıldı.** `results/attack_results.csv`'deki **her** `CollectorAttacker` satırında
> `defenseMode = NONE`: collector hücreleri (`collector_M2_OFF` ×3,
> `collector_M2_ON_r2/r3/r4/r5/r7/r10`) hiçbiri kilitleme altında koşulmadı. Pakette
> `defenseMode = BOTH` ile koşulan hücreler `m1_budget_enforcement`,
> `m1p_resend_idempotent` ve `shopping_capped`'tir; hiçbiri bir collector hücresi
> değildir, yani E[k] **kilitleme altında ölçülmemiştir**. Ölçüm canlıdır — orası
> doğru — ama savunmasız bir konfigürasyonda canlıdır. Sınırlama olarak
> `results/deviations.md` S6'ya da yazıldı.

**K1'in gerçek deltası (ve manşeti bu olmalı):** E[k]'nin kendisi zaten Aspinall &
Just'ın rekürsiyonuna uyuyor, yani ölçüm 2013'ü tekrar ediyor. Modelin veremeyeceği,
yalnızca çalışan sistemden çıkan bulgu **M2 düzeltmesidir**: saldırganın kendi başarılı
auth'u bir rotasyon slotu tüketiyor, dolayısıyla efektif bütçe r değil **r−1**
(`model_corrections.md` §3). Bu, paketteki üç model düzeltmesinden **out-of-sample
doğrulaması olan tek düzeltmedir** (r ∈ {4,7}, `40ff0a3`'te ayrıca ön-kayıtlı).

**Riskler:** (a) Just & Aspinall (ICITST 2012) UK bankalarında *çift* kimlik
bilgisinin kısmi sorgulanmasını zaten incelemiş — TSW+TOTP'nin doğrudan atası,
atıf verilmezse hakem bulur. (b) Ding & Wang'ın **HTOTP (TIFS 2025)** aynı hedefi
(yakalanan OTP'yi kullanılamaz kılmak) farklı mekanizmayla çözüyor; karşılaştırma
yapılmadan makale geçmez.

---

## K2 — "Challenge shopping": P=1/|Ω| geçersiz, issuance muhasebesi olmadan savunma yok
### Verdict: **PARTIALLY COVERED** (ilke yayınlanmış, uygulaması değil)

**İlke yayınlanmış.** Bond, Choudary, Murdoch, Skorobogatov & Anderson,
*Chip and Skim: Cloning EMV Cards with the Pre-play Attack* (IEEE S&P 2014):
EMV'nin "unpredictable number"ı saldırganca öngörülebilir/kontrol edilebilir
olduğunda tazelik varsayımı çöker. Yapı bizimkiyle birebir aynı.
Aynı ailede: Berkman & Ostrovsky (FC 2007) ve Focardi & Luccio (ToCS 2012) —
saldırgan **kendi seçtiği** sorguları oracle'a gönderip sırrı azar azar öğreniyor;
Focardi & Luccio bunu Mastermind oyunu olarak resmileştirip minimum sorgu sayısını
veriyor. Bu, uyarlamalı challenge seçiminin resmi modeli.

**S1 tam metninde eşiğine gelinmiş ama adı konmamış:**

> "If the response is not correct, the user is challenged again, perhaps using the
> same challenge or perhaps changing the challenge. We observed both cases, and
> rate limits being enforced to restrict the number of **attempts**."

Yani Aspinall & Just (i) bankaların bazılarının yeniden denemede challenge'ı
*değiştirdiğini* gözlemlemiş, (ii) hız sınırının **deneme** üzerinde olduğunu not
etmiş — ama saldırganın *kasten* yeni challenge talep ederek elverişli olanı
avlamasını modellememiş, ve issuance-sınırı ile deneme-sınırı ayrımını yapmamış.
Alsaleh, Mannan & van Oorschot (TDSC 2011) da standart savunmayı deneme sayarak
kuruyor.

**Bizim eklediğimiz fark (tek cümle):** Kısmi-kimlik-bilgisi + OTP kompozisyonunda
challenge talebi ücretsiz olduğu için başarı olasılığı 1/|Ω| değil geometrik
`1−(1−1/|Ω|)^N` (N = T_window/T_delivery) olur ve doğru savunma deneme-tarafı
kilitleme değil **issuance-tarafı bütçe (B)** muhasebesidir — bu ayrımı yapan bir
çalışma bulamadım.

**Bonus bulgu:** "MFA fatigue / push bombing" (saldırganın issuance oranını
sürmesi) için **hakemli akademik literatür pratikte yok** — OpenAlex `title.search`
ve hedefli web araması yalnız endüstri raporu döndürdü. K2'yi bu boşluğa
konumlandırmak güçlü bir hamle.

---

## K3 — Bant-dışı teslim gecikmesinin kendisi bir güvenlik parametresi
### Verdict: **PARTIALLY COVERED** (iddia edildiği hâliyle savunulamaz)

Sizin havuzunuzda olmayan ama tam bu iddiayı kapsayan bir aile var:
**mesafe sınırlama (distance bounding)**. Brands & Chaum (EUROCRYPT 1993)
challenge-response turunun **gecikmesini** doğrudan güvenlik parametresi yapan
protokol ailesini kurdu; Hancke & Kuhn (SecureComm 2005), Clulow et al.
(ESAS 2006), Drimer & Murdoch (USENIX Sec 2007, bankacılık kartları) devam ettirdi.
"Gecikme bir güvenlik parametresidir" cümlesi 1993'ten beri yayınlanmış.

Ayrıca Čagalj, Perković & Bugarić (TIFS 2014) bilişsel doğrulama şemalarında
zamanlamanın **sızıntı** olduğunu gösteriyor — sizin iddianızın tam tersi yönü;
hakem bunu getirir.

**Bulamadığım şey (ve nerede aradığım):** Bant-dışı **teslim** gecikmesinin
saldırı *hızını* sınırlayan parametre olarak ele alınması, yani
`N = T_window / T_delivery`. Aradığım yerler: OpenAlex title-search
("delivery latency security", "network latency authentication", "time window brute
force", "out-of-band authentication" — 33 sonucun tamamı okundu), S3'ün 35 ileri
atıfı, S5'in 38 ileri atıfı, Reaves et al. (S&P 2016 — SMS ekosistemini ölçüyor
ama gecikmeyi güvenlik parametresi yapmıyor). Bulamadım.

**Bizim eklediğimiz fark (tek cümle):** Mesafe sınırlama gecikmeyi *mesafe* için
kullanır; biz teslim gecikmesini *deneme sayısının üst sınırı* için kullanıyoruz ve
üretim ortamında bu parametrenin (no-op mail sink, anında SMS) sessizce sıfıra
düştüğünü gösteriyoruz — ikinci yarı literatürde yok.

**Şart:** K3 mesafe-sınırlama ailesine atıf verip farkını yazmadan sunulursa
reddedilir.

---

## K4 — "Ölü karakter" kuralı: L > 2·m_max olan karakterler hiç istenmiyor
### Verdict: **NOVEL** (aradığım yerlerde yok)

Nerede aradım:
- S1 (Aspinall & Just) **tam metin**, anahtar kelime taraması: `never`, `unused`,
  `positions` — pozisyonların hiç sorulmaması diye bir analiz yok.
- Mourouzis et al. **tam metin**: challenge uzayını sayıyor ama erişilemeyen
  pozisyon kavramı yok.
- DBLP `"partial password"` → **tüm zamanlarda toplam 6 kayıt**, altısı da okundu.
- S1'in ileri atıfları: OpenAlex 8, Semantic Scholar 4 — hepsi okundu.
- OpenAlex: "positional password" (0 sonuç), "grid card authentication" (2, ilgisiz).

En yakın akraba **Şahin & Li (CCS 2021)**, typo-tolerans: politika seçiminin
efektif sorgu uzayını sessizce küçültmesini niceliklendiriyor. Aynı *tür* argüman,
farklı mekanizma — metodolojik şablon olarak kullanın.

**Uyarı (novelty değil, sunum meselesi):** Bu bir gözlem, teorem değil; L > 2·m_max
ise C(L,m) örneklemesinin bazı pozisyonları hiç kapsamaması aritmetik bir sonuç.
Katkı olarak dayanması, **ölçülmüş kullanılabilirlik maliyetine** bağlı ("kullanıcı
L karakter ezberliyor, bunların x%'i hiçbir zaman sorulmuyor"). Bonneau et al.
(S&P 2012) çerçevesinde ifade edin.

---

## K5 — Sır rotasyon periyodunun uygulanabilirliği segment politikasına bağlı
### Verdict: **PARTIALLY COVERED**

Rotasyonun kendisi olgun bir literatür — havuzunuzda hiç yok:
- Zhang, Monrose & Reiter (CCS 2010): zorunlu rotasyonun saldırgana karşı gerçek
  kazancını ampirik ölçüyor; kazanç küçük.
- Chiasson & van Oorschot (DCC 2015): rotasyon periyodunun avantajını analitik
  niceliklendiriyor.
- Habib et al. (SOUPS 2018): rotasyon altında kullanıcı davranışı.

Bunların hepsi *tam* parola için ve *kullanıcı dönüşüm kalıpları* üzerinden. Sizin
sorunuz farklı: rotasyon, **pozisyonel kısmi ifşa hızını** (E[k]) geçebiliyor mu.

**Bizim eklediğimiz fark (tek cümle):** Rotasyonun yararı kullanıcı seçim
kalıplarına değil, hangi pozisyonların erişilebilir olduğunu belirleyen **segment
politikasına** bağlı — yani K4 ile aynı mekanizma rotasyon fizibilitesini de
belirliyor; bu bağlantıyı kuran bir çalışma bulamadım.

---

## K6 — Metodoloji: ön-kayıt + out-of-sample model doğrulaması
### Verdict: **PARTIALLY COVERED** — "ilk" demeyin, "uyguladık" deyin

Ön-kayıt bir fikir olarak fazlasıyla yayınlanmış (Nosek et al., PNAS 2018 ve
OpenAlex'te 2016 sonrası 2470 kayıt). Güvenlik alanında **argüman olarak** da
yayınlanmış: Herley & van Oorschot, *SoK: Science, Security and the Elusive Goal
of Security as a Scientific Pursuit* (IEEE S&P 2017) tam da yanlışlanabilirlik ve
ön-kayıt eksikliğini eleştiriyor. Tekrarlanabilirlik/artifact tarafı da var
(Olszewski et al. 2025, 11 yıllık tarama; Hantke et al. CCS 2023).
Blocki & Liu (S&P 2023) ampirik parola verisinden çıkarım yapmanın istatistiksel
geçerlilik koşullarını veriyor — MATCH ölçütünüzün en yakın akrabası.

**Bulamadığım:** Kendi saldırı tahminlerini önceden kaydedip sonra
predicted-vs-observed raporlayan bir *dogrulama güvenliği* makalesi. Aradığım
yerler: OpenAlex title-search ("pre-registration security research" 0,
"registered report computer security" 0, "pre-registered study security" 1 ilgisiz),
DBLP, S5'in ileri atıfları, SOUPS/USENIX hedefli araması.

**Sınır — dürüstçe:** Ön-kayıt metodoloji bölümünde geçer, başlıkta/özette değil;
başlık araması bunu bulamaz. Yani bu "bulamadım" diğerlerinden daha zayıf.

**Bizim eklediğimiz fark (tek cümle):** Ön-kayıt + out-of-sample doğrulamanın
*kimlik doğrulama güvenliği ölçümünde uygulanmış bir örneği* — commit sırasının
kanıt olduğu, 178 hücrenin tamamının hesabının verildiği (`coverage.csv`) ve tek
post-hoc model değişikliğinin belgelenip r∈{4,7}'de yeniden doğrulandığı bir
protokol.

**Sunum uyarısı:** "İlk kez ön-kayıt yaptık" ifadesi savunulamaz ve hakemi kışkırtır.
"Yerleşmiş bir açık-bilim pratiğini, güvenlik ölçümünün nadiren yaptığı biçimde
uyguladık" ifadesi savunulabilir ve Herley & van Oorschot'a dayanır.

---

## Özet tablo

| İddia | Verdict | En tehlikeli önceki çalışma |
|---|---|---|
| K1 | PARTIALLY COVERED | Aspinall & Just FC 2013 (E[k] zaten var); HTOTP TIFS 2025 (rakip) |
| K2 | PARTIALLY COVERED | Bond et al. S&P 2014 pre-play (aynı ilke); Focardi & Luccio ToCS 2012 |
| K3 | PARTIALLY COVERED | Brands & Chaum 1993 + tüm mesafe sınırlama ailesi |
| K4 | NOVEL | (yok) — en yakın: Şahin & Li CCS 2021 |
| K5 | PARTIALLY COVERED | Zhang et al. CCS 2010; Chiasson & van Oorschot DCC 2015 |
| K6 | PARTIALLY COVERED | Herley & van Oorschot S&P 2017 (argüman); Nosek PNAS 2018 |
