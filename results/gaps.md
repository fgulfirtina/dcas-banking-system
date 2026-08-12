# Kaçırdığınız aileler

Somut olmaya çalıştım: her madde "şu aile, şu kadar makale, hiçbirine bakmamışsınız,
şu iddianızı vurur" biçiminde. Sıralama, makalenin reddedilme riskine göre.

Mevcut taslakta (`rapor/DCAS/otp_extract/full_text.txt`) **10 referans** var; en
yenisi NIST SP 800-63-4 (2025). Aşağıdaki ailelerin hiçbirinden tek referans yok.

---

## 1. Mesafe sınırlama / röle saldırısı ailesi — K3'ü doğrudan vuruyor
**Havuzunuzda hiç geçmiyor. En kritik boşluk.**

"Gecikme kendisi bir güvenlik parametresidir" ifadesi 1993'te Brands & Chaum ile
yayınlandı ve o tarihten beri sürekli bir alt-alan. OpenAlex'te yalnız
`cited_by_count > 50` filtresiyle bile **16 makale** var (Hancke & Kuhn 2005,
Clulow et al. 2006, Drimer & Murdoch 2007, Kim et al. 2009, Avoine et al. 2011,
Boureanu et al. 2015 …), toplam sayı çok daha fazla.

Ayrıca literatür sizin lehinize değil aleyhinize: Clulow et al. (2006) tam olarak
gecikme-tabanlı güvencelerin nasıl kırıldığını gösteriyor.

**Ne yapmalı:** K3'ü "gecikme güvenlik parametresidir" diye değil, "*teslim*
gecikmesi *deneme sayısını* sınırlar ve üretimde sıfıra düşer" diye konumlandırın;
mesafe sınırlamaya atıf verip farkı bir paragrafta yazın. Bu yapılmazsa K3
savunulamaz.

## 2. Uyarlamalı oracle sorgulama / pre-play — K2'nin gerçek atası
**Havuzunuzda hiç geçmiyor.**

Berkman & Ostrovsky (FC 2007), Mannan & van Oorschot (FC 2008), Focardi & Luccio
(ToCS 2012), Bond et al. (IEEE S&P 2014). Bunlar "saldırgan sorguyu kendi seçer,
dolayısıyla tekdüze olasılık geçersizdir" ailesi. Aspinall & Just'un kendi
kaynakçasında [6] ve [7] olarak duruyor — yani tohum makalenizin *geri* atıflarını
taramamışsınız.

**Ne yapmalı:** K2'yi bu ailenin kısmi-kimlik-bilgisi bağlamına taşınması olarak
sunun; "issuance-tarafı muhasebe vs deneme-tarafı kilitleme" ayrımını
Alsaleh et al. (TDSC 2011) karşısında yazın.

## 3. AiTM 2022–2026 — tehdit modeli kararınızın en büyük riski
Taslak tam senkron AiTM'yi tehdit modelinden **dışarıda bırakıyor**. Ama
Kondracki et al. (CCS 2021) tam olarak bunun vahşi doğada yaygın ve
ticarileşmiş olduğunu ölçüyor. Bu makalenin ileri atıflarında **2023–2026 arası
19 makale** var (SpacePhish, Deep Dive into Client-Side Anti-Phishing 2024,
A Closer Look At Modern Evasive Phishing Emails DSN 2025, Automated Detection of
Reverse Proxy-Based Phishing Campaigns 2025 …). Taslakta bunlardan **sıfır** tanesi.

**Ne yapmalı:** Dışlamayı gerekçelendirmek yerine ölçün: DCAS'in tam senkron AiTM
altında ne kadar zaman kazandırdığını (T_delivery cinsinden) söyleyin. "Kapsam
dışı" cümlesi 2026'da geçmez.

## 4. FIDO2 / passkey 2023–2026 — "neden bunu yapıyorsunuz" sorusu
Taslakta sıfır referans. Bu ailede 2023 sonrası ilgili ve hakemli olarak en az
**8 kayıt** buldum (Bindel/Cremers/Zhao S&P 2023; Lyastani et al. NDSS 2023;
Matzen et al. 2025; Catalano et al. JCVHT 2025; Kim et al. IFIP SEC 2024;
Willis-Arnold et al. EuroUSEC 2025 …).

