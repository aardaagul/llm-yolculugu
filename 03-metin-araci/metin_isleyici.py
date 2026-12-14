"""UTF-8 dosya okuma/yazma, ortam değişkeni yükleme ve uzun metin parçalama."""

from __future__ import annotations

import os
import re
from pathlib import Path


class MetinHatasi(Exception):
    """Dosya veya metin işleme sırasında oluşan temel hata."""


class DosyaBulunamadiHatasi(MetinHatasi):
    """Verilen dosya yolu bulunamadığında veya dizin olduğunda fırlatılır."""


class BosDosyaHatasi(MetinHatasi):
    """Girdi dosyası boş olduğunda veya yalnızca boşluk içerdiğinde fırlatılır."""


class KodlamaHatasi(MetinHatasi):
    """Dosya UTF-8 olarak okunamadığında fırlatılır."""


def env_yukle(env_yolu: Path) -> None:
    """Harici paket gerekmeden basit .env dosyasını ortam değişkenlerine yükler."""
    if not env_yolu.is_file():
        return

    try:
        satirlar = env_yolu.read_text(encoding="utf-8").splitlines()
    except OSError:
        return

    for ham_satir in satirlar:
        satir = ham_satir.strip()
        if not satir or satir.startswith("#") or "=" not in satir:
            continue
        anahtar, deger = satir.split("=", 1)
        anahtar = anahtar.strip()
        deger = deger.strip().strip('"').strip("'")
        if anahtar and anahtar not in os.environ:
            os.environ[anahtar] = deger


def dosya_oku(yol: Path) -> str:
    """Ders notu dosyasını UTF-8 kodlamasıyla okur ve boş girdi kontrolü yapar."""
    if not yol.exists():
        raise DosyaBulunamadiHatasi(f"Girdi dosyası bulunamadı: {yol}")
    if not yol.is_file():
        raise DosyaBulunamadiHatasi(f"Verilen yol bir dosya değil: {yol}")

    try:
        icerik = yol.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise KodlamaHatasi(
            f"Dosya UTF-8 olarak okunamadı: {yol}. "
            "Türkçe karakterlerin (ç, ğ, ı, ö, ş, ü) bozulmaması için dosyayı UTF-8 olarak kaydedin."
        ) from exc
    except OSError as exc:
        raise MetinHatasi(f"Dosya okunurken hata oluştu ({yol}): {exc}") from exc

    temiz = icerik.strip()
    if not temiz:
        raise BosDosyaHatasi(
            f"Girdi dosyası boş veya yalnızca boşluk karakteri içeriyor: {yol}. "
            "Özetlenecek en az bir cümlelik ders notu ekleyin."
        )

    return temiz


def dosya_yaz(yol: Path, icerik: str) -> Path:
    """Üretilen özeti UTF-8 kodlamasıyla hedef dosyaya yazar."""
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        son_icerik = icerik.rstrip() + "\n"
        yol.write_text(son_icerik, encoding="utf-8")
    except OSError as exc:
        raise MetinHatasi(f"Çıktı dosyası yazılamadı ({yol}): {exc}") from exc
    return yol


def _uzun_blogu_bol(blok: str, maks_karakter: int) -> list[str]:
    """Tek bir paragraf maks_karakter sınırını aşarsa satır, cümle veya kelime sınırından böler."""
    if len(blok) <= maks_karakter:
        return [blok]

    cumleler = re.split(r"(?<=[.!?])\s+|\n+", blok)
    parcalar: list[str] = []
    mevcut = ""

    for cumle in cumleler:
        cumle = cumle.strip()
        if not cumle:
            continue

        if len(cumle) > maks_karakter:
            if mevcut:
                parcalar.append(mevcut)
                mevcut = ""
            kelimeler = cumle.split()
            satir = ""
            for kelime in kelimeler:
                if len(kelime) > maks_karakter:
                    if satir:
                        parcalar.append(satir)
                        satir = ""
                    for idx in range(0, len(kelime), maks_karakter):
                        parcalar.append(kelime[idx : idx + maks_karakter])
                elif not satir:
                    satir = kelime
                elif len(satir) + 1 + len(kelime) <= maks_karakter:
                    satir = f"{satir} {kelime}"
                else:
                    parcalar.append(satir)
                    satir = kelime
            if satir:
                parcalar.append(satir)
            continue

        if not mevcut:
            mevcut = cumle
        elif len(mevcut) + 1 + len(cumle) <= maks_karakter:
            mevcut = f"{mevcut} {cumle}"
        else:
            parcalar.append(mevcut)
            mevcut = cumle

    if mevcut:
        parcalar.append(mevcut)

    return parcalar


def _ortusme_kuyrugu(metin: str, ortusme: int) -> str:
    """Önceki parçanın sonundan kelime sınırına saygılı kısa bir bağlam kuyruğu alır."""
    if ortusme <= 0 or len(metin) <= ortusme:
        return ""
    kuyruk = metin[-ortusme:]
    ilk_bosluk = kuyruk.find(" ")
    if 0 < ilk_bosluk < len(kuyruk) - 1:
        kuyruk = kuyruk[ilk_bosluk + 1 :]
    return kuyruk.strip()


def metni_parcala(
    metin: str,
    maks_karakter: int = 3000,
    ortusme: int = 200,
) -> list[str]:
    """Uzun metni paragraf sınırlarına saygılı parçalara böler.

    Metin sınırın altındaysa tek parça olarak döndürür. Uzun metinlerde
    bağlamın kopmaması için önceki parçadan kısa bir örtüşme (overlap) ekler.
    """
    if maks_karakter < 200:
        raise ValueError("parca_boyutu en az 200 karakter olmalıdır.")
    if ortusme < 0 or ortusme >= maks_karakter:
        raise ValueError("ortusme değeri 0 ile parca_boyutu arasında olmalıdır.")

    temiz = metin.strip()
    if not temiz:
        return []
    if len(temiz) <= maks_karakter:
        return [temiz]

    ham_paragraflar = [p.strip() for p in re.split(r"\n\s*\n", temiz) if p.strip()]
    birimler: list[str] = []
    for paragraf in ham_paragraflar:
        birimler.extend(_uzun_blogu_bol(paragraf, maks_karakter))

    temel_parcalar: list[str] = []
    mevcut = ""
    for birim in birimler:
        if not mevcut:
            mevcut = birim
        elif len(mevcut) + 2 + len(birim) <= maks_karakter:
            mevcut = f"{mevcut}\n\n{birim}"
        else:
            temel_parcalar.append(mevcut)
            mevcut = birim
    if mevcut:
        temel_parcalar.append(mevcut)

    if ortusme == 0 or len(temel_parcalar) <= 1:
        return temel_parcalar

    sonuc = [temel_parcalar[0]]
    for onceki, simdiki in zip(temel_parcalar, temel_parcalar[1:]):
        kuyruk = _ortusme_kuyrugu(onceki, ortusme)
        if kuyruk and len(kuyruk) + 2 + len(simdiki) <= maks_karakter + ortusme:
            sonuc.append(f"{kuyruk}\n\n{simdiki}")
        else:
            sonuc.append(simdiki)

    return sonuc
