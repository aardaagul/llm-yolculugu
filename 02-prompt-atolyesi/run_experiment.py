"""
Proje 2: Prompt Mühendisliği Atölyesi — Otomatik Deney ve Değerlendirme Scripti

Aynı 10 örneklik Türkçe müşteri e-postası veri setini farklı prompt stratejileriyle
çalıştırır, doğruluk ve format uyumunu ölçer, sonuçları CSV dosyalarına kaydeder.

Kullanım örnekleri:
    python run_experiment.py --prompt 01_kisa
    python run_experiment.py --all
    python run_experiment.py --temp-test --prompt 04_formatli
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = BASE_DIR / "prompts"
DATASET_PATH = BASE_DIR / "dataset.csv"
DETAILS_PATH = BASE_DIR / "detayli_sonuclar.csv"
SUMMARY_PATH = BASE_DIR / "sonuclar.csv"
TEMP_TEST_PATH = BASE_DIR / "temperature_testi.csv"

VALID_LABELS = ["Olumlu", "Nötr", "Şikayet", "Acil"]

PROMPT_METADATA = {
    "01_kisa": {
        "baslik": "Prompt 1: Kısa (Zero-shot)",
        "degisiklik": "Başlangıç — yalın tek cümlelik görev talimatı",
        "json_modu": False,
    },
    "02_ayrintili": {
        "baslik": "Prompt 2: Ayrıntılı (Zero-shot)",
        "degisiklik": "Tek değişiklik: 4 kategori tanımı ve sınır/öncelik kuralları eklendi",
        "json_modu": False,
    },
    "03_few_shot": {
        "baslik": "Prompt 3: Örnekli (Few-shot)",
        "degisiklik": "Tek değişiklik: Veri seti dışından 4 etiketli örnek eklendi",
        "json_modu": False,
    },
    "04_formatli": {
        "baslik": "Prompt 4: Çıktı Formatı Belirlenmiş (JSON)",
        "degisiklik": "Tek değişiklik: Katı JSON çıktı şeması kuralı eklendi",
        "json_modu": True,
    },
}


def load_dataset(path: Path = DATASET_PATH) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_prompt_template(prompt_id: str) -> str:
    prompt_path = PROMPTS_DIR / f"{prompt_id}.txt"
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt dosyası bulunamadı: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8").strip()


def normalize_label(text: str) -> str | None:
    cleaned = text.strip().strip(".,:;!?'\"`*()[]{}").lower()
    mapping = {
        "olumlu": "Olumlu",
        "nötr": "Nötr",
        "notr": "Nötr",
        "şikayet": "Şikayet",
        "sikayet": "Şikayet",
        "acil": "Acil",
    }
    return mapping.get(cleaned)


def parse_response(raw_text: str, expect_json: bool) -> tuple[str, bool, str]:
    """
    Modelin ham çıktısından etiketi ayrıştırır ve format uyumunu kontrol eder.

    Returns:
        (tahmin_etiketi, format_uygun_mu, not)
    """
    cleaned = raw_text.strip()
    if not cleaned:
        return "GEÇERSİZ", False, "Boş yanıt"

    if expect_json:
        # Katı kontrol: ham çıktı markdown kod bloğu veya fazladan metin olmadan doğrudan JSON olmalı
        try:
            data = json.loads(cleaned)
            if isinstance(data, dict) and "ton" in data and "gerekce" in data:
                label = normalize_label(str(data["ton"]))
                gerekce = str(data["gerekce"]).strip()
                if label and gerekce:
                    return label, True, "Geçerli katı JSON"
                return label or "GEÇERSİZ", False, "JSON anahtar değerleri geçersiz"
        except json.JSONDecodeError:
            pass

        # Yedek kurtarma: model JSON'u ```json ... ``` içine sardıysa etiketi yakala ama format_uygun=False işaretle
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                if isinstance(data, dict) and "ton" in data:
                    label = normalize_label(str(data["ton"]))
                    if label:
                        return label, False, "JSON çevresinde fazladan metin/markdown var"
            except json.JSONDecodeError:
                pass

    # Tek kelime / temiz etiket kontrolü
    direct = normalize_label(cleaned)
    if direct:
        return direct, (not expect_json), ("Temiz tek etiket" if not expect_json else "JSON yerine düz etiket")

    # Metin içinde geçen geçerli etiketleri ara (Türkçe ekleri destekler, "X değil" kalıbını dışlar)
    pattern = re.compile(
        r"\b(olumlu|nötr|notr|şikayet|sikayet|acil)(?:dur|dür|tir|tır|dir|dır|en|i)?\b(?!\s+değil|\s+degil)",
        flags=re.IGNORECASE,
    )
    matches = [normalize_label(m.group(1)) for m in pattern.finditer(cleaned)]
    unique_ordered: list[str] = []
    for label in matches:
        if label and label not in unique_ordered:
            unique_ordered.append(label)

    if len(unique_ordered) == 1:
        return unique_ordered[0], False, "Etiket fazladan açıklama içinde bulundu"

    if len(unique_ordered) > 1:
        # Açıkça "tonu X" veya "Ton: X" kalıbı varsa öncelikle onu al
        explicit = re.search(
            r"(?:tonu|ton|etiket|kategori|sonuç|sonuc|cevap|sınıf|sinif)\s*(?:[:\-]|(?:genellikle\s+)?)\s*[\*\"'`]*\s*(olumlu|nötr|notr|şikayet|sikayet|acil)",
            cleaned,
            flags=re.IGNORECASE,
        )
        if explicit:
            found = normalize_label(explicit.group(1))
            if found:
                return found, False, "Birden fazla etiket geçiyor; ana yargı cümlesinden alındı"
        return unique_ordered[0], False, "Birden fazla etiket geçiyor; ilk geçen etiket alındı"

    return "GEÇERSİZ", False, "Geçerli 4 etiketten hiçbiri üretilmedi"


def call_llm(
    prompt_text: str,
    provider: str,
    model: str,
    temperature: float = 0.0,
    seed: int | None = 42,
    timeout: int = 180,
    retries: int = 2,
) -> tuple[str, float]:
    """Seçilen LLM sağlayıcısına istek gönderir ve (yanıt_metni, süre_saniye) döndürür."""
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        start = time.perf_counter()
        try:
            if provider == "ollama":
                base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
                payload: dict[str, Any] = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt_text}],
                    "stream": False,
                    "keep_alive": "15m",
                    "options": {"temperature": temperature},
                }
                if seed is not None:
                    payload["options"]["seed"] = seed

                resp = requests.post(f"{base_url}/api/chat", json=payload, timeout=timeout)
                resp.raise_for_status()
                content = resp.json()["message"]["content"]
                return content.strip(), round(time.perf_counter() - start, 2)

            endpoints = {
                "openai": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY"),
                "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY"),
                "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY"),
            }
            if provider not in endpoints:
                raise ValueError(f"Desteklenmeyen sağlayıcı: {provider}")

            url, key_env = endpoints[provider]
            api_key = os.getenv(key_env, "").strip()
            if not api_key:
                raise RuntimeError(f"{key_env} ortam değişkeni ayarlı değil. .env dosyasını kontrol edin.")

            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt_text}],
                "temperature": temperature,
            }
            if seed is not None and provider in ("openai", "groq"):
                payload["seed"] = seed

            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            return content.strip(), round(time.perf_counter() - start, 2)
        except (requests.Timeout, requests.ConnectionError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(2)
                continue
            raise

    assert last_error is not None
    raise last_error


def run_single_prompt(
    prompt_id: str,
    dataset: list[dict[str, str]],
    provider: str,
    model: str,
    temperature: float = 0.0,
    seed: int | None = 42,
) -> list[dict[str, Any]]:
    template = load_prompt_template(prompt_id)
    meta = PROMPT_METADATA[prompt_id]
    rows: list[dict[str, Any]] = []

    print(f"\n=== {meta['baslik']} | Model: {provider}/{model} | temp={temperature} ===")
    for item in dataset:
        full_prompt = template.replace("{eposta}", item["metin"])
        try:
            raw_output, elapsed = call_llm(
                full_prompt,
                provider=provider,
                model=model,
                temperature=temperature,
                seed=seed,
            )
        except Exception as exc:  # noqa: BLE001
            raw_output = f"HATA: {exc}"
            elapsed = 0.0

        predicted, format_ok, parse_note = parse_response(raw_output, expect_json=meta["json_modu"])
        is_correct = predicted == item["dogru_etiket"]
        status_icon = "DOĞRU" if is_correct else "YANLIŞ"
        fmt_icon = "OK" if format_ok else "BOZUK"

        print(
            f"  [{item['id']}] Beklenen: {item['dogru_etiket']:<7} | "
            f"Tahmin: {predicted:<8} | {status_icon:<6} | Format: {fmt_icon:<5} | {elapsed:.2f}s",
            flush=True,
        )

        rows.append(
            {
                "prompt_id": prompt_id,
                "prompt_baslik": meta["baslik"],
                "model": f"{provider}/{model}",
                "temperature": temperature,
                "ornek_id": item["id"],
                "dogru_etiket": item["dogru_etiket"],
                "tahmin": predicted,
                "dogru_mu": "Evet" if is_correct else "Hayır",
                "format_uygun_mu": "Evet" if format_ok else "Hayır",
                "ayristirma_notu": parse_note,
                "sure_sn": elapsed,
                "ham_cikti": raw_output.replace("\r", " ").replace("\n", " "),
            }
        )

    correct_count = sum(1 for r in rows if r["dogru_mu"] == "Evet")
    format_count = sum(1 for r in rows if r["format_uygun_mu"] == "Evet")
    avg_time = sum(r["sure_sn"] for r in rows) / len(rows)
    print(
        f"--> Özet ({prompt_id}): Doğru = {correct_count}/{len(rows)} "
        f"(%{correct_count * 100 // len(rows)}) | "
        f"Format Uyumu = {format_count}/{len(rows)} | "
        f"Ort. Süre = {avg_time:.2f}s"
    )
    return rows


def upsert_details_and_summary(new_rows: list[dict[str, Any]]) -> None:
    """Yeni deneme sonuçlarını detayli_sonuclar.csv ile birleştirir ve sonuclar.csv özetini günceller."""
    existing: list[dict[str, Any]] = []
    if DETAILS_PATH.exists():
        with DETAILS_PATH.open("r", encoding="utf-8-sig", newline="") as f:
            existing = list(csv.DictReader(f))

    updated_prompt_ids = {r["prompt_id"] for r in new_rows}
    merged = [r for r in existing if r["prompt_id"] not in updated_prompt_ids] + new_rows

    order = list(PROMPT_METADATA.keys())
    merged.sort(key=lambda r: (order.index(r["prompt_id"]) if r["prompt_id"] in order else 99, r["ornek_id"]))

    detail_fields = [
        "prompt_id",
        "prompt_baslik",
        "model",
        "temperature",
        "ornek_id",
        "dogru_etiket",
        "tahmin",
        "dogru_mu",
        "format_uygun_mu",
        "ayristirma_notu",
        "sure_sn",
        "ham_cikti",
    ]
    with DETAILS_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=detail_fields)
        writer.writeheader()
        writer.writerows(merged)

    # sonuclar.csv — her prompt için özet metrik tablosu + örnek bazlı sütunlar
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in merged:
        grouped.setdefault(row["prompt_id"], []).append(row)

    summary_rows: list[dict[str, Any]] = []
    for pid in order:
        if pid not in grouped:
            continue
        p_rows = grouped[pid]
        total = len(p_rows)
        correct = sum(1 for r in p_rows if r["dogru_mu"] == "Evet")
        fmt_ok = sum(1 for r in p_rows if r["format_uygun_mu"] == "Evet")
        avg_sec = round(sum(float(r["sure_sn"]) for r in p_rows) / total, 2)
        wrong_ids = ", ".join(r["ornek_id"] for r in p_rows if r["dogru_mu"] != "Evet") or "-"

        summary_row: dict[str, Any] = {
            "prompt_id": pid,
            "prompt_adi": PROMPT_METADATA[pid]["baslik"],
            "yapilan_tek_degisiklik": PROMPT_METADATA[pid]["degisiklik"],
            "model": p_rows[0]["model"],
            "temperature": p_rows[0]["temperature"],
            "dogru_sayisi": correct,
            "toplam_ornek": total,
            "dogruluk_yuzde": round((correct / total) * 100, 1),
            "format_uyumu": f"{fmt_ok}/{total}",
            "ort_sure_sn": avg_sec,
            "hatali_ornekler": wrong_ids,
        }
        for r in p_rows:
            mark = "✓" if r["dogru_mu"] == "Evet" else "✗"
            summary_row[r["ornek_id"]] = f"{r['tahmin']} ({mark})"
        summary_rows.append(summary_row)

    summary_fields = [
        "prompt_id",
        "prompt_adi",
        "yapilan_tek_degisiklik",
        "model",
        "temperature",
        "dogru_sayisi",
        "toplam_ornek",
        "dogruluk_yuzde",
        "format_uyumu",
        "ort_sure_sn",
        "hatali_ornekler",
        *[f"E{i:02d}" for i in range(1, 11)],
    ]
    with SUMMARY_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"\nKaydedildi:\n  - {SUMMARY_PATH}\n  - {DETAILS_PATH}")


def run_temperature_test(
    prompt_id: str,
    dataset: list[dict[str, str]],
    provider: str,
    model: str,
) -> None:
    """
    Bonus Deneyi: Aynı promptu iki kez çalıştırarak temperature=0.0 ve temperature=0.9
    ayarlarının tutarlılık/rastgelelik üzerindeki etkisini ölçer.
    """
    template = load_prompt_template(prompt_id)
    expect_json = PROMPT_METADATA[prompt_id]["json_modu"]
    records: list[dict[str, Any]] = []

    for temp in (0.0, 0.9):
        print(f"\n=== Temperature Tekrar Testi | Prompt: {prompt_id} | temp={temp} (2 koşu) ===")
        same_label_count = 0
        same_raw_count = 0

        for item in dataset:
            full_prompt = template.replace("{eposta}", item["metin"])
            # Rastgeleliği gerçekçi görmek için seed=None ile iki bağımsız çağrı yapılır
            raw_1, _ = call_llm(full_prompt, provider=provider, model=model, temperature=temp, seed=None)
            raw_2, _ = call_llm(full_prompt, provider=provider, model=model, temperature=temp, seed=None)

            lbl_1, _, _ = parse_response(raw_1, expect_json=expect_json)
            lbl_2, _, _ = parse_response(raw_2, expect_json=expect_json)

            same_lbl = lbl_1 == lbl_2
            same_raw = raw_1.strip() == raw_2.strip()
            same_label_count += int(same_lbl)
            same_raw_count += int(same_raw)

            print(
                f"  [{item['id']}] Koşu1={lbl_1:<8} | Koşu2={lbl_2:<8} | "
                f"Etiket Aynı={'Evet' if same_lbl else 'Hayır'} | "
                f"Metin Birebir Aynı={'Evet' if same_raw else 'Hayır'}"
            )
            records.append(
                {
                    "prompt_id": prompt_id,
                    "model": f"{provider}/{model}",
                    "temperature": temp,
                    "ornek_id": item["id"],
                    "dogru_etiket": item["dogru_etiket"],
                    "kosu1_tahmin": lbl_1,
                    "kosu2_tahmin": lbl_2,
                    "etiket_ayni_mi": "Evet" if same_lbl else "Hayır",
                    "metin_ayni_mi": "Evet" if same_raw else "Hayır",
                    "kosu1_ham": raw_1.replace("\r", " ").replace("\n", " "),
                    "kosu2_ham": raw_2.replace("\r", " ").replace("\n", " "),
                }
            )

        print(
            f"--> temp={temp} Özet: Etiket tutarlılığı = {same_label_count}/{len(dataset)}, "
            f"Birebir metin tutarlılığı = {same_raw_count}/{len(dataset)}"
        )

    fields = [
        "prompt_id",
        "model",
        "temperature",
        "ornek_id",
        "dogru_etiket",
        "kosu1_tahmin",
        "kosu2_tahmin",
        "etiket_ayni_mi",
        "metin_ayni_mi",
        "kosu1_ham",
        "kosu2_ham",
    ]
    with TEMP_TEST_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

    print(f"\nKaydedildi: {TEMP_TEST_PATH}")


def resolve_provider_and_model(args: argparse.Namespace) -> tuple[str, str]:
    provider = (args.provider or os.getenv("LLM_PROVIDER", "ollama")).strip().lower()
    default_models = {
        "ollama": os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        "openai": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "groq": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        "gemini": os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
    }
    model = (args.model or default_models.get(provider, "qwen2.5:3b")).strip()
    return provider, model


def main() -> None:
    load_dotenv(BASE_DIR / ".env")

    parser = argparse.ArgumentParser(description="Prompt Mühendisliği Atölyesi deney çalıştırıcısı")
    parser.add_argument("--prompt", choices=list(PROMPT_METADATA.keys()), help="Tek bir prompt dosyasını test et")
    parser.add_argument("--all", action="store_true", help="Mevcut tüm promptları sırayla test et")
    parser.add_argument("--temp-test", action="store_true", help="Temperature (0.0 vs 0.9) tekrarlanabilirlik testi")
    parser.add_argument("--provider", choices=["ollama", "openai", "groq", "gemini"], help="LLM sağlayıcısı")
    parser.add_argument("--model", help="Kullanılacak model adı")
    parser.add_argument("--temperature", type=float, default=0.0, help="Ana deney için temperature değeri")
    args = parser.parse_args()

    provider, model = resolve_provider_and_model(args)
    dataset = load_dataset()

    if args.temp_test:
        target = args.prompt or "04_formatli"
        run_temperature_test(target, dataset, provider=provider, model=model)
        return

    if args.prompt:
        rows = run_single_prompt(args.prompt, dataset, provider=provider, model=model, temperature=args.temperature)
        upsert_details_and_summary(rows)
        return

    if args.all:
        all_rows: list[dict[str, Any]] = []
        for pid in PROMPT_METADATA:
            if (PROMPTS_DIR / f"{pid}.txt").exists():
                all_rows.extend(
                    run_single_prompt(pid, dataset, provider=provider, model=model, temperature=args.temperature)
                )
        if not all_rows:
            raise SystemExit("Çalıştırılacak prompt dosyası bulunamadı.")
        upsert_details_and_summary(all_rows)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
