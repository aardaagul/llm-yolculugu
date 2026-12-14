"""Ders Notu Özetleyici için birim testleri (Ollama sunucusu gerektirmez)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

import arac  # noqa: E402
from llm_istemci import OllamaHatasi, ollama_sohbet, temperature_dogrula  # noqa: E402
from metin_isleyici import (  # noqa: E402
    BosDosyaHatasi,
    DosyaBulunamadiHatasi,
    KodlamaHatasi,
    dosya_oku,
    dosya_yaz,
    metni_parcala,
)


class _SahteYanit:
    """urlopen bağlam yöneticisi için sahte HTTP yanıtı."""

    def __init__(self, veri: dict) -> None:
        self._govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")

    def read(self) -> bytes:
        return self._govde

    def __enter__(self) -> "_SahteYanit":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


class MetinIsleyiciTestleri(unittest.TestCase):
    def test_utf8_turkce_okuma_ve_yazma(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            girdi = Path(gecici) / "not.txt"
            cikti = Path(gecici) / "alt" / "ozet.md"
            metin = "Çağdaş şifreleme: ğ, ı, İ, ö, ş, ü karakterleri korunmalıdır."
            girdi.write_text(metin, encoding="utf-8")

            okunan = dosya_oku(girdi)
            self.assertEqual(okunan, metin)

            dosya_yaz(cikti, f"## Ana Fikir\n{okunan}")
            self.assertEqual(
                cikti.read_text(encoding="utf-8"),
                f"## Ana Fikir\n{metin}\n",
            )

    def test_bos_veya_sadece_bosluk_dosya_hatasi(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            bos = Path(gecici) / "bos.txt"
            bos.write_text("", encoding="utf-8")
            with self.assertRaises(BosDosyaHatasi):
                dosya_oku(bos)

            bosluklu = Path(gecici) / "bosluk.txt"
            bosluklu.write_text("   \n\t\n  ", encoding="utf-8")
            with self.assertRaises(BosDosyaHatasi):
                dosya_oku(bosluklu)

    def test_olmayan_dosya_ve_dizin_hatasi(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            with self.assertRaises(DosyaBulunamadiHatasi):
                dosya_oku(Path(gecici) / "yok.txt")
            with self.assertRaises(DosyaBulunamadiHatasi):
                dosya_oku(Path(gecici))

    def test_utf8_olmayan_kodlama_hatasi(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            bozuk = Path(gecici) / "cp1254.txt"
            bozuk.write_bytes("Türkçe ders notu: şğüöçı".encode("cp1254"))
            with self.assertRaises(KodlamaHatasi):
                dosya_oku(bozuk)

    def test_metni_parcala_kisa_ve_uzun_metin(self) -> None:
        kisa = "Kısa bir ders notu."
        self.assertEqual(metni_parcala(kisa, maks_karakter=500, ortusme=50), [kisa])

        paragraflar = [
            f"Paragraf {i}: " + ("Veri yapıları ve algoritmalar ders notu. " * 6)
            for i in range(1, 7)
        ]
        uzun = "\n\n".join(paragraflar)
        parcalar = metni_parcala(uzun, maks_karakter=400, ortusme=50)
        self.assertGreater(len(parcalar), 2)
        self.assertIn("Paragraf 1:", parcalar[0])
        self.assertIn("Paragraf 6:", parcalar[-1])


class OllamaIstemciTestleri(unittest.TestCase):
    def test_temperature_dogrulama(self) -> None:
        self.assertEqual(temperature_dogrula(0.0), 0.0)
        self.assertEqual(temperature_dogrula(1.0), 1.0)
        with self.assertRaises(ValueError):
            temperature_dogrula(-0.1)
        with self.assertRaises(ValueError):
            temperature_dogrula(2.5)

    def test_ollama_sohbet_yuk_ve_yanit(self) -> None:
        yakalanan = {}

        def sahte_urlopen(istek, timeout=0):
            yakalanan["url"] = istek.full_url
            yakalanan["timeout"] = timeout
            yakalanan["payload"] = json.loads(istek.data.decode("utf-8"))
            return _SahteYanit({"message": {"content": "## Ana Fikir\nÖrnek özet."}})

        with patch("llm_istemci.urlopen", side_effect=sahte_urlopen):
            sonuc = ollama_sohbet(
                "Sistem talimatı",
                "Kullanıcı metni",
                model="qwen2.5-coder:7b",
                base_url="http://127.0.0.1:11434/",
                temperature=0.5,
                timeout=45,
            )

        self.assertEqual(sonuc, "## Ana Fikir\nÖrnek özet.")
        self.assertEqual(yakalanan["url"], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(yakalanan["timeout"], 45)
        self.assertEqual(yakalanan["payload"]["model"], "qwen2.5-coder:7b")
        self.assertEqual(yakalanan["payload"]["options"]["temperature"], 0.5)
        self.assertFalse(yakalanan["payload"]["stream"])

    def test_ollama_baglanti_hatasi(self) -> None:
        with patch("llm_istemci.urlopen", side_effect=URLError("connection refused")):
            with self.assertRaises(OllamaHatasi) as ctx:
                ollama_sohbet("sys", "usr")
        self.assertIn("ollama serve", str(ctx.exception))

    def test_ollama_eksik_model_hatasi(self) -> None:
        hata = HTTPError(
            url="http://127.0.0.1:11434/api/chat",
            code=404,
            msg="Not Found",
            hdrs=None,
            fp=io.BytesIO(b'{"error": "model not found"}'),
        )
        self.addCleanup(hata.close)
        with patch("llm_istemci.urlopen", side_effect=hata):
            with self.assertRaises(OllamaHatasi) as ctx:
                ollama_sohbet("sys", "usr", model="olmayan-model")
        self.assertIn("ollama pull olmayan-model", str(ctx.exception))

    def test_ollama_bos_yanit_hatasi(self) -> None:
        with patch(
            "llm_istemci.urlopen",
            return_value=_SahteYanit({"message": {"content": "   "}}),
        ):
            with self.assertRaises(OllamaHatasi):
                ollama_sohbet("sys", "usr")


class CliVeOzetlemeTestleri(unittest.TestCase):
    def test_uzun_metin_parcali_ozetleme_ve_birlestirme(self) -> None:
        cagrilar: list[tuple[str, str]] = []

        def sahte_istemci(sistem_promptu, kullanici_mesaji, **kwargs):
            cagrilar.append((sistem_promptu, kullanici_mesaji))
            if "parça özetleri" in kullanici_mesaji.lower():
                return "## Ana Fikir\nBirleştirilmiş nihai özet."
            return f"- Parça özeti {len(cagrilar)}"

        uzun_metin = "\n\n".join(
            [f"Bölüm {i}: " + ("Ders içeriği örneği. " * 15) for i in range(1, 5)]
        )
        bilgiler: list[str] = []
        sonuc = arac.ozetle(
            uzun_metin,
            model="test-model",
            base_url="http://localhost:11434",
            temperature=0.0,
            parca_boyutu=400,
            istemci=sahte_istemci,
            bilgi_yaz=bilgiler.append,
        )

        self.assertEqual(sonuc, "## Ana Fikir\nBirleştirilmiş nihai özet.")
        # En az 2 parça özeti + 1 birleştirme çağrısı yapılmalıdır.
        self.assertGreaterEqual(len(cagrilar), 3)
        self.assertTrue(any("parçaya bölünerek" in b for b in bilgiler))

    def test_cli_dosyadan_okuyup_dosyaya_yazma(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            girdi = Path(gecici) / "ders.txt"
            cikti = Path(gecici) / "ozet.md"
            girdi.write_text("Yığın LIFO mantığıyla çalışır.", encoding="utf-8")

            def sahte_istemci(sistem_promptu, kullanici_mesaji, **kwargs):
                self.assertEqual(kwargs["temperature"], 0.5)
                return "## Ana Fikir\nYığın LIFO mantığıyla çalışır."

            with patch("sys.stderr", io.StringIO()):
                kod = arac.main(
                    [str(girdi), "-o", str(cikti), "-t", "0.5"],
                    istemci=sahte_istemci,
                )

            self.assertEqual(kod, 0)
            self.assertTrue(cikti.is_file())
            self.assertIn("LIFO", cikti.read_text(encoding="utf-8"))

    def test_cli_bos_dosyada_api_cagrisi_yapmadan_hata_doner(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            bos = Path(gecici) / "bos.txt"
            bos.write_text("   \n", encoding="utf-8")
            cagrildi = False

            def sahte_istemci(*args, **kwargs):
                nonlocal cagrildi
                cagrildi = True
                return "beklenmeyen"

            stderr_tamponu = io.StringIO()
            with patch("sys.stderr", stderr_tamponu):
                kod = arac.main([str(bos)], istemci=sahte_istemci)

            self.assertEqual(kod, 1)
            self.assertFalse(cagrildi)
            self.assertIn("boş", stderr_tamponu.getvalue().lower())


if __name__ == "__main__":
    unittest.main()
