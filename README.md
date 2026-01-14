# VIN Lookup Utility

This repo now includes a lightweight VIN decoding utility that can be wired to a Gulf-region data provider while still falling back to the NHTSA vPIC decoder for global coverage.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python vin_lookup.py MHKEF8BF4NK029135 --region gulf --pretty
```

## Gulf-market data source

To wire in a Gulf-region VIN provider (for example, a paid service), set the `REGIONAL_VIN_API_URL` environment variable. The tool will call the URL with the `{vin}` placeholder replaced by the requested VIN.

```bash
export REGIONAL_VIN_API_URL="https://your-provider.example.com/v1/vin/{vin}"
python vin_lookup.py MHKEF8BF4NK029135 --region gulf --pretty
```

If the regional API is not configured or returns an error, the script automatically falls back to the public NHTSA decoder so you still get manufacturer, make, model, and vehicle type data.

## Output fields

The script returns JSON with:

- `vin`
- `manufacturer`
- `make`
- `model`
- `model_year`
- `vehicle_type`
- `body_class`
- `plant_country`
- `wmi`, `vds`, `vis`
- `source`

These fields map directly to the example you provided (VIN, WMI/VDS/VIS, manufacturer, brand, model). If you plug in a regional provider, you can extend the JSON payload to include paid report data such as Gulf-market trims, spec sheets, or valuation.
