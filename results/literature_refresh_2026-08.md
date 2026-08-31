# Literatür tazelemesi — dar kapsam (2026-07-01 → 2026-08-31)

Tarih: 2026-08-31. Önceki tam tarama: 2026-08-06 (`scoop_check.md`).
Kapsam: **yalnız K2 ve K3 scoop riski + HTOTP ileri atıfları + K1–K6'ya
dokunan 2026-07 sonrası genel sonuçlar.** Tam tarama değildir; 2026-07-01
öncesi hiçbir kayıt raporlanmamıştır.

## Kullanılan kaynaklar ve doğrulama
- **OpenAlex** (`from_publication_date:2026-07-01` filtresiyle): 25+ sorgu;
  `cites:` ile Bond et al. ve HTOTP ileri atıfları.
- **Semantic Scholar** graph API: Bond ve HTOTP ileri atıfları (bağımsız
  ikinci atıf grafiği); anahtar kelime aramalarının bir kısmı HTTP 429 ile
  reddedildi — sınırlama olarak aşağıda.
- **arXiv API**, `cat:cs.CR`, submittedDate ile sıralı: OTP, challenge-response,
  rate limiting, lockout, phishing, MFA, password guessing, FIDO2 — 8 sorgu.
- **USENIX Security '26** (12 Ağu 2026) tam teknik program: 376 benzersiz başlık.
- **SOUPS 2026** (24–26 Ağu 2026, Hannover) tam proceedings: 38 başlık.
- **Dergi taraması** (C&S, JISA, TIFS, IJIS) 2026-07-01 sonrası.
- Yeni aday kayıtların **tümü** Crossref veya USENIX'in kendi sayfasından
  venue+yıl+yazar düzeyinde doğrulandı. Doğrulanamayan satır yok.

---

## 1. K2 — issuance muhasebesi vs deneme kilitleme

### Verdict: **DEĞİŞMEDİ — PARTIALLY COVERED**

**Bond et al. (S&P 2014) ileri atıfları, 2026-07-01 sonrası: SIFIR.**
- OpenAlex `cites:W2096473396,from_publication_date:2026-07-01` → count = 0.
- Semantic Scholar (100 citer): en yeni atıf **2026-03-07** (SoK: Evolution,
  Security, and Fundamental Properties of Transactional Systems, SACMAT) —
  pencerenin dışında, zaten önceki taramanın kapsamındaydı.

Yani K2'nin en tehlikeli önceki çalışmasına 3,5 haftada yeni bir takipçi gelmedi.

**Anahtar kelime taraması sonuçsuz.** "challenge issuance", "rate limiting +
authentication attack", "unpredictable number", "pre-play attack", "nonce reuse
+ authentication", "account lockout", "MFA fatigue" (OpenAlex'te 2026-07 sonrası
**0 kayıt**), "push notification + authentication attack" — dönen sonuçların
hiçbiri issuance-tarafı muhasebe ile deneme-tarafı kilitleme ayrımını yapmıyor.
Sonuçlar ezici çoğunlukla PUF/IoT/blockchain hafif protokol tasarımı ve Zenodo
öz-yayınları.

**Önceki taramanın "MFA fatigue akademik literatürü yok" bulgusu hâlâ geçerli:**
OpenAlex 2026-07 sonrası `"MFA fatigue"` → 0 sonuç. K2'nin konumlandığı boşluk
kapanmamış.

**Tek sınır çizgisi bulgu (scoop değil):** Ahvanooey, Zhao & Mazurczyk, ACM TOSEM
2026-07-21 (aşağıda) leakage-resilient giriş ailesinde yeni bir şema öneriyor ama
issuance oranını hiç ele almıyor — deneme başına gizli-kombinasyon seçimi
üzerine kurulu. K2'yi vurmuyor.

---

## 2. K3 — teslim gecikmesi / tazelik penceresi

### Verdict: **DEĞİŞMEDİ — PARTIALLY COVERED**

