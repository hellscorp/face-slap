#!/usr/bin/env python3
import argparse
import json
import os
import sys
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

NHTSA_VPIC_URL = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVin/{vin}?format=json"


@dataclass
class VinReport:
    vin: str
    manufacturer: Optional[str] = None
    make: Optional[str] = None
    model: Optional[str] = None
    model_year: Optional[str] = None
    vehicle_type: Optional[str] = None
    body_class: Optional[str] = None
    plant_country: Optional[str] = None
    wmi: Optional[str] = None
    vds: Optional[str] = None
    vis: Optional[str] = None
    source: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "vin": self.vin,
            "manufacturer": self.manufacturer,
            "make": self.make,
            "model": self.model,
            "model_year": self.model_year,
            "vehicle_type": self.vehicle_type,
            "body_class": self.body_class,
            "plant_country": self.plant_country,
            "wmi": self.wmi,
            "vds": self.vds,
            "vis": self.vis,
            "source": self.source,
        }


def parse_vin_segments(vin: str) -> Dict[str, str]:
    vin = vin.strip().upper()
    return {
        "wmi": vin[:3] if len(vin) >= 3 else "",
        "vds": vin[3:9] if len(vin) >= 9 else "",
        "vis": vin[9:] if len(vin) > 9 else "",
    }


def nhtsa_decode(vin: str, timeout_s: int = 10) -> VinReport:
    url = NHTSA_VPIC_URL.format(vin=vin)
    response = requests.get(url, timeout=timeout_s)
    response.raise_for_status()
    payload = response.json()
    results = {item.get("Variable"): item.get("Value") for item in payload.get("Results", [])}
    segments = parse_vin_segments(vin)
    return VinReport(
        vin=vin,
        manufacturer=results.get("Manufacturer"),
        make=results.get("Make"),
        model=results.get("Model"),
        model_year=results.get("Model Year"),
        vehicle_type=results.get("Vehicle Type"),
        body_class=results.get("Body Class"),
        plant_country=results.get("Plant Country"),
        wmi=segments.get("wmi"),
        vds=segments.get("vds"),
        vis=segments.get("vis"),
        source="NHTSA vPIC",
    )


def regional_decode(vin: str, timeout_s: int = 10) -> VinReport:
    url_template = os.environ.get("REGIONAL_VIN_API_URL")
    if not url_template:
        raise RuntimeError(
            "REGIONAL_VIN_API_URL is not set. Provide a regional VIN API endpoint like "
            "https://example.com/vin/{vin}."
        )
    url = url_template.format(vin=vin)
    response = requests.get(url, timeout=timeout_s)
    response.raise_for_status()
    payload = response.json()
    segments = parse_vin_segments(vin)
    return VinReport(
        vin=vin,
        manufacturer=payload.get("manufacturer"),
        make=payload.get("make"),
        model=payload.get("model"),
        model_year=payload.get("model_year"),
        vehicle_type=payload.get("vehicle_type"),
        body_class=payload.get("body_class"),
        plant_country=payload.get("plant_country"),
        wmi=payload.get("wmi") or segments.get("wmi"),
        vds=payload.get("vds") or segments.get("vds"),
        vis=payload.get("vis") or segments.get("vis"),
        source=payload.get("source", "Regional API"),
    )


def build_report(vin: str, region: str, timeout_s: int) -> VinReport:
    if region == "gulf":
        try:
            return regional_decode(vin, timeout_s=timeout_s)
        except Exception as exc:
            print(
                "Regional lookup unavailable or failed; falling back to global decode. "
                f"Reason: {exc}",
                file=sys.stderr,
            )
    return nhtsa_decode(vin, timeout_s=timeout_s)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Decode a VIN and return market-aware vehicle details."
    )
    parser.add_argument("vin", help="17-character VIN")
    parser.add_argument(
        "--region",
        default="global",
        choices=["global", "gulf"],
        help="Target market for the report (global or gulf).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="Timeout for API requests in seconds (default: 10).",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print the JSON output.",
    )
    args = parser.parse_args()

    report = build_report(args.vin, args.region, args.timeout)
    output = report.to_dict()
    if args.pretty:
        print(json.dumps(output, indent=2, sort_keys=True))
    else:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
