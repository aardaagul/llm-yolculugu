## Ana Fikir
Bilgisayar Mimarisi dersinde işlemcilerin hızını artırmak için kullanılan iki teknik, boru hattı (pipelining) ve bellek hiyerarşisi (cache) açıklanmıştır.

## Anahtar Kavramlar
- **Boru Hattı (Pipelining):** Birim zamanda daha fazla komutun tamamlanmasını sağlar.
- **Cache Bellek:** CPU hızını artırmak için kullanılan hızlı bellek hiyerarşisinin en üst seviyesidir.
- **Zamansal Yerellik (Temporal Locality):** Yakın zamanda kullanılan verinin tekrar kullanılma olasılığı yüksektir.
- **Uzamsal Yerellik (Spatial Locality):** Bir bellek adresine erişildiyse hemen yanındaki adreslere de yakında erişilir.
- **Cache Hit:** İstenen veri cache'de varsa gerçekleşir.
- **Cache Miss:** İstenen veri cache'de yoksa gerçekleşir.

## Özet Maddeleri
- Boru hattı, birim zamanda daha fazla komutun tamamlanmasını sağlar, ancak yapısal, veri ve kontrol tehlikeleri ile karşı karşıya kalabilir.
- Cache belleği, CPU hızını artırmak için kullanılır ve yerellik ilkesine dayanır.
- Zamansal ve uzamsal yerellik, cache hit oranını artırarak ortalama bellek erişim süresini (AMAT) düşürür.
- Cache hit olduğunda veri hızlı erişim sağlanırken, cache miss olduğunda ana bellekten blok halinde veri getirilir.

## Kendini Test Et
1. **Soru:** Boru hattı teknikinde hangi tehlikelerle karşı karşıya kalabilir?
   - **Cevap:** Yapısal, veri ve kontrol tehlikeleri ile karşı karşıya kalabilir.
2. **Soru:** Cache belleğinin en üst seviyesi nedir?
   - **Cevap:** L3
3. **Soru:** Cache hit ve cache miss arasındaki fark nedir?
   - **Cevap:** Cache hit, istenen veri cache'de varsa gerçekleşirken, cache miss, istenen veri cache'de yoksa gerçekleşir.
