"""Smoke-test every page of the Streamlit app headlessly.

Streamlit renders page bodies over a websocket, so an HTTP 200 on / proves
nothing. AppTest actually executes the script and surfaces exceptions.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest

PAGES = [
    "Overview",
    "Data Explorer",
    "Feature Selection",
    "Model Performance",
    "SHAP & Ablation",
    "Risk Calculator",
]

failures = []

for page in PAGES:
    at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=180)
    at.run()
    if at.exception:
        failures.append((page, "initial load", str(at.exception[0].value)[:400]))
        print(f"FAIL  {page:<20} initial load: {at.exception[0].value}")
        continue

    at.sidebar.radio[0].set_value(page).run()
    if at.exception:
        failures.append((page, "render", str(at.exception[0].value)[:400]))
        print(f"FAIL  {page:<20} {at.exception[0].value}")
        continue

    n_err = len(at.error)
    detail = f"{len(at.dataframe)} tables, {len(at.metric)} metrics, {len(at.markdown)} md blocks"
    flag = f"  [{n_err} st.error shown]" if n_err else ""
    print(f"OK    {page:<20} {detail}{flag}")
    for e in at.error:
        print(f"        st.error -> {e.value[:200]}")

# Exercise the interactive widgets on the two pages that have them.
print("\n--- interaction checks ---")

at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=180)
at.run()
at.sidebar.radio[0].set_value("Feature Selection").run()
if at.selectbox:
    at.selectbox[0].set_value("Loss_Given_Default").run()
    status = "FAIL" if at.exception else "OK  "
    print(f"{status}  Feature Selection -> switch target to LGD")
    if at.exception:
        failures.append(("Feature Selection", "switch target", str(at.exception[0].value)[:400]))

at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=180)
at.run()
at.sidebar.radio[0].set_value("Model Performance").run()
target_radio = next((r for r in at.radio if r.label == "Target"), None)
if target_radio is not None:
    target_radio.set_value("LGD").run()
    status = "FAIL" if at.exception else "OK  "
    print(f"{status}  Model Performance -> switch to LGD")
    if at.exception:
        failures.append(("Model Performance", "switch target", str(at.exception[0].value)[:400]))

at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=180)
at.run()
at.sidebar.radio[0].set_value("SHAP & Ablation").run()
target_radio = next((r for r in at.radio if r.label == "Target"), None)
if target_radio is not None:
    target_radio.set_value("LGD").run()
    status = "FAIL" if at.exception else "OK  "
    print(f"{status}  SHAP & Ablation -> switch to LGD")
    if at.exception:
        failures.append(("SHAP & Ablation", "switch target", str(at.exception[0].value)[:400]))

at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=180)
at.run()
at.sidebar.radio[0].set_value("Risk Calculator").run()
if at.exception:
    failures.append(("Risk Calculator", "load", str(at.exception[0].value)[:400]))
else:
    def readout(app):
        """Values now live in custom HTML tiles, not st.metric — parse them out."""
        blob = " ".join(m.value for m in app.markdown)
        el = re.search(r'cr-hero-value">\$([\d,]+)<', blob)
        pct = re.findall(r'cr-tile-value">([\d.]+)%<', blob)
        return {"EL": el.group(1) if el else None,
                "PD": pct[0] if len(pct) > 0 else None,
                "LGD": pct[1] if len(pct) > 1 else None}

    before = readout(at)
    print(f"OK    Risk Calculator -> {before}")
    if None in before.values():
        failures.append(("Risk Calculator", "readout", f"could not parse tiles: {before}"))
        print("FAIL  Risk Calculator -> could not parse PD/LGD/EL from rendered tiles")
    if at.slider:
        s = at.slider[0]
        s.set_value(float(s.max)).run()
        if at.exception:
            failures.append(("Risk Calculator", "move slider", str(at.exception[0].value)[:400]))
            print(f"FAIL  Risk Calculator -> slider: {at.exception[0].value}")
        else:
            after = readout(at)
            print(f"OK    Risk Calculator -> slider to max: {after}")
            if after["PD"] == before["PD"]:
                failures.append(("Risk Calculator", "live scoring",
                                 "moving the top PD driver did not change PD"))
                print("FAIL  Risk Calculator -> PD did not respond to its driver")
            if after["LGD"] != before["LGD"]:
                failures.append(("Risk Calculator", "disjoint sets",
                                 f"moving a PD driver changed LGD: {before['LGD']} -> {after['LGD']}"))
                print("FAIL  Risk Calculator -> a PD driver moved LGD (sets should be disjoint)")

print("\n" + "=" * 60)
if failures:
    print(f"{len(failures)} FAILURE(S):")
    for page, stage, msg in failures:
        print(f"  {page} / {stage}: {msg}")
    sys.exit(1)
print("All pages and interactions passed.")
