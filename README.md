# When do retail customers buy again?

Public Benchmark Case Study

## Dataset and licence

[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

Licence: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Attribution: Daqing Chen, Online Retail II, UCI Machine Learning Repository. Changes: deduplicated customer-month activity, grouped first observed purchases and calculated repeat-purchase percentages.

Download [online+retail+ii.zip](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip) and extract `online_retail_II.xlsx` to `data/raw/online_retail_II.xlsx`. Both year sheets are required.

## Analysis

Read both years, exclude cancellations, unidentified customers and nonpositive quantities or prices, and count each customer once per purchase month. Group customers by their first observed purchase and divide each later month’s buyers by that original cohort size.

Calendar offsets span the available completed months. Month zero includes all initial buyers. A later observed month without a purchase is zero; future cells are absent. The final partial source month is excluded. The month-one KPI pools only cohorts with a complete month of follow-up.

## Run

Use Python 3.10+ from this study directory. Install dependencies once with `python -m pip install -r requirements.txt`.

```powershell
python analysis.py
```

## Results

The committed JSON is in sample mode. A successful source run writes `src/data/case-studies/customer-retention-cohort.json` in the website. Rebuild the site to display measured results. The fixture suite uses a temporary website and leaves the portfolio in sample mode.
