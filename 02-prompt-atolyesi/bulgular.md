# Proje 2: Prompt Mühendisliği Atölyesi — Bulgular ve Proje Dokümantasyonu

Bu proje, aynı sınıflandırma görevini farklı stratejilerle yazılmış dört prompt üzerinden çalıştırarak hangisinin **neden** daha iyi (veya daha kötü) performans gösterdiğini tahmin etmek yerine ölçerek incelemek için hazırlanmıştır.

---

## 1. Seçilen Görev ve 10 Örneklik Test Seti

- **Görev:** Müşteri destek e-postalarının tonunu ve önceliğini 4 sınıfa ayırma (`Olumlu`, `Nötr`, `Şikayet`, `Acil`).
- **Veri Seti:** [`dataset.csv`](./dataset.csv) — her kategoriden dengeli örnekler ve zorlayıcı sınır durumları (ironik eleştiri, kibar üsluplu acil durum, öneri içeren övgü) barındıran 10 Türkçe müşteri e-postası.
- **Test Edilen Model:** Yerel Ollama üzerinde `qwen2.5:3b` (`temperature=0.0`, `seed=42`).

| ID | Doğru Etiket | Senaryo / Zorluk Notu |
|---|---|---|
| `E01` | `Olumlu` | Destek ekibine açık memnuniyet ve teşekkür |
| `E02` | `Nötr` | Rutin kurumsal fatura PDF talebi |
| `E03` | `Şikayet` | 9 günlük kargo gecikmesine bağlı hayal kırıklığı |
| `E04` | `Acil` | Karttan art arda 3 kez 4.200 TL çekilmesi (devam eden maddi kayıp) |
| `E05` | `Şikayet` | *"Harika bir güncelleme..."* şeklinde ironik/alaycı şikayet |
| `E06` | `Acil` | Kibar dilde yazılmış ancak 25 dakika sonraki yönetim kurulu sunumu öncesi hesap kilitlenmesi |
| `E07` | `Nötr` | Paket yükseltme ve yıllık fiyat farkı hakkında bilgi sorusu |
| `E08` | `Olumlu` | Yeni özelliklere övgü + küçük gelecek önerisi |
| `E09` | `Şikayet` | İki haftadır biletlere dönüş alınamaması ve abonelik yenilememe uyarısı |
| `E10` | `Acil` | Tanımadık şehirden giriş uyarısı ve şifreyle erişememe (hesap ele geçirilme şüphesi) |

---

## 2. Denenen 4 Prompt (Her Adımda Tek Değişiklik)

Hangi değişikliğin sonuca etki ettiğini izole edebilmek için her prompt bir öncekinin üzerine **yalnızca tek bir değişken** eklenerek oluşturuldu:

| Adım | Dosya | Strateji | Önceki Adıma Göre Yapılan Tek Değişiklik |
|---|---|---|---|
| 1 | [`prompts/01_kisa.txt`](./prompts/01_kisa.txt) | Kısa (Zero-shot) | Başlangıç — yalın tek cümlelik görev talimatı |
| 2 | [`prompts/02_ayrintili.txt`](./prompts/02_ayrintili.txt) | Ayrıntılı (Zero-shot) | 4 kategori tanımı ve sınır/öncelik kuralları eklendi |
| 3 | [`prompts/03_few_shot.txt`](./prompts/03_few_shot.txt) | Örnekli (Few-shot) | Veri seti dışından 4 etiketli örnek (her sınıftan 1 adet) eklendi |
| 4 | [`prompts/04_formatli.txt`](./prompts/04_formatli.txt) | Çıktı Formatı Belirlenmiş | Katı JSON çıktı şeması (`{"ton": "...", "gerekce": "..."}`) eklendi |

---

## 3. Ölçüm Sonuçları

Tüm ham çıktılar [`detayli_sonuclar.csv`](./detayli_sonuclar.csv), özet karşılaştırma tablosu ise [`sonuclar.csv`](./sonuclar.csv) dosyasında yer almaktadır.

### Genel Karşılaştırma Tablosu (`ollama/qwen2.5:3b`, `temperature=0.0`)

| Prompt | Yapılan Tek Değişiklik | Doğru Sayısı | Doğruluk (%) | Format Uyumu | Ort. Süre (sn) | Hatalı Örnekler |
|---|---|---:|---:|---:|---:|---|
| **Prompt 1: Kısa (Zero-shot)** | Başlangıç — yalın talimat | **9 / 10** | **%90.0** | 0 / 10 | 4.54 | `E03` |
| **Prompt 2: Ayrıntılı (Zero-shot)** | + Kategori tanımları ve kurallar | **8 / 10** | **%80.0** | 0 / 10 | 3.70 | `E04`, `E05` |
| **Prompt 3: Örnekli (Few-shot)** | + 4 etiketli örnek | **7 / 10** | **%70.0** | 0 / 10 | 4.19 | `E04`, `E05`, `E10` |
| **Prompt 4: Çıktı Formatlı (JSON)** | + Katı JSON şeması | **7 / 10** | **%70.0** | **10 / 10** | **3.07** | `E04`, `E05`, `E10` |

