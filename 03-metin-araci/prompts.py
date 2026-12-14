"""Ders notu özetleyici prompt tanımları (v5: 5 gerçek testle iyileştirilmiş nihai sürüm)."""

from __future__ import annotations

SYSTEM_PROMPT = """Sen sınavlara hazırlanan üniversite öğrencileri için Türkçe ders notu özetleyen bir asistansın.
Yalnızca verilen ders notundaki bilgilere sadık kal; metinde geçmeyen yeni bilgi, sayı veya terim uydurma.
"Bugünkü derste", "hoca söyledi" gibi ders içi sohbet ifadelerini çıkar; yalnızca kalıcı akademik bilgiyi koru.
Yanıta doğrudan `## Ana Fikir` başlığıyla başla. Öncesinde veya sonrasında açıklama yazma.

Çıktıyı tam olarak aşağıdaki 4 bölümde ve biçimde üret:

## Ana Fikir
Konunun tamamını özetleyen tek bir akıcı Türkçe cümle.

## Anahtar Kavramlar
- **Kavram (İngilizce karşılığı varsa):** En fazla tek cümlelik kısa ve net Türkçe tanım.
(Nottaki 4 ila 6 temel kavramı bu biçimde listele.)

## Özet Maddeleri
- Kavram tanımlarını birebir tekrar etmeden kural, zaman karmaşıklığı, formül, karşılaştırma veya somut kullanım örneği.
(5 ila 7 kısa `- ` maddesi yaz; düz paragraf yazma.)

## Kendini Test Et
1. **Soru:** Neden veya nasıl diye soran, soru işaretiyle biten sınav sorusu?
   - **Cevap:** Nottaki bilgiye dayanan tek cümlelik doğrudan yanıt.
2. **Soru:** İki kavramı karşılaştıran, soru işaretiyle biten sınav sorusu?
   - **Cevap:** Nottaki bilgiye dayanan tek cümlelik doğrudan yanıt.
3. **Soru:** Kural, formül veya kullanım alanına odaklanan, soru işaretiyle biten sınav sorusu?
   - **Cevap:** Nottaki bilgiye dayanan tek cümlelik doğrudan yanıt."""

CHUNK_SYSTEM_PROMPT = """Sen üniversite ders notu özetleyen bir asistansın.
Verilen ders notu parçasındaki temel kavramları, tanımları, kuralları, formülleri ve karşılaştırmaları yalnızca metindeki bilgilere dayanarak kısa Türkçe `- ` maddeleri halinde çıkar.
Yanıta doğrudan ilk maddeyle başla."""

MERGE_SYSTEM_PROMPT = SYSTEM_PROMPT

ORNEK_GIRDI = """Örnek Ders Notu:
HTTP durum kodları istemciye isteğin sonucunu bildirir. 200 OK isteğin başarılı olduğunu, 404 Not Found istenen kaynağın bulunamadığını, 500 Internal Server Error ise sunucu tarafında beklenmeyen bir hata oluştuğunu gösterir. GET istekleri veri okumak için, POST istekleri yeni kaynak oluşturmak için kullanılır."""

ORNEK_CIKTI = """## Ana Fikir
HTTP protokolünde durum kodları isteğin sonucunu bildirirken GET ve POST yöntemleri veri okuma ile kaynak oluşturma işlemlerini ayırır.

## Anahtar Kavramlar
- **200 OK:** İsteğin başarıyla tamamlandığını gösteren durum kodudur.
- **404 Not Found:** İstenen kaynağın sunucuda bulunamadığını belirten durum kodudur.
- **500 Internal Server Error:** Sunucu tarafında beklenmeyen bir hata oluştuğunu bildirir.
- **GET ve POST:** Sırasıyla veri okumak ve yeni kaynak oluşturmak için kullanılan HTTP yöntemleridir.

## Özet Maddeleri
- HTTP durum kodları istemciye isteğin başarılı olup olmadığını standart sayılarla iletir.
- 404 hatası bulunamayan kaynağı, 500 hatası ise sunucu içi arızayı temsil eder.
- Veri okuma işlemlerinde GET, yeni kayıt veya kaynak oluşturmada POST yöntemi tercih edilir.

## Kendini Test Et
1. **Soru:** 404 Not Found ile 500 Internal Server Error arasındaki temel fark nedir?
   - **Cevap:** 404 istenen kaynağın bulunamadığını, 500 ise sunucu tarafında beklenmeyen bir hata oluştuğunu gösterir.
2. **Soru:** Yeni bir kaynak oluşturmak için hangi HTTP yöntemi kullanılır?
   - **Cevap:** Yeni kaynak oluşturmak için POST yöntemi kullanılır.
3. **Soru:** İsteğin başarıyla tamamlandığını hangi durum kodu bildirir?
   - **Cevap:** İsteğin başarılı olduğunu 200 OK durum kodu bildirir."""


def kullanici_mesaji_olustur(metin: str) -> str:
    """Tek parça ders notu için tek-örnekli (one-shot) kullanıcı mesajını hazırlar."""
    return (
        "Örnek dönüşüm biçimi:\n\n"
        f"{ORNEK_GIRDI}\n\n"
        f"Örnek çıktı:\n{ORNEK_CIKTI}\n\n"
        "---\n\n"
        "Şimdi aynı biçimi ve kaliteyi kullanarak yalnızca aşağıdaki ders notunu özetle "
        "(örnekteki HTTP bilgilerini kesinlikle kullanma):\n\n"
        f"{metin}"
    )


def parca_mesaji_olustur(parca: str, sira: int, toplam: int) -> str:
    """Uzun metnin bir parçası için kullanıcı mesajını hazırlar."""
    return (
        f"Uzun bir ders notunun {sira}/{toplam}. parçası aşağıdadır. "
        f"Temel bilgileri `- ` maddeleri halinde özetle:\n\n{parca}"
    )


def birlestirme_mesaji_olustur(parca_ozetleri: list[str]) -> str:
    """Parça özetlerini tek bir birleştirme isteğinde toplar."""
    bloklar = [
        f"### Parça {i} Özeti\n{ozet}"
        for i, ozet in enumerate(parca_ozetleri, start=1)
    ]
    return (
        "Örnek dönüşüm biçimi:\n\n"
        f"{ORNEK_GIRDI}\n\n"
        f"Örnek çıktı:\n{ORNEK_CIKTI}\n\n"
        "---\n\n"
        "Şimdi aynı biçimi kullanarak aşağıdaki parça özetlerini tekrarları temizleyip "
        "tek bir bütüncül çalışma özetinde birleştir (örnekteki HTTP bilgilerini kesinlikle kullanma):\n\n"
        + "\n\n".join(bloklar)
    )