İyi haber: literatür sizi destekliyor. Ulqinaku et al. (USENIX Sec 2021) FIDO'nun
downgrade ile atlatılabildiğini, Catalano et al. (2025) browser-in-the-middle ile
yenilebildiğini, Matzen et al. (2025) benimsemenin hâlâ düşük olduğunu gösteriyor.
Bu üçü olmadan "OTP altyapısı yaşıyor, ona yamayız" argümanı boşta kalıyor.

## 5. Rotasyon / expiration ailesi — K5 için
Havuzunuzda yok. Zhang, Monrose & Reiter (CCS 2010), Chiasson & van Oorschot
(DCC 2015), Habib et al. (SOUPS 2018). Bu literatürün genel sonucu zorunlu
rotasyonun **beklenenden az işe yaradığı** — K5'i savunurken bunun farkında
olduğunuzu göstermelisiniz.

## 6. Doğrudan rakip: HTOTP (TIFS 2025)
Ding & Wang, *HTOTP: Honey Time-Based One-Time Passwords*,
IEEE TIFS 2025, doi:10.1109/tifs.2025.3550075. Aynı problemi (yakalanmış OTP'yi
saldırgan için kullanılamaz kılmak) farklı mekanizmayla, Q1 dergide, geçen yıl
çözüyor. Ayrıca temeli Juels & Rivest (CCS 2013).

Bu, "kaçırılan aile" değil **kaçırılan rakip**. Karşılaştırma tablosu olmadan
hakem bunu bulur.

## 7. Tahmin metriği çerçevesi — sayısal iddialarınızın dili
Taslak "%0.71 başarı" ve "140 kat azalma" diyor. Bu ifadeler Bonneau'nun
α-guesswork çerçevesi (S&P 2012) ve Blocki & Liu'nun (S&P 2023) istatistiksel
geçerlilik koşulları olmadan hakem karşısında dayanmaz. Ayrıca TSW
kullanıcı-seçimli olduğu için Wang et al. (CCS 2016, targeted guessing)
tekdüzelik varsayımınızı doğrudan hedef alıyor.

## 8. Kısmi-kimlik-bilgisi ailesinin gerçek boyutu (iyi haber)
DBLP'de `"partial password"` sorgusu **tüm zamanlarda toplam 6 kayıt** döndürüyor.
Aspinall & Just'un ileri atıfları: OpenAlex 8, Semantic Scholar 4. Yani bu
gerçekten seyrek bir alan — makalenin "az çalışılmış" iddiası doğru ve
niceliklendirilebilir. Bunu tabloya koyun; hakem için ikna edicidir.

## 9. Boş aileler (dürüstlük için)
- **MFA fatigue / push bombing:** hakemli akademik literatür bulamadım. OpenAlex
  `title.search "MFA fatigue"` → 10 sonuç, 8'i ergonomi/kas yorgunluğu, kalan 2'si
  hakemsiz. Endüstri raporu bol, akademi yok. K2 için fırsat.
- **Güvenlikte ön-kayıt (K6):** uygulanmış örnek bulamadım — ama ön-kayıt
  metodoloji bölümünde geçer, başlık araması bulamaz. Bu boşluk iddiası
  diğerlerinden zayıf; "ilk" demeyin.
- **"grid card authentication", "positional password":** sırasıyla 2 ve 0 anlamlı
  sonuç. Aile yok.

---

## Aramadığım / bulamadığım yerler (sınırlamalar)
- Google Scholar'a doğrudan erişemedim; ileri atıflar OpenAlex + Semantic Scholar
  ile alındı. S1 için ikisi de küçük sayı verdi (8 ve 4) — Scholar daha fazlasını
  gösterebilir.
- Tam metin yalnız iki makale için okundu (Aspinall & Just, Mourouzis et al.).
  Diğerleri için özet + doğrulanmış metadata düzeyinde kaldım; `literature.csv`'deki
  `one_line_relevance` alanları buna göre okunmalı.
- `FLAG-` işaretli 5 satırda DOI doğrulanamadı (venue+yıl doğrulandı):
  Just & Aspinall ICITST 2012, Mourouzis et al. (arXiv, hakemli venue yok),
  Lee et al. SOUPS 2020, Drimer & Murdoch USENIX Sec 2007, Habib et al. SOUPS 2018.
  USENIX yayınlarının DOI'si zaten yoktur; ICITST'ninki IEEE Xplore'da
  (doc 6470955) ama DOI çözümlenemedi.
