"""Aynı ders notunu 0, 0.5 ve 1.0 temperature değerleriyle çalıştırıp sonuçları kaydeder."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from arac import ozetle  # noqa: E402
from llm_istemci import varsayilan_base_url, varsayilan_model  # noqa: E402
from metin_isleyici import dosya_oku, dosya_yaz, env_yukle  # noqa: E402

TEMPERATURE_DEGERLERI = (0.0, 0.5, 1.0)


def main() -> int:
    env_yukle(PROJE_KOKU / ".env")
    parser = argparse.ArgumentParser(
        description="Aynı girdiyi 0, 0.5 ve 1.0 temperature değerleriyle karşılaştırır."
    )
    parser.add_argument(
        "dosya",
        nargs="?",
        type=Path,
        default=PROJE_KOKU / "ornekler" / "01_veri_yapilari_girdi.txt",
        help="Deneyde kullanılacak örnek ders notu.",
    )
    parser.add_argument(
        "-m",
        "--model",
        default=varsayilan_model(),
        help=f"Kullanılacak Ollama modeli. Varsayılan: {varsayilan_model()}",
    )
    parser.add_argument(
        "--base-url",
        default=varsayilan_base_url(),
        help=f"Ollama sunucu adresi. Varsayılan: {varsayilan_base_url()}",
    )
    parser.add_argument(
        "-o",
        "--cikti",
        type=Path,
        default=Path(__file__).with_name("temperature_deneyi_ham.md"),
        help="Ham deney sonuçlarının yazılacağı Markdown dosyası.",
    )
    args = parser.parse_args()

    metin = dosya_oku(args.dosya)
    satirlar = [
        "# Temperature Deneyi Ham Çıktıları",
        "",
        f"- **Girdi dosyası:** `{args.dosya.name}`",
        f"- **Model:** `{args.model}`",
        "",
    ]

    for temp in TEMPERATURE_DEGERLERI:
        baslangic = time.perf_counter()
        print(f"Çalıştırılıyor: temperature={temp} ...", file=sys.stderr)
        yanit = ozetle(
            metin,
            model=args.model,
            base_url=args.base_url,
            temperature=temp,
        )
        sure = time.perf_counter() - baslangic
        satirlar.extend(
            [
                f"## Temperature = {temp}",
                "",
                f"_Süre: {sure:.1f} saniye | Karakter sayısı: {len(yanit)}_",
                "",
                yanit,
                "",
                "---",
                "",
            ]
        )

    dosya_yaz(args.cikti, "\n".join(satirlar))
    print(f"Deney tamamlandı: {args.cikti}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
