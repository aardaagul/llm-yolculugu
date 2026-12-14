"""Ders Notu Özetleyici CLI aracı.

Bu araç, sınavlara hazırlanan üniversite öğrencileri için dağınık ders notlarını
ana kavramlar, madde işaretli özet ve örnek çalışma sorularına dönüştürür.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable

from llm_istemci import (
    DEFAULT_TIMEOUT,
    OllamaHatasi,
    ollama_sohbet,
    temperature_dogrula,
    varsayilan_base_url,
    varsayilan_model,
)
from metin_isleyici import MetinHatasi, dosya_oku, dosya_yaz, env_yukle, metni_parcala
from prompts import (
    CHUNK_SYSTEM_PROMPT,
    MERGE_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    birlestirme_mesaji_olustur,
    kullanici_mesaji_olustur,
    parca_mesaji_olustur,
)

VARSAYILAN_TEMPERATURE = 0.0
VARSAYILAN_PARCA_BOYUTU = 3000
VARSAYILAN_ORTUSME = 200

IstemciFonksiyonu = Callable[..., str]


def _konsol_utf8_ayarla() -> None:
    """Windows terminalinde Türkçe karakterlerin bozulmaması için UTF-8 akışını ayarlar."""
    for akis in (sys.stdout, sys.stderr):
        reconfigure = getattr(akis, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def ozetle(
    metin: str,
    *,
    model: str,
    base_url: str,
    temperature: float = VARSAYILAN_TEMPERATURE,
    parca_boyutu: int = VARSAYILAN_PARCA_BOYUTU,
    ortusme: int = VARSAYILAN_ORTUSME,
    timeout: int = DEFAULT_TIMEOUT,
    istemci: IstemciFonksiyonu = ollama_sohbet,
    bilgi_yaz: Callable[[str], None] | None = None,
) -> str:
    """Ders notu metnini tek seferde veya uzun metinlerde parça parça özetler."""
    temperature_dogrula(temperature)
    etkin_ortusme = min(ortusme, max(0, parca_boyutu // 5))
    parcalar = metni_parcala(metin, maks_karakter=parca_boyutu, ortusme=etkin_ortusme)
    if not parcalar:
        raise MetinHatasi("Özetlenecek metin boş.")

    if len(parcalar) == 1:
        return istemci(
            SYSTEM_PROMPT,
            kullanici_mesaji_olustur(parcalar[0]),
            model=model,
            base_url=base_url,
            temperature=temperature,
            timeout=timeout,
        )

    if bilgi_yaz:
        bilgi_yaz(
            f"Bilgi: Metin uzun ({len(metin)} karakter); {len(parcalar)} parçaya bölünerek özetleniyor..."
        )

    parca_ozetleri: list[str] = []
    for sira, parca in enumerate(parcalar, start=1):
        if bilgi_yaz:
            bilgi_yaz(f"  - Parça {sira}/{len(parcalar)} özetleniyor...")
        parca_ozeti = istemci(
            CHUNK_SYSTEM_PROMPT,
            parca_mesaji_olustur(parca, sira, len(parcalar)),
            model=model,
            base_url=base_url,
            temperature=temperature,
            timeout=timeout,
        )
        parca_ozetleri.append(parca_ozeti)

    if bilgi_yaz:
        bilgi_yaz("  - Parça özetleri tek bir bütüncül özette birleştiriliyor...")

    return istemci(
        MERGE_SYSTEM_PROMPT,
        birlestirme_mesaji_olustur(parca_ozetleri),
        model=model,
        base_url=base_url,
        temperature=temperature,
        timeout=timeout,
    )


def arguman_ayristirici_olustur() -> argparse.ArgumentParser:
    """CLI argüman ayrıştırıcısını oluşturur."""
    parser = argparse.ArgumentParser(
        prog="arac.py",
        description=(
            "Ders Notu Özetleyici: Üniversite öğrencileri için dağınık ders notlarını "
            "ana kavramlar, madde işaretli özet ve çalışma sorularına dönüştürür."
        ),
    )
    parser.add_argument(
        "dosya",
        type=Path,
        help="Özetlenecek UTF-8 ders notu dosyasının yolu (ör. ornekler/01_veri_yapilari_girdi.txt).",
    )
    parser.add_argument(
        "-o",
        "--cikti",
        type=Path,
        default=None,
        help="Özeti kaydedecek çıktı dosyası yolu (belirtilmezse ekrana yazdırılır).",
    )
    parser.add_argument(
        "-t",
        "--temperature",
        type=float,
        default=VARSAYILAN_TEMPERATURE,
        help=(
            "Modelin yaratıcılık/tutarlılık dengesi (0.0-2.0). "
            f"Varsayılan: {VARSAYILAN_TEMPERATURE}"
        ),
    )
    parser.add_argument(
        "-m",
        "--model",
        default=varsayilan_model(),
        help=f"Kullanılacak Ollama model adı. Varsayılan: {varsayilan_model()}",
    )
    parser.add_argument(
        "--base-url",
        default=varsayilan_base_url(),
        help=f"Ollama sunucu adresi. Varsayılan: {varsayilan_base_url()}",
    )
    parser.add_argument(
        "--parca-boyutu",
        type=int,
        default=VARSAYILAN_PARCA_BOYUTU,
        help=(
            "Uzun metinlerin bölüneceği maksimum karakter sayısı. "
            f"Varsayılan: {VARSAYILAN_PARCA_BOYUTU}"
        ),
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Ollama yanıtı için saniye cinsinden zaman aşımı. Varsayılan: {DEFAULT_TIMEOUT}",
    )
    return parser


def main(
    argv: list[str] | None = None,
    *,
    istemci: IstemciFonksiyonu = ollama_sohbet,
) -> int:
    """Komut satırı giriş noktası."""
    _konsol_utf8_ayarla()
    env_yukle(Path(__file__).with_name(".env"))

    parser = arguman_ayristirici_olustur()
    args = parser.parse_args(argv)

    try:
        temperature_dogrula(args.temperature)
        metin = dosya_oku(args.dosya)
        ozet = ozetle(
            metin,
            model=args.model,
            base_url=args.base_url,
            temperature=args.temperature,
            parca_boyutu=args.parca_boyutu,
            timeout=args.timeout,
            istemci=istemci,
            bilgi_yaz=lambda mesaj: print(mesaj, file=sys.stderr),
        )
        if args.cikti is not None:
            kaydedilen = dosya_yaz(args.cikti, ozet)
            print(f"Özet başarıyla kaydedildi: {kaydedilen}", file=sys.stderr)
        else:
            print(ozet)
    except (MetinHatasi, OllamaHatasi, ValueError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
