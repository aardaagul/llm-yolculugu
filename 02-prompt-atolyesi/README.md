# 02 — Prompt Mühendisliği Atölyesi

Aynı 10 örneklik Türkçe müşteri e-postası tonu sınıflandırma görevini 4 aşamalı prompt stratejisiyle test edip ölçen deney çalışması.

- **Detaylı bulgular, 5 cümlelik değerlendirme, sohbet soruları ve kurulum rehberi:** [`bulgular.md`](./bulgular.md)
- **Özet ölçüm tablosu:** [`sonuclar.csv`](./sonuclar.csv)
- **Örnek bazlı ham çıktılar:** [`detayli_sonuclar.csv`](./detayli_sonuclar.csv)
- **Bonus temperature tekrar testi:** [`temperature_testi.csv`](./temperature_testi.csv)

## Hızlı Özet (`ollama/qwen2.5:3b`, `temperature=0.0`)

| Prompt | Doğru | Format Uyumu | Ort. Süre |
|---|---:|---:|---:|
| Prompt 1: Kısa (Zero-shot) | 9/10 (%90) | 0/10 | 4.54 sn |
| Prompt 2: Ayrıntılı | 8/10 (%80) | 0/10 | 3.70 sn |
| Prompt 3: Örnekli (Few-shot) | 7/10 (%70) | 0/10 | 4.19 sn |
| Prompt 4: Çıktı Formatlı (JSON) | 7/10 (%70) | 10/10 | 3.07 sn |