### Örnek Bazlı Tahmin Matrisi

| Prompt | E01 (Olumlu) | E02 (Nötr) | E03 (Şikayet) | E04 (Acil) | E05 (Şikayet) | E06 (Acil) | E07 (Nötr) | E08 (Olumlu) | E09 (Şikayet) | E10 (Acil) |
|---|---|---|---|---|---|---|---|---|---|---|
| **Prompt 1** | Olumlu ✓ | Nötr ✓ | Acil ✗ | Acil ✓ | Şikayet ✓ | Acil ✓ | Nötr ✓ | Olumlu ✓ | Şikayet ✓ | Acil ✓ |
| **Prompt 2** | Olumlu ✓ | Nötr ✓ | Şikayet ✓ | Şikayet ✗ | Olumlu ✗ | Acil ✓ | Nötr ✓ | Olumlu ✓ | Şikayet ✓ | Acil ✓ |
| **Prompt 3** | Olumlu ✓ | Nötr ✓ | Şikayet ✓ | Şikayet ✗ | Nötr ✗ | Acil ✓ | Nötr ✓ | Olumlu ✓ | Şikayet ✓ | Şikayet ✗ |
| **Prompt 4** | Olumlu ✓ | Nötr ✓ | Şikayet ✓ | Şikayet ✗ | Olumlu ✗ | Acil ✓ | Nötr ✓ | Olumlu ✓ | Şikayet ✓ | Şikayet ✗ |

---

## 4. Neden Böyle Oldu? (5 Cümlelik Değerlendirme)

Yerel `qwen2.5:3b` modeli üzerinde yaptığımız kontrollü deneyde en yüksek sınıflandırma doğruluğunu beklenenin aksine en yalın talimat olan Prompt 1 (**9/10**) verirken, kural metni ve örnekler eklendikçe doğruluk Prompt 2'de **8/10**'a, Prompt 3 ve Prompt 4'te ise **7/10**'a geriledi. Ham çıktıları incelediğimizde küçük (3B) bir modelde promptun uzamasının dikkat dağınıklığı ve kopyalama eğilimi yarattığını gördük; örneğin Prompt 4'te model, kredi kartı çifte çekimi (`E04`) için gerekçe yazarken few-shot örneğindeki *"alaycı bir dille tekrarlayan"* ifadesini kelimesi kelimesine kopyalayıp etiketi yanlışlıkla `Şikayet` seçti. Benzer şekilde `E10` (hesap ele geçirilme şüphesi) örneğinde model gerekçe kısmında *"acil müdahale gerektiren bir durum"* yazdığı halde, önce etiketi ürettiği için `Şikayet` sınıfına takılı kaldı ve bu da prompttaki çıktı sırasının ve örnek dengesinin sonucu ne kadar etkilediğini gösterdi. Buna karşılık Prompt 1, 2 ve 3'ün tamamında model serbest metinle uzun açıklamalar ürettiği için makine tarafından doğrudan okunabilir format uyumu **0/10** kalırken, yalnızca katı JSON şeması eklediğimiz Prompt 4'te format uyumu **10/10 (%100)** seviyesine sıçradı ve ortalama yanıt süresi 4.54 saniyeden 3.07 saniyeye düştü. Özetle bu deney, *"daha uzun prompt her zaman daha iyidir"* varsayımının küçük modellerde geçerli olmadığını, pratik bir üretim sisteminde doğruluk ve format uyumu arasındaki dengeyi tahminle değil ancak ölçerek (örneğin bir sonraki adımda kısa talimat + katı JSON kombinasyonunu deneyerek) bulabileceğimizi net biçimde kanıtladı.

---

## 5. Bonus Deney: Temperature (Rastgelelik) Tekrar Testi

Aynı prompt (`04_formatli`) `seed` sabitlenmeden iki kez üst üste çalıştırılarak `temperature=0.0` ve `temperature=0.9` ayarlarının tutarlılık üzerindeki etkisi ölçüldü (detaylar: [`temperature_testi.csv`](./temperature_testi.csv)):

| Ayar | Etiket Tutarlılığı (2 Koşu) | Birebir Metin Tutarlılığı (2 Koşu) | Gözlem |
|---|---:|---:|---|
| `temperature = 0.0` | **10 / 10 (%100)** | **7 / 10 (%70)** | Tüm etiketler iki koşuda da aynı kaldı; 3 örnekte yalnızca serbest metin olan `gerekce` cümlesinde ufak ifade farkları oluştu. |
| `temperature = 0.9` | **10 / 10 (%100)** | **0 / 10 (%0)** | Hiçbir örnekte birebir aynı çıktı gelmedi; `E07` paket yükseltme sorusunda model metinde hiç geçmeyen *"rutin fatura ve sipariş bilgisi"* ifadesini uydurarak halüsinasyon üretti. |

