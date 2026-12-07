from contextlib import closing
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from study_io import RAW, database, publish, query


def purchases():
    with closing(load_workbook(RAW / "online_retail_II.xlsx", read_only=True, data_only=True)) as book:
        for name in ("Year 2009-2010", "Year 2010-2011"):
            rows = book[name].values
            keys = next(rows)
            for values in rows:
                row = dict(zip(keys, values))
                customer = str(row["Customer ID"] or "").strip()
                if (customer and not str(row["Invoice"]).strip().upper().startswith("C")
                        and row["Quantity"] > 0 and row["Price"] > 0):
                    day = row["InvoiceDate"]
                    yield customer, day.year * 12 + day.month - 1


def month_label(index):
    return f"{index//12:04d}-{index%12+1:02d}"


def main():
    with TemporaryDirectory() as tmp:
        with closing(database(tmp)) as db:
            db.execute("CREATE TABLE purchases(customer TEXT, month INTEGER, PRIMARY KEY(customer, month)) WITHOUT ROWID")
            db.executemany("INSERT OR IGNORE INTO purchases VALUES (?,?)", purchases())
            rows = query(db)
    if not rows:
        raise ValueError("No qualifying purchases")
    sizes = {r["cohort"]: r["size"] for r in rows}
    counts = {(r["cohort"],r["age"]): r["active"] for r in rows}
    end = max(c+a for c,a in counts) - 1
    cohorts = sorted(c for c in sizes if c <= end)
    eligible = [c for c in cohorts if c < end]
    if not eligible:
        raise ValueError("Need multiple completed months for follow-up")
    ages = range(end - cohorts[0] + 1)
    points = [[a,y,round(100*counts.get((c,a),0)/sizes[c],1)]
              for y,c in enumerate(cohorts) for a in ages if c+a <= end]
    weakest = min(eligible, key=lambda c: counts.get((c,1),0)/sizes[c])
    retained = sum(counts.get((c,1),0) for c in eligible)
    first = sum(sizes[c] for c in eligible)
    publish([("First-purchase cohorts",len(cohorts)),("Customers in shown cohorts",f"{sum(sizes[c] for c in cohorts):,}"),
             ("Bought again next month",f"{100*retained/first:.1f}%")],
            dict(kind="heatmap", labels=[month_label(c) for c in cohorts],
                 ages=[str(a) for a in ages], points=points, unit="%"),
            [f"Inspect the purchase mix in {month_label(weakest)}, where {counts.get((weakest,1),0):,} of {sizes[weakest]:,} customers returned the next month.",
             f"Check later purchases for the {first-retained:,} customers who skipped the next month across eligible cohorts.",
             f"Check prior history for the {sizes[cohorts[0]]:,} customers in the earliest cohort. Their true first purchase may predate the export."])


if __name__ == "__main__":
    main()
