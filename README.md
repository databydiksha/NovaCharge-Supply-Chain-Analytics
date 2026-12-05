# NovaCharge Energy – Supply Chain Analytics Case Study

End-term case study for **MBA542B Supply Chain Analytics**, CHRIST (Deemed to be University), Pune Lavasa Campus.

**Diksha Pandey** · 25121016 · 5 MBA BA PLC · Submitted to Dr. Mangesh

NovaCharge Energy makes lithium-ion battery packs for electric two-wheelers in Pune and Chennai. In Q3 FY2026, port congestion in Shanghai and new Chinese graphite licensing stopped the Chennai plant for nine days (₹60 crore of lost sales), while the rupee fell 6%. This project analyses the supply chain and builds a data-driven plan to make it visible, resilient and green.

![Optimal shipping plan](charts/16_lp_network.png)

## What the analysis covers

| Case task | What was done |
|---|---|
| 1. Analytics foundation | Four flows and their problems, descriptive / predictive / prescriptive analytics, 8 KPIs with targets, cash-to-cash cycle |
| 2. Suppliers and risk | Kraljic segmentation, reliability-adjusted supplier cost, sourcing-mix LP, supplier scorecard, CPFR, bottleneck, Lean / Agile / Six Sigma |
| 3. Optimisation | Shipping linear program, Chennai capacity sensitivity, 625-scenario capacity sweep, warehouse site scoring with weight robustness, Clarke–Wright routing heuristic |
| 4. Global strategy | Time-to-survive vs time-to-recover stress test, 10,000-year Monte Carlo simulation, currency hedge analysis, speculative / hedge / flexible strategies |
| 5. Technology | 18-month roadmap (barcodes, RFID, IoT, AI, control tower, blockchain, digital twin) and a 90-day plan |

## Key findings

- **Half of the margin fall is the rupee:** a 6% fall on unhedged dollar imports costs about ₹38 crore (2.1 of the 4 lost margin points).
- **The cheapest supplier is the most expensive:** C1's cost index of 100 becomes 137 once its 73% OTIF is priced in. Cutting China from 65% to 45% lowers the reliability-adjusted cost.
- **Optimal shipping costs ₹40.4 lakh a month**, 21% less than a simple split. If Chennai falls to 4,000 packs, cost rises only 8.4% but spare capacity drops to zero. Shadow price of Chennai capacity: ₹170 per pack.
- **Hyderabad** is the best fourth warehouse and wins under 78% of all possible weightings.
- **The biggest hidden risk is Taiwanese BMS chips**, not Chinese cells.
- The proposed strategy cuts expected yearly loss from **₹55 crore to ₹20 crore** and releases about **₹262 crore** of working capital.

## Repository contents

```
NovaCharge_SCA_Analysis.ipynb   Colab notebook with all code, outputs and charts
novacharge_analysis.py          The same code as one script
charts/                         All 27 charts (PNG)
docs/                           Report (Word) and presentation (PowerPoint)
requirements.txt                Python libraries used
```

## How to run

**Google Colab (easiest):** open `NovaCharge_SCA_Analysis.ipynb` in Colab and choose *Runtime → Run all*. No installs are needed.

**On your own computer:**

```
pip install -r requirements.txt
python novacharge_analysis.py
```

Charts are saved to a `charts/` folder. A full run takes about a minute.

## Data and assumptions

All inputs come from the case exhibits (shipping costs, capacities, demand, warehouse sites, supplier data) and the case text. Where the case gives no figure – for example the value of imports, recovery times, disruption rates or dealer locations for the routing test – a clearly stated assumption is used. Every assumption is listed in Appendix A of the report, and charts built on simulated data are labelled as simulated.

## Tools

Python · pandas · NumPy · SciPy (`linprog`, HiGHS solver) · Matplotlib · Google Colab
