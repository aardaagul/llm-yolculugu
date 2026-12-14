# Prompt İyileştirme Günlüğü (5 Gerçek Metinle İterasyon)

Bu günlük, aracın prompt tasarımının 5 farklı üniversite ders notu üzerinde tek tek denenerek **v1** sürümünden **v5 (nihai)** sürüme nasıl geliştirildiğini belgeler.

---

## İterasyon 1 — Prompt v1 (Test 1: `01_veri_yapilari_girdi.txt`)

**Kullanılan prompt özeti:**
> "Sen yardımcı bir asistansın. Verilen ders notunu Türkçe olarak özetle."

**Gözlenen çıktı sorunları (`qwen2.5:3b`, `temperature=0.0`):**
- Model notu kısaltmak yerine neredeyse aynen yeniden yazdı; "Bu hafta, temel doğrusal veri yapılarını karşılaştırdık. Hoca..." gibi ders içi sohbet cümlelerini korudu.
- Sona anlamsız bir kapanış cümlesi ekledi (*"Bu temel veri yapılarını anlamak ve kullanmak için bu özetleri inceleyebilirsiniz."*).
- Sınav çalışmasına uygun sabit bir şablon (ana fikir, anahtar kavramlar, çalışma soruları) oluşmadı.
- "özyineleme durma koşulu unutulursa" ifadesi "özyineleme durumuyla olur" şeklinde bozuldu.

**Yapılan iyileştirme (v1 → v2):**
- Rol tanımı sınavlara hazırlanan üniversite öğrencilerine göre daraltıldı.
- Sabit Markdown başlıkları (`## Ana Fikir`, `## Anahtar Kavramlar`, `## Özet Maddeleri`) eklendi ve sohbet ifadelerinin ayıklanması istendi.

---

## İterasyon 2 — Prompt v2 (Test 2: `02_bilgisayar_mimarisi_girdi.txt`)

**Gözlenen çıktı sorunları (`qwen2.5:3b`, `temperature=0.0`):**
- Negatif yasak cümlesi içinde *"İşte özetiniz"* ifadesi geçtiği için küçük model tam tersine çıktıya kelimesi kelimesine `İşte özetiniz:` diyerek başladı.
- `## Özet Maddeleri` bölümü madde listesi yerine tek bir uzun paragraf olarak üretildi ve `## Ana Fikir` cümlesi birebir tekrarlandı.
- Yalnızca 2 anahtar kavram çıkarıldı; IF/ID/EX/MEM/WB, forwarding, branch prediction ve AMAT gibi önemli sınav detayları atlandı.
- Kullanıcı tanımındaki "örnek çalışma soruları" bölümü henüz yoktu.

**Yapılan iyileştirme (v2 → v3):**
- Negatif ifade yerine olumlu başlangıç talimatı verildi: *"Yanıta doğrudan `## Ana Fikir` başlığıyla başla."*
- Bölüm başına madde sayısı sınırları ve `## Kendini Test Et` bölümü eklendi.

---

## İterasyon 3 — Prompt v3 (Test 3: `03_veritabani_normalizasyon_girdi.txt`)

**Gözlenen çıktı sorunları (`qwen2.5:3b`, `temperature=0.0`):**
- Giriş cümlesi tamamen ortadan kalktı ve `## Özet Maddeleri` düzgün `- ` listesine dönüştü.
- Ancak model son bölüm olan `## Kendini Test Et` başlığını tamamen atladı.
- `## Anahtar Kavramlar` ve `## Özet Maddeleri` aynı 4 cümleyi tekrarladı; ayrıca 2NF tanımı 3NF ile karıştırıldı (*"Bileşik anahtar olmayan sütunların anahtar olmayan sütuna bağlı olmamalı"*).

**Yapılan iyileştirme (v3 → v4):**
- Kaynak sadakati kuralı sertleştirildi: *"Yalnızca verilen ders notundaki bilgilere sadık kal; kavramları karıştırma."*
- Her bölümün görev ayrımı netleştirildi (sözlük vs. kural/karşılaştırma) ve kullanıcı mesajında da 4 başlık açıkça hatırlatıldı.
- Çalışma sorularının altına tek cümlelik cevap ipucu istendi.

---

## İterasyon 4 — Prompt v4 (Test 4: `04_olasilik_bayes_girdi.txt`)

**Gözlenen çıktı sorunları (`qwen2.5:3b`, `temperature=0.0`):**
- Artık 4 bölümün tamamı eksiksiz üretildi ve kalın terim biçimi (`- **Terim:**`) tutarlı hale geldi.
- Ancak `## Kendini Test Et` kısmında gerçek soru cümleleri yerine düz bildirim cümleleri yazıldı ve cevap ipuçları *"Bayes Teoremi kullanarak hesaplanır"* gibi genel kaldı.
- `## Anahtar Kavramlar` altında açıklama yerine çıplak formüller bırakıldı ve kaynak metinde olmayan *"olasılık yoğunluğu"* terimi uyduruldu.

**Yapılan iyileştirme (v4 → v5):**
- Çıktı biçimini küçük ve orta boy yerel modellere netleştirmek için ilgisiz kısa bir konuda (HTTP durum kodları) **tek örnekli (one-shot)** şablon eklendi; örnek bilgisinin kopyalanmaması açıkça belirtildi.
- `## Kendini Test Et` bölümünde `**Soru:** ...?` ve metne dayalı doğrudan `**Cevap:** ...` biçimi tanımlandı.
- Varsayılan yerel model, 3B modelde `temperature=0.0` altında görülen açgözlü tekrar döngüsü (greedy repetition) nedeniyle yerel ortamda kurulu `qwen2.5-coder:7b` olarak güncellendi (`qwen2.5:3b` düşük RAM'li sistemler için `-m` seçeneğiyle desteklenmeye devam ediyor).

---

## İterasyon 5 — Prompt v5 Nihai (Test 5: `05_nyp_ilkeleri_girdi.txt` ve Tüm Set)

**Gözlenen sonuçlar (`qwen2.5-coder:7b`, `temperature=0.0`):**
- Tüm 5 temel ders notunda ve 4.700+ karakterlik uzun işletim sistemleri notunda 4 bölüm eksiksiz üretildi.
- Giriş/kapanış dolgu cümleleri ve ders içi sohbet ifadeleri temizlendi.
- Karmaşıklık gösterimleri (`O(1)`, `O(n)`, `O(log n)`), formüller (`P(A|B)`) ve İngilizce teknik terimler bozulmadan korundu.
- `## Kendini Test Et` altında her biri soru işaretiyle biten, birbirinden farklı ve doğrudan kaynak metne dayalı 3 sınav sorusu ile net cevaplar elde edildi.