Aranan ve **hiçbir ilgili sonuç dönmeyen** ifadeler (hepsi 2026-07-01 sonrası):
`"out-of-band" + authentication`, `"delivery latency" + security`,
`"attack window" + authentication`, `"freshness" + authentication + replay`,
`"attacker budget" + measurement`, `"SMS" + "one-time password" + interception`.

**Mesafe sınırlama ailesinde pencerede tek kayıt var** ve bizim alanımıza
girmiyor: *Security evaluation of quantum distance-bounding protocols via
semidefinite programming* (arXiv 2607.13464, 2026-07-15) — kuantum DB
protokollerinin SDP ile güvenlik değerlendirmesi; mesafe için gecikme, teslim
gecikmesi için değil. K3'ün ayrımını tehdit etmiyor, atıf gerektirmiyor.

Diğerleri (`SSHafe`, arXiv 2608.09066) SSH brute-force tespiti + kimlik bilgisi
rotasyonu — deneme sayan klasik savunma; K3'e değil, olsa olsa K5'in çeperine
dokunuyor ve hakemli değil (arXiv preprint). Listelenmedi.

**K3'ün konumlandırma şartı `scoop_check.md`'deki hâliyle geçerli:** mesafe
sınırlamaya atıf verilip fark yazılmadan sunulursa hâlâ reddedilir. Bu tazeleme
o şartı değiştirmedi.

---

## 3. HTOTP (Ding & Wang, TIFS 2025) ileri atıfları

Toplam atıf sayısı hâlâ çok küçük: OpenAlex 6, Semantic Scholar 5 (birleşik 7
benzersiz). **Pencerede (2026-07-01 sonrası) yalnız 2 tanesi var:**

| Atıf veren | Tarih | Bizim alanımıza giriyor mu? |
|---|---|---|
| Ahvanooey, Zhao & Mazurczyk, *A Novel Typeless Multifactor Authentication Scheme to Prevent APTs*, **ACM TOSEM**, doi:10.1145/3832318 | 2026-07-21 | **EVET, sınırlı.** Kullanıcının gizli PIN+parolayı *yazmadan* rastgele listelerden kombinasyon seçtiği şema — leakage-resilient giriş ailesi (Yan et al., ZeTA ile aynı raf). K1'in "kısmi kimlik bilgisi + OTP kompozisyonu" ekseninin 2026 rakibi. Ama ölçüm değil şema önerisi; ne issuance muhasebesi (K2) ne teslim gecikmesi (K3) var. |
| *Quantum-Safe Web Service Architecture Using Time-Based One-Time Passwords*, arXiv 2608.16961 | 2026-08-17 | **HAYIR.** PQC mimari önerisi, hakemsiz preprint. Listelenmedi. |

### Önceki taramanın kaçırdığı bir kayıt (yeni değil, MISS)
**Ding, Duan & Wang, *HP-OTP: One-Time Password Scheme Based on Hardened
Password*, IEEE TDSC, 2026-03, doi:10.1109/tdsc.2025.3641892** (Crossref ile
doğrulandı). HTOTP ile **aynı grubun** takip makalesi, Q1 dergide, ve
`literature.csv`'de yok. Tarihi (2026-03) pencerenin dışında — yani bu tazelemenin
bulgusu değil, **6 Ağustos taramasının atladığı bir kayıt**. HTOTP karşılaştırma
tablosuna HP-OTP olmadan girilirse hakem ikisini birden getirir. Yine de aşağıya
must_cite olarak eklendi, çünkü paket şu an bunu içermiyor.

---

## 4. K1–K6'ya dokunan diğer yeni kayıtlar

USENIX Security '26 (376 başlık) ve SOUPS 2026 (38 başlık) tam programları
tarandı. Dokunma testini geçen 3 kayıt:

- **Jannett et al., USENIX Sec '26** — 872 passkey sitesinin ölçümü, 103 sitede
  saldırı testi, 53'ü en az bir yüksek-CVSS saldırıya açık; **Distinguished
  Paper**. `gaps.md` §4'ün 2026 hâli: "passkey'e geçildi, OTP'ye yama gereksiz"
  itirazının doğrudan cevabı. Ulqinaku/Catalano/Matzen üçlüsünün yerine geçmez,
  onların üstüne biner.
