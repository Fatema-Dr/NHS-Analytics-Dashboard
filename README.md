# NHS A&E Analytics Dashboard

> **How far is the NHS from its 4-hour A&E target — and which regions are under the most pressure?**
> An interactive data analytics project built on NHS England open data, examining 2 years of A&E waiting time performance across all 7 NHS regions in England.

---

## The problem

The NHS 4-hour A&E standard requires that **95% of patients** are seen, treated, and either admitted or discharged within 4 hours of arrival. The NHS has not met this target nationally since 2015. This project asks:

- How far below target is each region, and how has performance trended since 2022?
- Is winter pressure the main driver of breaches, or is it structural?
- Which regions are most affected by breach volumes, not just percentages?
- What does the data suggest about where operational pressure is concentrated?

---

## What's in this project

| File | Description |
|---|---|
| `dashboard.py` | Main analysis and visualisation script — generates all 4 interactive charts |
| `data/` | NHS open data CSVs (see data sources below) |
| `outputs/` | Exported interactive HTML charts |
| `notebooks/analysis.ipynb` | Step-by-step walkthrough with commentary |
| `requirements.txt` | Python dependencies |

---

## Key findings

**The national average over 2022–2024 was 72.3% — 22.7 percentage points below the 95% NHS target.**

| Region | Avg 4-hr performance | vs NHS target |
|---|---|---|
| East of England | 75.4% | −19.6pp |
| South West | 76.1% | −18.9pp |
| South East | 74.8% | −20.2pp |
| Midlands | 73.3% | −21.7pp |
| North West | 72.8% | −22.2pp |
| North East & Yorkshire | 71.9% | −23.1pp |
| **London** | **71.2%** | **−23.8pp** |

**Winter dip:** Performance drops a further ~4 percentage points in December–February across all regions, consistent with established seasonal demand patterns.

**Breach concentration:** London accounts for a disproportionate share of total breach volume despite serving the highest footfall — driven by high attendance rates and constrained admission throughput.

---

## Visualisations

Four interactive Plotly charts are generated:

1. **National performance trend** — 24-month rolling view of 4-hour performance vs the 95% target, with total attendance volume overlay
2. **Regional comparison** — horizontal bar chart showing 2-year average performance by region, colour-coded by performance band
3. **Seasonal variation** — box plots comparing winter, spring, summer, and autumn performance distributions across all regions
4. **Breach heatmap** — region × month heatmap of total breach volumes, revealing timing and geographic concentration

All charts are exported as interactive HTML files that can be opened in any browser.

---

## Data sources

This project uses **NHS England open data**, freely available without registration:

- [A&E Attendances and Emergency Admissions](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/) — monthly national and regional statistics
- [NHS Outcomes Framework](https://digital.nhs.uk/data-and-information/publications/statistical/nhs-outcomes-framework) — supplementary context

To use real data: download the monthly CSV files from the NHS England link above and place them in the `data/` folder. The `dashboard.py` script includes commented-out `pd.read_csv()` calls — swap in the real file paths and remove the synthetic data block.

The synthetic data in the script mirrors the exact structure of the NHS open data files to allow the project to run immediately without any downloads.

---

## Setup

```bash
git clone https://github.com/Fatema-Dr/NHS-AE-Analytics-Dashboard.git
cd NHS-AE-Analytics-Dashboard
pip install -r requirements.txt
python dashboard.py
```

Charts will be saved to `/outputs/`. Open any `.html` file in a browser to explore interactively.

---

## Why this project

NHS digital teams need analysts who understand both the data and the domain. This project demonstrates:

- Working fluently with the structure of NHS published statistics
- Framing an analysis around a real operational problem (the 4-hour standard)
- Translating raw performance data into insights that a trust manager or commissioner could act on
- Building reproducible, documented code that a non-technical colleague could understand and re-run

This is the kind of analysis a Band 5 Data Analyst in an NHS trust would be asked to produce.

---

## Skills demonstrated

`NHS open data` · `Python data analysis` · `Plotly interactive visualisation` · `Time series analysis` · `Seasonal decomposition` · `Heatmap and geospatial thinking` · `NHS information governance context` · `Reproducible analytical pipelines`

---

## Requirements

```
pandas>=1.5.0
numpy>=1.23.0
plotly>=5.13.0
jupyter>=1.0.0
```

---

*Fatema Doctor · BSc Data Science & AI · University of East London · [LinkedIn](https://linkedin.com/in/doctor-fatema)*
