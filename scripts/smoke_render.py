"""Check the deployment candidate without writes to the research warehouse."""

import argparse
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from scripts.prepare_render_release import NoRedirect


def require(condition, description):
    if not condition:
        raise ValueError(description)


def verify(base_url, admin_key):
    parts = urlsplit(base_url)
    loopback = parts.hostname in {"localhost", "127.0.0.1", "::1"}
    require(
        (parts.scheme == "https" or (loopback and parts.scheme == "http"))
        and bool(parts.hostname) and parts.username is None
        and not parts.query and not parts.fragment and parts.path in {"", "/"},
        "Gunakan origin HTTPS, atau HTTP loopback untuk uji lokal.",
    )
    opener = build_opener(NoRedirect)

    def request(path, status=200, payload=None, key=None):
        headers = {"Accept": "application/json"}
        if key is not None:
            headers["X-API-Key"] = key
        if payload is not None:
            headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode() if payload is not None else None
        try:
            with opener.open(Request(base_url.rstrip("/") + path, headers=headers, data=data), timeout=25) as result:
                require(result.status == status, f"{path} seharusnya HTTP {status}.")
                return json.load(result)
        except HTTPError as error:
            require(error.code == status, f"{path} mendapat HTTP {error.code}, seharusnya {status}.")
            return None
        except URLError:
            raise ValueError(f"{path} tidak dapat dijangkau.") from None

    production = "Gradient Boosting (Tuned)"
    health = request("/api/health")
    require(health["database_records"] == 557 and health["best_algorithm"] == production, "Health atau model aktif berbeda.")

    public = request("/api/data")
    require(not public["records"] and all(not table["rows"] for table in public["star_schema"].values()),
            "Data publik mengirim baris warehouse.")
    evaluation = public["evaluation"]
    require(evaluation["n_test"] == 105 and "by_model" not in evaluation, "Kontrak evaluasi agregat berbeda.")
    aggregates = evaluation["aggregates_by_model"]
    require(len(aggregates) == 4 and production in aggregates, "Agregat empat model tidak lengkap.")
    for model in aggregates.values():
        bins = model["actual_vs_pred_bins"]
        require(sum(group["n"] for group in bins) == 105 and
                all(group["n"] >= 10 and group["actual_mean_rp"] % 5000 == 0
                    and group["predicted_mean_rp"] % 5000 == 0 for group in bins),
                "Agregat holdout melampaui batas kebijakan.")
    require(not request("/api/warehouse?table=fact_sewa_kos")["rows"], "Warehouse publik mengirim detail.")
    require(not request("/api/issue44/data")["records"], "Endpoint audit publik mengirim detail.")
    summary = request("/api/summary")
    filtered = request("/api/summary?kecamatan=Balige&harga_min=500000")
    overlapping = request("/api/summary?kecamatan=Balige&harga_min=500001")
    require(summary["total_data"] == 557 and filtered == overlapping and filtered["suppressed"]
            and all(value is None for value in filtered["price_statistics"].values()),
            "Ringkasan publik masih dapat mengungkap hasil filter rinci.")
    storytelling = request("/api/storytelling")
    require(len(storytelling["key_findings"]) == 5 and bool(storytelling["district_summary"])
            and all(group["count"] >= 10 for group in storytelling["district_summary"]),
            "Storytelling kosong atau menampilkan kelompok kecil.")

    alternate = "Ridge Regression (L2 Tuned)"
    sample = {"algorithm": alternate, "actual_monthly_rp": 700000}
    for path, payload in (("/api/predict", sample), ("/api/simulate", {**sample, "upgrades": ["is_ac"]})):
        response = request(path, payload=payload)
        fairness = response["fair_price_evaluation"]
        require(response["selected_algorithm"] == alternate and response["reference_algorithm"] == production
                and fairness["reference_model"] == production and fairness["threshold_persen"] == 6.0,
                "Referensi kewajaran tidak mengikuti manifest.")
        request(path, status=400, payload={**sample, "actual_monthly_rp": -1})
    require(response["simulation_algorithm"] == alternate, "Estimasi upgrade memakai model berbeda.")

    request("/api/evaluation/holdout", status=401)
    invalid_key = admin_key + "-invalid"
    request("/api/evaluation/holdout", status=401, key=invalid_key)
    private = request("/api/evaluation/holdout", key=admin_key)
    require(private["evaluation"]["privacy_mode"] == "individual_authorized",
            "Evaluasi internal gagal untuk admin berizin.")
    request("/api/run-etl", status=401, payload={})
    request("/api/kos", status=401, payload={})
    request("/data/split_ids_ablation.csv", status=404)
    request("/data/tobakost_survey_warehouse.db", status=404)
    print("Smoke lulus: kesehatan, kontrol akses, prediksi, simulator, dan agregat publik.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_url")
    args = parser.parse_args()
    try:
        admin_key = os.environ.get("TOBAKOST_ADMIN_API_KEY")
        require(bool(admin_key), "Masukkan secret admin di environment proses uji.")
        verify(args.base_url, admin_key)
    except (KeyError, ValueError, TimeoutError) as error:
        parser.exit(1, f"Smoke gagal: {error}\n")


if __name__ == "__main__":
    main()
