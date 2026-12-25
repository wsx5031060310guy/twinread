# CSV: `02134` and `NA`

[`stores.csv`](stores.csv) has a ZIP code with a leading zero and the region code `NA` (North America). From this folder:

```bash
uvx csv-twinread==0.2.1 stores.csv
```

**What differs:** pandas reads `02134` as the number `2134` and `NA` as a missing value. DuckDB keeps both as text.

**What goes wrong:** joins on the ZIP code find no match, address labels are printed with four digits, and `groupby("region")` leaves out every North American store. No error is raised.

**Fix:** set the types and the missing-value markers yourself in the reader you keep.

```python
pd.read_csv("stores.csv", dtype={"zip": str}, keep_default_na=False, na_values=[""])
duckdb.read_csv("stores.csv", dtype={"zip": "VARCHAR"})
```

csv-twinread compares default reads only, so it still reports this file after you fix your code.
