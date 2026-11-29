import csv
import io
import json

from src.get_data import DATA_PATH, PROJECT_ROOT

PARAMS_PATH = PROJECT_ROOT / "params.json"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "heart.csv"


def main() -> None:
    drop_zeros = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))["preparation"][
        "drop_zero_measurements"
    ]
    prepared = io.StringIO(newline="")

    with DATA_PATH.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        writer = csv.DictWriter(prepared, fieldnames=rows.fieldnames, lineterminator="\n")
        writer.writeheader()
        kept = removed = 0
        for row in rows:
            if drop_zeros and "0" in (row["RestingBP"], row["Cholesterol"]):
                removed += 1
                continue
            writer.writerow(row)
            kept += 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(prepared.getvalue(), encoding="utf-8", newline="")
    relative_path = OUTPUT_PATH.relative_to(PROJECT_ROOT)
    print(f"Файл: {relative_path} (строк сохранено: {kept}, исключено: {removed})")


if __name__ == "__main__":
    main()