- **Krause et al., SOUPS 2026** — 111 sitenin parola *güncelleme* sürecinin ilk
  sistematik analizi. **K5'in dağıtım-tarafı ampirik zemini**: rotasyonun sahada
  ne kadar uygulanabilir olduğu. `gaps.md` §5 ailesinin (Zhang 2010, Chiasson
  2015, Habib 2018) 2026 devamı.
- **Ahvanooey et al., ACM TOSEM 2026** — yukarıda; K1'in aile içi 2026 rakibi.

Dokunma testini **geçemediği için listelenmeyenler** (örnek): Ramat et al.
(SOUPS '26, passkey UX tutarlılığı — Lyastani NDSS 2023 zaten pakette, delta
kullanılabilirlik tarafında), Czybik et al. (USENIX '26, LLM ile kişiselleştirilmiş
phishing — tehdit modeli çeperi ama AiTM değil), Daffalla et al. (USENIX '26,
adversarial passkey), C&S/JISA/IJIS'in 2026-07/08 sayılarındaki tüm kimlik
doğrulama makaleleri (hepsi IoT/PUF/blockchain hafif protokol tasarımı).

---

## 5. must_cite eklenecek yeni kayıtlar (literature.csv formatı)

Dört satır (üç gerçekten yeni + bir MISS düzeltmesi). `family` alanı mevcut
şemayla uyumlu (C = OTP sertleştirme, E = FIDO2/passkey, L = rotasyon/expiration).

```csv
C,"Zixuan Ding and Qi Duan and Ding Wang. ""HP-OTP: One-Time Password Scheme Based on Hardened Password"". IEEE Transactions on Dependable and Secure Computing, 2026. doi:10.1109/tdsc.2025.3641892",2026,IEEE Transactions on Dependable and Secure Computing,HTOTP ekibinin takip makalesi: sertlestirilmis parola tabanli OTP semasi ile yakalanan OTP'nin kullanilabilirligini kirmayi hedefliyor.,K1;K2,yes,Dogrudan rakip ailenin en yeni halkasi ve HTOTP ile ayni grup; karsilastirma tablosuna HTOTP tek basina konursa hakem bunu getirir. NOT: 2026-03 tarihli - 6 Agustos taramasinin kacirdigi kayit.
C,"Milad Taleby Ahvanooey and Jun Zhao and Wojciech Mazurczyk. ""A Novel Typeless Multifactor Authentication Scheme to Prevent Advanced Persistent Threats"". ACM Transactions on Software Engineering and Methodology, 2026. doi:10.1145/3832318",2026,ACM Transactions on Software Engineering and Methodology,Kullanicinin gizli PIN ve parolayi yazmadan rastgelelestirilmis listelerden tek-kullanimlik kombinasyon sectigi Web3U2D semasi; leakage-resilient giris ailesinin 2026 halkasi ve HTOTP'ye atif veriyor.,K1,yes,Kismi kimlik bilgisi + tek-kullanimlik kompozisyonunun 2026'daki Q1 rakibi; K1'in delta cumlesi bu semaya karsi da yazilmali. Issuance muhasebesi (K2) veya teslim gecikmesi (K3) ile ilgisi yok.
E,"Louis Jannett and Andreas Mayer and Maximilian Westers and Vladislav Mladenov and Christian Mainka and Joerg Schwenk. ""The State of Passkeys: Studying the Adoption and Security of Passkeys on the Web"". USENIX Security Symposium, 2026. [FLAG-DOI-YOK (USENIX; venue+yil+yazarlar usenix.org resmi sayfasindan dogrulandi; Distinguished Paper Award)]",2026,USENIX Security Symposium,872 passkey-etkin sitenin olcumu ve 103 sitede 15 saldiri tipiyle test; 53 site en az bir yuksek-CVSS saldiriya acik ve bazilari hesap kilitlemeye yol aciyor.,K1;K2,yes,"Passkey geldi OTP altyapisina yama gereksiz itirazinin en guncel ve en guclu cevabi; gaps.md S4 ailesinin 2026 hali. Ulqinaku ve Catalano'nun yerine gecmez, ustune biner."
L,"Alexander Krause and Jacques Suray and Lea Schmueser and Marten Oltrogge and Oliver Wiese and Maximilian Golla and Sascha Fahl. ""An Analysis of the Security, Usability, and Automation Capabilities of Password Update Processes on Top-Ranked Websites"". SOUPS, 2026. [FLAG-DOI-YOK (USENIX; venue+yil+yazarlar usenix.org resmi sayfasindan dogrulandi, ISBN 978-1-939133-59-5)]",2026,SOUPS,Ust siralamadaki 111 sitenin parola guncelleme surecinin ilk sistematik analizi: surecler tutarsiz ve otomasyona direncli.,K5,yes,K5'in dagitim-tarafi ampirik zemini; rotasyonun sahada uygulanabilirligini olcen en yeni calisma ve gaps.md S5 ailesinin (Zhang 2010 Chiasson 2015 Habib 2018) 2026 devami.
```

