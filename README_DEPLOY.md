# AmberGhost Research Publication & Streamlit Community Cloud Deployment Guide

## 1. Repository Structure for Permanent Streamlit Link

Place the following files in the root of your GitHub repository (public or private):

```
amberghost-dashboard/
├── amberghost_custom_dashboard.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── uess_isel_escalation_and_audit_findings.md
├── amber_ghost_unique.xlsx
├── baseline.xlsx
├── isel.xlsx
├── lac.xlsx
├── telemetry_combined.xlsx
├── uess.xlsx
├── vk.xlsx
├── ontology/          # Optional (CSV dimension files; dashboard also runs if omitted)
└── telemetry/         # Optional (raw CSVs; dashboard falls back to telemetry_combined.xlsx)

```

> **Note on file sizes:** `telemetry_combined.xlsx` is \~11.1 MB, well below GitHub's 100 MB per-file limit, so no Git LFS configuration is required.

## 2. Deploy to Streamlit Community Cloud (Permanent URL)

1. Push the repository folder above to GitHub:

   ```
   git init
   git add amberghost_custom_dashboard.py requirements.txt .streamlit/config.toml \
           uess_isel_escalation_and_audit_findings.md *.xlsx
   git commit -m "Publish AmberGhost dashboard and research findings"
   git branch -M main
   git remote add origin https://github.com/<your-username>/amberghost-dashboard.git
   git push -u origin main
   
   ```

2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with your GitHub account.

3. Click **Create app** -> **Yup, I have an app**:

   * **Repository:** `<your-username>/amberghost-dashboard`

   * **Branch:** `main`

   * **Main file path:** `amberghost_custom_dashboard.py`

   * **App URL (custom subdomain):** e.g. `amberghost-dashboard` -> produces `https://amberghost-dashboard.streamlit.app`

4. Click **Deploy!** — Streamlit Cloud will install the packages in `requirements.txt` and serve the dashboard at your permanent link.

## 3. Local Verification Command

From your `.venv` on macOS/Linux:

```
python3 -m streamlit run amberghost_custom_dashboard.py

```

## 4. Note on `SSEMS.pdf`

`SSEMS.pdf` (read-only PDF in this bundle) still uses `GSNM` in its table headers (`GSNM Active Military Campaigns...`, `GSNM Adversarial Threat Vectors...`, etc.). If you are including `SSEMS.pdf` as an appendix in the final publication, update those LaTeX section headers from `GSNM` to `SSEMS` and recompile.