Bu sonuç, yüksek `temperature` değerinin yaratıcılık/çeşitlilik sağlarken sınıflandırma ve bilgi çıkarma gibi doğruluk odaklı görevlerde tutarlılığı bozup halüsinasyon riskini artırdığını somut olarak gösterdi.

---

## 6. Sohbet Soruları (Proje Sonu Değerlendirme)

1. **Few-shot örnekler neden bazen sonucu iyileştirir?**
   Few-shot örnekler, soyut kurallarla anlatması zor olan karar sınırlarını ve istenen çıktı biçimini modele somut kalıplarla gösterir; bu sayede özellikle belirsiz görevlerde veya özel etiket şemalarında modelin beklentiyi hızlıca yakalamasını sağlar. Ancak bizim 3B model deneyimizde de görüldüğü gibi her zaman iyileştirmez: örnek sayısı ve uzunluğu arttığında küçük modeller örneklerdeki cümlelere aşırı odaklanabilir (anchoring / kopyalama yanlılığı) veya asıl girdiden kopabilir.

2. **Neden aynı anda tek değişiklik yapıyoruz?**
   Aynı anda hem kuralları hem örnekleri hem de çıktı formatını değiştirirsek doğruluk arttığında (veya düştüğünde) hangi değişikliğin işe yarayıp hangisinin zarar verdiğini ayırt edemeyiz. Örneğin biz her adımda tek değişiklik yaptığımız için, doğruluğu düşüren unsurun uzun kural/örnek bağlamı olduğunu, format uyumunu %0'dan %100'e çıkaran unsurun ise yalnızca JSON şeması olduğunu net biçimde izole edebildik.

3. **10 örnek bir sonuç için yeterli mi, neden?**
   10 örnek, hızlı prototipleme, belirgin prompt hatalarını (örneğin format bozukluğu, bariz halüsinasyon veya kopyalama yanlılığı) yakalama ve hipotez geliştirme için iyi bir başlangıçtır; ancak istatistiksel olarak kesin karar vermek için yeterli değildir. Tek bir örneğin değişmesi skoru %10 oynattığı için üretim öncesi en az 50–100+ dengeli ve gerçek dünya dağılımını temsil eden örnekle doğrulama yapmak gerekir.

---

## 7. Kurulum ve Çalıştırma (Genel README)

### Proje Yapısı

```text
02-prompt-atolyesi/
├── prompts/
│   ├── 01_kisa.txt          # Prompt 1: Kısa (Zero-shot)
│   ├── 02_ayrintili.txt     # Prompt 2: Ayrıntılı kategori tanımları
│   ├── 03_few_shot.txt      # Prompt 3: 4 etiketli few-shot örneği
│   └── 04_formatli.txt      # Prompt 4: Katı JSON çıktı şeması
├── dataset.csv              # 10 örneklik Türkçe e-posta test seti
├── run_experiment.py        # Otomatik deney, ayrıştırma ve ölçüm scripti
├── sonuclar.csv             # 4 promptun özet karşılaştırma tablosu
├── detayli_sonuclar.csv     # 40 koşunun ham çıktıları ve değerlendirmeleri
├── temperature_testi.csv    # Bonus temperature=0.0 vs 0.9 tekrar testi
├── bulgular.md              # Bu doküman (5 cümlelik yorum + genel README)
├── requirements.txt         # Python bağımlılıkları
└── .env.example             # Örnek ortam değişkenleri şablonu
```

### Kurulum

```bash
cd 02-prompt-atolyesi
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### Ortam Değişkenleri (`.env`)

Varsayılan olarak yerel **Ollama** (`qwen2.5:3b`) ile API anahtarı gerekmeden çalışır. Farklı bir sağlayıcı (OpenAI, Groq veya Gemini) kullanmak isterseniz `.env.example` dosyasını `.env` olarak kopyalayıp ilgili anahtarı ekleyin:

```bash
copy .env.example .env
```

> `.env` dosyası `.gitignore` içinde tanımlıdır; API anahtarları asla depoya gönderilmez.

### Deneyleri Çalıştırma

```bash
# Tek bir promptu test etmek için:
python run_experiment.py --prompt 01_kisa

# Tüm 4 promptu sırayla çalıştırıp sonuclar.csv dosyasını üretmek için:
python run_experiment.py --all

# Bonus: Temperature (0.0 vs 0.9) tekrarlanabilirlik testini çalıştırmak için:
python run_experiment.py --temp-test --prompt 04_formatli

# Farklı bir model veya sağlayıcı ile denemek için:
python run_experiment.py --all --provider ollama --model qwen2.5:3b
```