---

## 6. Sınırlamalar (dürüstlük için)

- **TIFS indeksleme gecikmesi.** OpenAlex'te TIFS'in 2026-07-01 sonrası **hiç**
  kaydı yok (count = 0) — bu bir bulgu değil, indeks boşluğu. TIFS early-access
  makaleleri bu taramada görünmemiş olabilir. Semantic Scholar üzerinden kısmi
  telafi yapıldı (TIFS 2026 kayıtları döndü) ama tam değil.
- **Semantic Scholar HTTP 429.** Anahtar kelime sorgularının çoğu rate-limit ile
  reddedildi; yalnız bir kısmı tamamlandı. Bu sorguların OpenAlex + arXiv
  karşılıkları koştu, ama S2'nin bağımsız kapsaması eksik kaldı.
- **CCS 2026 (Ekim), ESORICS 2026 (Eylül), ACSAC 2026 (Aralık) henüz olmadı.**
  Kabul listeleri yayınlanırsa K2/K3 için tekrar bakılmalı; bugün itibarıyla
  bakılacak bir şey yok. FC 2026 (Mart/Nisan) pencerenin öncesinde, zaten
  taranmıştı.
- **USENIX Sec '26 cycle 2** ayrı bir kabul listesi sayfası olarak yayında değil;
  tarama tam teknik program (376 başlık) üzerinden yapıldı ve kapsamın tam
  olduğu varsayıldı.
- Bu yine bir **kanıt-yokluğu** taramasıdır. "Yeni bir şey yok" = aradığım
  yerlerde bulamadım.

---

## Özet

| Soru | Cevap |
|---|---|
| K2 verdict değişti mi? | **Hayır.** PARTIALLY COVERED. Bond et al.'ın pencerede sıfır yeni ileri atıfı var. |
| K3 verdict değişti mi? | **Hayır.** PARTIALLY COVERED. Teslim gecikmesi / tazelik penceresi ekseninde pencerede hiçbir kayıt yok. |
| HTOTP ileri atıfları alanımıza giriyor mu? | Pencerede 2 atıf; **1 tanesi** (ACM TOSEM 2026) K1'e sınırlı biçimde dokunuyor. K2/K3'e dokunan yok. |
| Yeni must_cite | **4** (3'ü gerçekten yeni: TOSEM 2026, USENIX Sec '26, SOUPS '26; 1'i önceki taramanın kaçırdığı TDSC 2026 HP-OTP). |

**3,5 haftada iki taşıyıcı iddianın scoop riski artmadı.** Bulunan dört kayıt
scoop değil, ilgili-çalışma tazelemesi. Tek gerçek uyarı HP-OTP'dir ve o da yeni
bir çalışma değil, önceki taramanın gözünden kaçmış bir rakiptir.
