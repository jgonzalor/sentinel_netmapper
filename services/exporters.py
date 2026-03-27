
from __future__ import annotations

from pathlib import Path

import pandas as pd

from core.utils import df_to_json_bytes, to_excel_bytes


def export_dataframe_bundle(name_prefix: str, sheets: dict[str, pd.DataFrame], output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    first_df = next(iter(sheets.values())) if sheets else pd.DataFrame()
    csv_path = output_dir / f"{name_prefix}.csv"
    json_path = output_dir / f"{name_prefix}.json"
    xlsx_path = output_dir / f"{name_prefix}.xlsx"

    first_df.to_csv(csv_path, index=False)
    json_path.write_bytes(df_to_json_bytes(first_df))
    xlsx_path.write_bytes(to_excel_bytes(sheets))
    return {"csv": csv_path, "json": json_path, "xlsx": xlsx_path}
