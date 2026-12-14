# Temperature Deneyi (`0.0` vs `0.5` vs `1.0`)

Bu deneyde aynı ders notu (`ornekler/01_veri_yapilari_girdi.txt`), aynı prompt ve aynı model (`qwen2.5-coder:7b`) kullanılarak üç farklı `temperature` değeriyle çalıştırıldı. Deneyi tekrar çalıştırmak için:

```powershell
py deneyler/temperature_deneyi.py
```

---

## Karşılaştırma Özeti

| Temperature | Tekrarlanabilirlik | Metne ve Kurallara Sadakat | Gözlenen Somut Fark | Uygun Kullanım Alanı |
| --- | --- | --- | --- | --- |
| **0.0** | En yüksek (deterministik) | En yüksek | Ders içi sohbet ifadelerini tamamen ayıkladı; 4 bölüm ve tüm soru-cevaplar doğrudan kaynak metne sadık kaldı. | Ders notu özeti, teknik doküman özetleme, veri çıkarımı |
| **0.5** | Orta | Orta-yüksek | Cümle çeşitliliği biraz arttı; ancak 3. soruda bağlı liste için verilen *"n. elemana ulaşmak O(n)"* bilgisini kuyruğa kaydırdı. | Genel amaçlı açıklama, yeniden yazım, yarı yaratıcı görevler |
| **1.0** | Düşük (her çalıştırmada değişir) | Düşük | Prompttaki sohbet ifadelerini ayıklama kuralını gevşetti (*"Hafta 4'te ... tanıttık"*), ayrıca *"herinin"* gibi dilbilgisi bozulmaları görüldü. | Yaratıcı yazım, beyin fırtınası, hikâye veya slogan üretimi |

## Neden Varsayılan Olarak `0.0` Seçildi?

Bir ders notu özetleyicisinin en kritik görevi, öğrencinin sınavda güvendiği teknik kavramları ve karmaşıklık değerlerini (`O(1)`, `O(n)` gibi) **bozmadan ve uydurmadan** aktarmaktır. Deneyde `temperature` yükseldikçe modelin daha düşük olasılıklı kelimeleri seçmeye başladığı görüldü: `0.5` değerinde bağlı listeye ait bir özellik kuyruk sorusuna karıştı, `1.0` değerinde ise hem sistem promptundaki üslup kuralı esnedi hem de Türkçe ek uyumları zayıfladı. Buna karşılık `0.0` değeri her çalıştırmada tutarlı, kurallara bağlı ve kaynak metne sadık özetler ürettiği için aracın varsayılan değeri olarak seçildi; farklı ifade seçenekleri denemek isteyen kullanıcılar için `-t / --temperature` parametresi açık bırakıldı.

---

## Gerçek Model Çıktıları

### 1) `temperature = 0.0` _(12.0 sn | 1533 karakter)_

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

---

### 2) `temperature = 0.5` _(13.0 sn | 1455 karakter)_

```markdown
## Ana Fikir
Doğrusal veri yapıları yığın (stack), kuyruk (queue) ve bağlı liste (linked list) arasındaki temel farkları ve kullanım alanlarını açıklar.

## Anahtar Kavramlar
- **Yığın (Stack):** LIFO mantığıyla çalışır; push (ekle), pop (çıkar), peek/top (en üsttekine bak) işlemlerini O(1) zamanda gerçekleştirir.
- **Kuyruk (Queue):** FIFO mantığıyla çalışır; enqueue (arkadan ekle), dequeue (önden çıkar) işlemlerini O(1) zamanda gerçekleştirir.
- **Bağlı Liste (Linked List):** Düğümlerden oluşur; her düğümde veri ve sonraki düğümün adresi bulunur; başa ekleme/silme O(1), ancak belirli bir indekse erişim O(n) sürer.

## Özet Maddeleri
- Yığın, kuyruk ve bağlı liste, doğrusal veri yapılarıdır ve farklı işlemlerle kullanılır.
- Yığın, LIFO mantığıyla veri ekleme ve çıkarma işlemlerini gerçekleştirmek için kullanılır.
- Kuyruk, FIFO mantığıyla veri eklemek ve çıkarmak için kullanılır.
- Bağlı liste, düğümlerden oluşan dinamik yapıdır ve belirli bir indekse erişim için O(n) sürer.

## Kendini Test Et
1. **Soru:** Yığın ve kuyruk arasındaki temel fark nedir?
   - **Cevap:** Yığın LIFO (Son Giren İlk Çıkar) mantığıyla çalışırken, kuyruk FIFO (İlk Giren İlk Çıkar) mantığıyla çalışır.

2. **Soru:** Bağlı listede başa ekleme/silme işlemi ne kadar sürer?
   - **Cevap:** Bağlı listede başa ekleme/silme işlemi O(1) sürer.

3. **Soru:** Kuyrukta n. elemana ulaşmak için ne kadar sürer?
   - **Cevap:** Kuyrukta n. elemana ulaşmak için O(n) sürer.
```

> **Not:** 3. soruda kaynak metinde bağlı liste için anlatılan *"n. elemana ulaşmak O(n)"* bilgisinin kuyruğa kayması, `temperature` yükseldikçe kaynak sadakatinin nasıl gevşediğini somut olarak gösterir.

---

### 3) `temperature = 1.0` _(13.7 sn | 1444 karakter)_

```markdown
## Ana Fikir
Hafta 4'te yığın, kuyruk ve bağlı liste gibi temel doğrusal veri yapılarını tanıttık ve herinin özelliklerini, zaman karmaşıklığını ve gerçek kullanım alanlarını özetledik.

## Anahtar Kavramlar
- **Yığın (Stack):** LIFO mantığıyla çalışır, push (ekle), pop (çıkar), peek/top (en üsttekine bak) temel işlemleridir.
- **Kuyruk (Queue):** FIFO mantığıyla çalışır, enqueue (arkadan ekle), dequeue (önden çıkar) temel işlemleridir.
- **Bağlı Liste (Linked List):** Düğüm yapılarından oluşur, her düğümde veri ve sonraki düğümün adresi bulunur.

## Özet Maddeleri
- **Yığın (Stack):** Fonksiyon çağrı yığını, tarayıcı geri tuşu ve metin editörlerinde geri al (undo) işlemlerinde kullanılır.
- **Kuyruk (Queue):** Yazıcı kuyruğu, işletim sistemi işlem zamanlama ve BFS algoritmalarında kullanılır.
- **Bağlı Liste (Linked List):** Bellekte ardışık durmak zorunda değil, boyutu dinamik olarak büyüyüp küçülebilir. Başa ekleme/silme O(1), ancak rastgele erişim O(n) sürer.

## Kendini Test Et
1. **Soru:** Yığın ve kuyruk arasındaki temel fark nedir?
   - **Cevap:** Yığın LIFO (Son Giren İlk Çıkar) mantığı, kuyruk ise FIFO (İlk Giren İlk Çıkar) mantığını kullanır.

2. **Soru:** Bağlı listede düğümün özellikleri nedir?
   - **Cevap:** Düğüm, veri ve sonraki düğümün adresini içerir.

3. **Soru:** Yığına ne tür işlemler yapılır ve ne kadar sürede yapılır?
   - **Cevap:** Push, pop ve peek/top işlemlerinde her biri O(1) sürede yapılır.
```

> **Not:** `temperature = 1.0` değerinde model, sistem promptundaki ders içi ifadeleri ayıklama kuralını gevşeterek *"Hafta 4'te ... tanıttık"* şeklinde başladı ve *"herinin"* gibi Türkçe ek hataları üretti.
