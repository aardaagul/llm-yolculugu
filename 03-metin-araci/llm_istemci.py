"""Yerel Ollama API istemcisi ve hata yönetimi."""

from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5-coder:7b"
DEFAULT_TIMEOUT = 120


class OllamaHatasi(Exception):
    """Ollama ile iletişim sırasında oluşan kullanıcı dostu hata."""


def varsayilan_base_url() -> str:
    """Ortam değişkeninden veya varsayılandan Ollama sunucu adresini döndürür."""
    return os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL


def varsayilan_model() -> str:
    """Ortam değişkeninden veya varsayılandan Ollama model adını döndürür."""
    return os.getenv("OLLAMA_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def temperature_dogrula(temperature: float) -> float:
    """Temperature değerinin 0.0 ile 2.0 aralığında olduğunu doğrular."""
    if not (0.0 <= temperature <= 2.0):
        raise ValueError(
            f"Geçersiz temperature değeri: {temperature}. 0.0 ile 2.0 arasında bir sayı girin."
        )
    return float(temperature)


def ollama_sohbet(
    sistem_promptu: str,
    kullanici_mesaji: str,
    *,
    model: str = DEFAULT_MODEL,
    base_url: str = DEFAULT_BASE_URL,
    temperature: float = 0.0,
    timeout: int = DEFAULT_TIMEOUT,
) -> str:
    """Ollama /api/chat ucuna tek seferlik istek gönderir ve metin yanıtını döndürür."""
    temperature_dogrula(temperature)
    uc_nokta = f"{base_url.rstrip('/')}/api/chat"

    yuk = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": sistem_promptu},
            {"role": "user", "content": kullanici_mesaji},
        ],
        "options": {
            "temperature": temperature,
        },
    }

    istek = Request(
        uc_nokta,
        data=json.dumps(yuk, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )

    try:
        with urlopen(istek, timeout=timeout) as yanit:
            ham_govde = yanit.read().decode("utf-8")
    except HTTPError as exc:
        detay = ""
        try:
            hata_govdesi = exc.read().decode("utf-8", errors="replace")
            detay = json.loads(hata_govdesi).get("error", "")
        except (ValueError, AttributeError):
            detay = ""

        if exc.code == 404 or "not found" in detay.lower():
            raise OllamaHatasi(
                f"Model bulunamadı: '{model}'. İndirmek için terminalde şu komutu çalıştırın: "
                f"ollama pull {model}"
            ) from exc
        raise OllamaHatasi(
            f"Ollama sunucusu HTTP {exc.code} hatası döndürdü. "
            f"{detay or 'Sunucu günlüklerini kontrol edin.'}"
        ) from exc
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise OllamaHatasi(
                f"Ollama yanıtı {timeout} saniye içinde gelmedi. "
                "Daha küçük bir model seçebilir veya --timeout değerini artırabilirsiniz."
            ) from exc
        raise OllamaHatasi(
            f"Ollama sunucusuna bağlanılamadı ({base_url}). "
            "Ollama uygulamasının açık olduğundan emin olun veya 'ollama serve' çalıştırın."
        ) from exc
    except TimeoutError as exc:
        raise OllamaHatasi(
            f"Ollama yanıtı {timeout} saniye içinde gelmedi. "
            "--timeout değerini artırarak tekrar deneyebilirsiniz."
        ) from exc

    try:
        veri = json.loads(ham_govde)
    except json.JSONDecodeError as exc:
        raise OllamaHatasi("Ollama sunucusundan geçersiz JSON yanıtı alındı.") from exc

    icerik = veri.get("message", {}).get("content", "")
    if not isinstance(icerik, str) or not icerik.strip():
        raise OllamaHatasi("Model boş bir yanıt döndürdü. Lütfen tekrar deneyin.")

    return icerik.strip()
