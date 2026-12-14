# Proje 3: Ders Notu Özetleyici (`03-metin-araci`)

> **Kullanıcı tanımı:** Bu araç, sınavlara hazırlanan üniversite öğrencileri için dağınık ders notlarını ana kavramlar, madde işaretli özet ve örnek çalışma sorularına dönüştürür.

Python standart kütüphanesi (`argparse`, `pathlib`, `urllib.request`, `json`) ve yerel [Ollama](https://ollama.com/) modeliyle çalışır; API anahtarı gerektirmez ve tüm dosya okuma-yazma işlemleri Türkçe karakterlerin (`ç, ğ, ı, İ, ö, ş, ü`) bozulmaması için **UTF-8** kodlamasıyla yapılır.

---

## Nasıl kullanılır?

### 1. Gereksinimler

- [Python 3.10 veya üzeri](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/download) (açık durumda olmalı; kapalıysa ayrı bir terminalde `ollama serve` çalıştırın)

Ek bir Python paketi kurulumu gerekmez. Önerilen yerel modeli indirin:

```powershell
ollama pull qwen2.5-coder:7b
```

> Daha düşük bellekli bilgisayarlarda `ollama pull qwen2.5:3b` indirip `-m qwen2.5:3b` parametresiyle çalıştırabilirsiniz. İsteğe bağlı olarak `.env.example` dosyasını `.env` adıyla kopyalayıp varsayılan model veya sunucu adresini değiştirebilirsiniz.

### 2. Komut Satırından Çalıştırma

`03-metin-araci` klasörüne geçin ve özetlemek istediğiniz ders notu dosyasını verin:

**Windows (PowerShell):**

```powershell
# Özeti doğrudan terminale yazdır
py arac.py ornekler/01_veri_yapilari_girdi.txt

# Özeti UTF-8 Markdown dosyasına kaydet
py arac.py ornekler/01_veri_yapilari_girdi.txt -o ozet.md

# Farklı temperature veya model ile çalıştır
py arac.py ornekler/04_olasilik_bayes_girdi.txt -t 0.5 -m qwen2.5:3b

# Çok uzun bir ders notunu otomatik parçalayarak özetle
py arac.py ornekler/06_uzun_ders_notu_girdi.txt -o ornekler/06_uzun_ders_notu_cikti.md
```

**macOS / Linux:**

```bash
python3 arac.py ornekler/01_veri_yapilari_girdi.txt -o ozet.md
```

### 3. CLI Parametreleri

| Parametre | Açıklama | Varsayılan |
| --- | --- | --- |
| `dosya` | Özetlenecek UTF-8 ders notu dosyasının yolu | _(zorunlu)_ |
| `-o`, `--cikti` | Çıktının kaydedileceği dosya yolu (verilmezse `stdout`) | `None` |
| `-t`, `--temperature` | Yaratıcılık / tutarlılık dengesi (`0.0` – `2.0`) | `0.0` |
| `-m`, `--model` | Kullanılacak Ollama modeli | `qwen2.5-coder:7b` |
| `--base-url` | Ollama sunucu adresi | `http://127.0.0.1:11434` |
| `--parca-boyutu` | Uzun metinlerin bölüneceği azami karakter sayısı | `3000` |
| `--timeout` | Model yanıtı için zaman aşımı (saniye) | `120` |

---

## Örnek Çıktılar

Aşağıda aracın `qwen2.5-coder:7b` ve `temperature=0.0` ile ürettiği iki gerçek örnek çıktı yer almaktadır. Tüm 6 örnek girdi ve çıktı dosyası [`ornekler/`](ornekler/) klasöründedir.

### Örnek 1: Veri Yapıları (Yığın, Kuyruk ve Bağlı Liste)

- **Komut:** `py arac.py ornekler/01_veri_yapilari_girdi.txt -o ornekler/01_veri_yapilari_cikti.md`
- **Girdi:** [`ornekler/01_veri_yapilari_girdi.txt`](ornekler/01_veri_yapilari_girdi.txt)

```markdown
## Ana Fikir
Doğrusal veri yapıları yığın, kuyruk ve bağlı liste arasındaki temel farkları ve gerçek kullanım alanlarını açıklar.

## Anahtar Kavramlar
- **Yığın (Stack):** LIFO mantığıyla çalışır, push (ekle), pop (çıkar), peek/top (en üsttekine bak) işlemlerini içerir.
- **Kuyruk (Queue):** FIFO mantığıyla çalışır, enqueue (arkadan ekle), dequeue (önden çıkar) işlemlerini içerir.
- **Bağlı Liste (Linked List):** Düğüm (node) yapılarından oluşur, her düğümde veri ve sonraki düğümün adresi bulunur.

## Özet Maddeleri
- Yığın, kuyruk ve bağlı liste, veri depolama ve erişim için farklı yöntemler sunar.
- Yığın, LIFO mantığıyla veri eklemek ve çıkarmak için kullanılır, genellikle fonksiyon çağrı yığını veya tarayıcı geri tuşu gibi yerlerde kullanılır.
- Kuyruk, FIFO mantığıyla veri eklemek ve çıkarmak için kullanılır, yazıcı kuyruğu veya işletim sistemi işlem zamanlama gibi yerlerde kullanılır.
- Bağlı liste, düğümlerden oluşan dinamik yapıdır, bellekte ardışık durmak zorunda değil ve boyutu dinamik olarak büyüyüp küçülebilir.

## Kendini Test Et
1. **Soru:** Yığın ve kuyruk arasındaki temel fark nedir?
   - **Cevap:** Yığın LIFO (Son Giren İlk Çıkar) mantığıyla çalışırken, kuyruk FIFO (İlk Giren İlk Çıkar) mantığıyla çalışır.

2. **Soru:** Bağlı listede düğümün yapısı nedir?
   - **Cevap:** Bağlı listede her düğümde veri (data) ve sonraki düğümün adresi (next pointer) bulunur.

3. **Soru:** Bağlı listede başa ekleme/silme işlemi ne kadar sürer?
   - **Cevap:** Bağlı listede başa ekleme/silme işlemi O(1) sürer.
```

### Örnek 2: Olasılık ve İstatistik (Koşullu Olasılık ve Bayes Teoremi)

- **Komut:** `py arac.py ornekler/04_olasilik_bayes_girdi.txt -o ornekler/04_olasilik_bayes_cikti.md`
- **Girdi:** [`ornekler/04_olasilik_bayes_girdi.txt`](ornekler/04_olasilik_bayes_girdi.txt)

```markdown
## Ana Fikir
Olasılık ve İstatistik'de koşullu olasılık ve Bayes teoremi, olayların olasılıklarını hesaplamak ve güncellemek için kullanılan kavramlardır.

## Anahtar Kavramlar
- **Koşullu Olasılık (P(A|B)):** B olayının gerçekleştiği bilindiğinde A olayının gerçekleşme olasılığıdır.
- **Bayes Teoremi:** Bir hipotezin (A) güncellenmiş olasılığını gözlenen bir kanıttan (B) yola çıkarak hesaplar.
- **Önsel Olasılık (P(A)):** Kanıt gelmeden önceki başlangıç inancıdır.
- **Olabilirlik (P(B|A)):** A doğruyken kanıt B'yi görme olasılığıdır.
- **Sonsal Olasılık (P(A|B)):** Kanıtı gördükten sonra güncellenen olasılıktır.

## Özet Maddeleri
- Koşullu olasılık, B olayının gerçekleştiği bilindiğinde A olayının gerçekleşme olasılığını hesaplar.
- Bayes teoremi, gözlenen bir kanıttan bir hipotezin güncellenmiş olasılığını hesaplar.
- Önsel olasılık, kanıt gelmeden önceki başlangıç inancıdır.
- Olabilirlik, A doğruyken kanıt B'yi görme olasılığıdır.
- Sonsal olasılık, kanıtı gördükten sonra güncellenen olasılıktır.
- Klasik tıbbi test örneği, taban oranına bağlı olarak pozitif sonuçların yanlış pozitif olduğunu gösterir.

## Kendini Test Et
1. **Soru:** Koşullu olasılık P(A|B) nasıl hesaplanır?
   - **Cevap:** P(A|B) = P(A ∩ B) / P(B), burada P(B) > 0 olmalıdır.
2. **Soru:** Bayes teoremi hangi formüle dayanır?
   - **Cevap:** P(A|B) = [ P(B|A) * P(A) ] / P(B)
3. **Soru:** Klasik tıbbi test örneğinde, pozitif sonuçun yanlış pozitif olduğunu neden gösterir?
   - **Cevap:** Pozitif sonuçun yanlış pozitif olduğunu gösterir çünkü hastalık çok nadir olduğu için taban oranına bağlı olarak olasılık düşük olur.
```

### Tüm Örnek Dosyalar (`ornekler/`)

| Konu | Girdi | Çıktı | Not |
| --- | --- | --- | --- |
| Veri Yapıları | [`01_veri_yapilari_girdi.txt`](ornekler/01_veri_yapilari_girdi.txt) | [`01_veri_yapilari_cikti.md`](ornekler/01_veri_yapilari_cikti.md) | Tek parça |
| Bilgisayar Mimarisi | [`02_bilgisayar_mimarisi_girdi.txt`](ornekler/02_bilgisayar_mimarisi_girdi.txt) | [`02_bilgisayar_mimarisi_cikti.md`](ornekler/02_bilgisayar_mimarisi_cikti.md) | Tek parça |
| Veri Tabanı & İndeksler | [`03_veritabani_normalizasyon_girdi.txt`](ornekler/03_veritabani_normalizasyon_girdi.txt) | [`03_veritabani_normalizasyon_cikti.md`](ornekler/03_veritabani_normalizasyon_cikti.md) | Tek parça |
| Olasılık & Bayes | [`04_olasilik_bayes_girdi.txt`](ornekler/04_olasilik_bayes_girdi.txt) | [`04_olasilik_bayes_cikti.md`](ornekler/04_olasilik_bayes_cikti.md) | Tek parça |
| Nesneye Yönelik Programlama | [`05_nyp_ilkeleri_girdi.txt`](ornekler/05_nyp_ilkeleri_girdi.txt) | [`05_nyp_ilkeleri_cikti.md`](ornekler/05_nyp_ilkeleri_cikti.md) | Tek parça |
| İşletim Sistemleri (Uzun Not) | [`06_uzun_ders_notu_girdi.txt`](ornekler/06_uzun_ders_notu_girdi.txt) | [`06_uzun_ders_notu_cikti.md`](ornekler/06_uzun_ders_notu_cikti.md) | 6.167 karakter → 3 parça + birleştirme |

---

## Temperature Deneyi ve Prompt İyileştirme

- **Temperature deneyi (`0.0`, `0.5`, `1.0`):** Aynı ders notu (`01_veri_yapilari_girdi.txt`) üç değerle çalıştırıldı. `temperature=0.0` deterministik, kurallara bağlı ve metne en sadık çıktıyı üretti; `0.5` değerinde bağlı listeye ait `O(n)` erişim bilgisi kuyruk sorusuna kaydı; `1.0` değerinde ise ders içi sohbet ifadeleri geri geldi ve dilbilgisi bozulmaları görüldü. Bu nedenle ders notu özeti için varsayılan değer **`0.0`** seçildi (yaratıcı yazım ve beyin fırtınası için `0.7`–`1.0` daha uygundur). Ayrıntılı çıktılar [`deneyler/temperature_deneyi.md`](deneyler/temperature_deneyi.md) dosyasında, tekrar betiği [`deneyler/temperature_deneyi.py`](deneyler/temperature_deneyi.py) dosyasındadır.
- **5 gerçek metinle prompt iyileştirme:** Prompt `v1` aşamasından başlayarak 5 farklı ders notu üzerinde tek tek test edilip `v5` nihai sürümüne getirildi. Tüm iterasyon gözlemleri [`deneyler/prompt_iyilestirme.md`](deneyler/prompt_iyilestirme.md) günlüğünde yer alır.

---

## Kenar Durumları ve Testler

Araç yalnızca ideal girdiler için değil, gerçek kullanımda karşılaşılan kenar durumları için de korumalar içerir:

- **Boş veya yalnızca boşluk içeren dosya:** Model API'sine boşa istek atmadan kullanıcıya net bir hata mesajı yazar ve `1` çıkış koduyla sonlanır.
- **Çok uzun metinler:** Girdi `--parca-boyutu` sınırını (varsayılan 3.000 karakter) aştığında paragraf sınırlarına saygılı biçimde örtüşmeli parçalara bölünür, her parça ayrı özetlenir ve sonunda tek bir bütüncül çalışma özetinde birleştirilir.
- **UTF-8 dışı kodlama / eksik dosya / bağlantı hatası:** Anlaşılır Türkçe yönlendirme mesajları üretir (`ollama serve`, `ollama pull <model>`).

Birim testlerini Ollama gerektirmeden çalıştırmak için:

```powershell
py -m unittest discover -s tests -v
```

---

## Ne öğrendim?

Tek bir kullanıcı profilini net bir cümleyle tanımlamak, aracın girdi biçimini, çıktı şablonunu ve kapsam sınırlarını baştan doğru çizmemi sağladı. Arayüzden önce `argparse` ile komut satırı aracı kurmak, UTF-8 dosya okuma-yazma akışını ve otomatik testleri çok daha hızlı doğrulamama yardımcı oldu. Aynı ders notunu 0, 0.5 ve 1 temperature değerleriyle denediğimde sıcaklık yükseldikçe yaratıcılığın arttığını, ancak özetleme gibi kaynak sadakati isteyen işlerde düşük sıcaklığın (0.0) belirgin biçimde daha güvenilir olduğunu gördüm. Beş farklı ders notu üzerinde promptu her çıktıdan sonra adım adım iyileştirmek, küçük yerel modellerin uzun yasak listelerinden ziyade net bölüm sınırları ve tek bir biçim örneğiyle çok daha tutarlı çalıştığını gösterdi. Boş dosya doğrulaması ve uzun metinleri paragraf sınırlarından parçalayıp birleştirme adımlarını eklemek, küçük bir betiği gerçek hayatta güvenle kullanılabilecek bir araca dönüştürdü.
