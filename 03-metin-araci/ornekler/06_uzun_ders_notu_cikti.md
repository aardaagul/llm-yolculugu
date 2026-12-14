## Ana Fikir
İşletim sistemi, donanım kaynaklarını yöneten ve uygulama programlarına güvenli bir çalışma ortamı sağlayan ara katmandır. Süreçler ve iş parçacıkları, PCB ile yönetilirken, zamanlama algoritmaları ve kilitlenme durumları işletim sisteminin performansını ve güvenliğini etkiler.

## Anahtar Kavramlar
- **İşletim Sistemi:** Donanım kaynaklarını yöneten ve uygulama programlarına güvenli bir çalışma ortamı sağlayan ara katmandır.
- **Süreç (Process):** Diskte duran çalıştırılabilir bir dosya; belleğe yüklenip çalıştırılmaya başlandığında aktif bir "süreç" haline gelir.
- **İş Parçacığı (Thread):** Bir süreç içindeki en küçük yürütme birimidir; aynı sürece ait iş parçacıkları kod, veri, heap ve açık dosyaları paylaşır.
- **PCB (Process Control Block):** Her sürecin bellek yerleşiminde dört ana bölge bulunur: text, data, heap ve stack.
- **Bağlam Değişişi (Context Switch):** CPU bir süreçten diğerine geçerken mevcut sürecin bağlamını PCB'ye kaydedip yeni sürecin bağlamını yükler.
- **Çok Programlamalı Sistemlerde Zamanlama:** Hazır kuyruğundaki süreçlerden hangisinin CPU'yu alacağına karar verir.
- **Zamanlama Ölçütleri:** CPU kullanımı, iş hacmi, tamamlanma süresi, bekleme süresi ve tepki süresi.
- **FCFS (First-Come, First-Served):** Kuyruğa ilk gelen süreci ilk çalıştırır, kesintisizdir (non-preemptive).
- **SJF (Shortest Job First):** En kısa CPU patlama süresine (burst time) sahip süreci seçer.
- **Öncelik Zamanlaması (Priority Scheduling):** Her sürece bir öncelik atanır.
- **Round Robin (RR):** Zaman paylaşımlı etkileşimli sistemler için tasarlanmıştır.
- **Kilitlenme (Deadlock):** İki veya daha fazla sürecin birbirlerinin tuttuğu kaynakları süresiz beklemesi durumuna kilitlenme denir.
- **Kilitlenmeyle başa çıkmanın başlıca yolları:** Önleme, Kaçınma ve Tespit ve Kurtarma.
- **Bitişik bellek tahsisinde (contiguous allocation):** Zamanla bellek aralarında kullanılamayan küçük boşluklar kalır.
- **Sayfalama (Paging):** Fiziksel bellek sabit boyutlu çerçevelere (frame), mantıksal bellek ise aynı boyuttaki sayfalara (page) bölünür.
- **Tablo (Page Table):** Bir bellek adresinin fiziksel bellek adresine nasıl çevrilmesi gerektiğini gösteren bir tablo.
- **TLB (Translation Lookaside Buffer):** Bellek adresinin çevirisi için kullanılan donanım önbelleği.
- **Sanal Bellek (Virtual Memory):** Bir programın tamamı fiziksel RAM'de bulunmadan çalıştırılabilir.
- **Talep Üzerine Sayfalama (Demand Paging):** Bir sayfa sadece ihtiyaç duyulduğunda diskten RAM'e getirilir.
- **Sayfa Hatası (Page Fault):** İstenen sayfa RAM'de bulunmamış olduğunda oluşur.
- **Sayfa Değiştirme Algoritmaları:** FIFO, Optimal ve LRU.
- **Çırpınma (Thrashing):** Çok fazla süreç RAM'e sığmaya çalışırken sistem sürekli sayfa hatasıyla disk değişimi yapıp gerçek iş üretemez hale gelir.

## Özet Maddeleri
- İşletim sistemi, donanım kaynaklarını yöneten ve uygulama programlarına güvenli bir çalışma ortamı sağlayan ara katmandır.
- Süreçler ve iş parçacıkları, PCB ile yönetilirken, zamanlama algoritmaları ve kilitlenme durumları işletim sisteminin performansını ve güvenliğini etkiler.
- FCFS, SJF, Öncelik Zamanlaması ve Round Robin zamanlama algoritmaları farklı senaryolarda kullanılabilir.
- Kilitlenme durumları ve önleme, kaçınma ve tespit-kurtarma yollarıyla yönetilir.
- Bitişik bellek tahsisinde, sayfalama ve TLB kullanılarak bellek kullanımını optimize eder.
- Sanal bellek ve talep-üzerine sayfalama, programların fiziksel RAM'de bulunmadan çalıştırılmasına olanak tanır.
- Sayfa hataları ve değiştirme algoritmaları, bellek yönetimi performansını artırır.
- Çırpınma, sistem performansını düşürmeyen çözüm stratejileri gerektirir.

## Kendini Test Et
1. **Soru:** İşletim sisteminin temel görevi nedir?
   - **Cevap:** İşletim sisteminin temel görevi, donanım kaynaklarını yöneten ve uygulama programlarına güvenli bir çalışma ortamı sağlamaktır.
2. **Soru:** FCFS ve SJF arasındaki temel fark nedir?
   - **Cevap:** FCFS, kuyruğa ilk gelen süreci ilk çalıştırırken, SJF, en kısa CPU patlama süresine sahip süreci seçer.
3. **Soru:** Kilitlenme durumları nasıl önlenir?
   - **Cevap:** Kilitlenme durumları önlenmek için önleme (dört koşuldan en az birini kırmak), kaçınma (Banker algoritması) veya tespit ve kurtarma (kaynak tahsis grafiğinde döngü arayıp bir süreci sonlandırmak) yolları kullanılabilir.
4. **Soru:** Sayfalama ve TLB arasındaki fark nedir?
   - **Cevap:** Sayfalama, fiziksel bellek sabit boyutlu çerçevelere bölünürken, TLB, bellek adresinin çevirisi için kullanılan donanım önbelleğidir.
5. **Soru:** Sanal bellek nedir ve nasıl çalışır?
   - **Cevap:** Sanal bellek, bir programın tamamı fiziksel RAM'de bulunmadan çalıştırılabilir, böylece bellek kullanımını optimize eder. Talep-üzerine sayfalama, bir sayfa sadece ihtiyaç duyulduğunda diskten RAM'e getirilir.
