"""Live NAV fetch utilities.

This module contains a small helper to fetch NAV histories from the public
`mfapi.in` API and persist them to `data/raw/` for downstream processing.

Logs are printed for status; network and parsing errors are surfaced as
informative messages and the function returns False on failure.
"""

import os
import requests
from typing import Dict

import pandas as pd


SCHEME_CONFIG: Dict[str, str] = {
    "125497": "125497",
    "SBI Bluechip": "119551",
    "ICICI Bluechip": "120503",
    "Nippon Large Cap": "118632",
    "Axis Bluechip": "119092",
    "Kotak Bluechip": "120841",
}


def get_project_root() -> str:
    """Return the project root directory path."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def get_raw_dir() -> str:
    """Return `data/raw` path creating it if necessary."""
    raw_dir = os.path.join(get_project_root(), "data", "raw")
    os.makedirs(raw_dir, exist_ok=True)
    return raw_dir


def build_output_filename(scheme_label: str, scheme_code: str) -> str:
    """Create a filesystem-safe filename for a scheme's NAV history CSV."""
    safe_label = scheme_label.replace(" ", "_").replace("/", "_").replace("-", "_")
    return f"{safe_label}_{scheme_code}_nav_history.csv"


def fetch_nav_history(scheme_label: str, scheme_code: str) -> bool:
    """Fetch NAV history for a scheme and save to `data/raw/`.

    Parameters:
        scheme_label: Human-readable label for logging.
        scheme_code: Numeric scheme code used by the API.

    Returns:
        True on success, False on failure.
    """
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"Fetching {scheme_label} ({scheme_code}) from {url}")

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"ERROR: Network request failed for {scheme_label}: {exc}")
        return False

    try:
        payload = response.json()
    except ValueError as exc:
        print(f"ERROR: Failed to parse JSON for {scheme_label}: {exc}")
        return False

    if not isinstance(payload, dict) or "data" not in payload:
        print(f"ERROR: Unexpected API response format for {scheme_label}")
        return False

    nav_data = payload.get("data")
    if not isinstance(nav_data, list) or not nav_data:
        print(f"ERROR: NAV history not found or empty for {scheme_label}")
        return False

    df = pd.DataFrame(nav_data)
    if df.empty:
        print(f"ERROR: Converted NAV data to empty DataFrame for {scheme_label}")
        return False

    output_path = os.path.join(get_raw_dir(), build_output_filename(scheme_label, scheme_code))

    try:
        df.to_csv(output_path, index=False)
    except Exception as exc:
        print(f"ERROR: Failed to save CSV for {scheme_label}: {exc}")
        return False

    print(f"SUCCESS: Saved NAV history to {output_path}")
    return True


def main() -> None:
    """Fetch NAV histories for configured schemes and print a summary."""
    results = {}
    for scheme_label, scheme_code in SCHEME_CONFIG.items():
        label = scheme_label if scheme_label != scheme_code else f"Scheme {scheme_code}"
        success = fetch_nav_history(label, scheme_code)
        results[scheme_code] = success

    print("\n=== NAV API Fetch Status ===")
    for code, success in results.items():
        status = "Success" if success else "Failure"
        print(f"{code}: {status}")

    failures = [code for code, ok in results.items() if not ok]
    if failures:
        print(f"NAV fetch completed with failures for {len(failures)} scheme(s).")
        raise SystemExit(1)
    print("NAV fetch completed for all configured schemes.")


if __name__ == "__main__":
    main()
