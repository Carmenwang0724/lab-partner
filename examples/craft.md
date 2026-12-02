# Craft

Real output from testing, unedited. The researcher wrote in English.

---

**Researcher:** My experiment folder now has about 200 runs, each with its own config.yaml and results.json, and I keep writing one-off pandas scripts to compare them. craft?

**Claude:**

Craft: 200 run folders, one table.

- **Problem class:** run aggregation. Every fact you compare is already on disk. What's missing is one table with one row per run, so that each comparison becomes a query instead of a new parser.
- **Usual playbook:** write one `collect_runs.py`. It walks `runs/*/` and loads each `config.yaml`, flattening it with `pd.json_normalize` (nested keys become columns like `optim.lr`). It adds the `results.json` fields, keys the row by run directory, and writes `runs.parquet`. Rerun it whenever runs land; the folders stay the source of truth. Comparisons then become `groupby` / `pivot_table`, or DuckDB SQL on the Parquet file.
- **Why this tool here:** the lighter option is what you do now. Its cost is that every one-off script re-parses the YAML and re-decides which keys matter. The heavier option is MLflow or W&B. That means logging calls in your training code plus a backfill of 200 runs, which pays off once runs come from several machines or people, or you want live curves during training.
- **Watch for:** keys you added to the config later are NaN in older runs. pandas `groupby` drops NaN keys by default, so those runs vanish from the comparison with no error. Backfill each new key with the default the code used before the key existed.

Want me to write `collect_runs.py` for your folder? Tell me where it lives.
