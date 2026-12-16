"""Robust data loading and asteroid selection helpers for main_g1.py.

This module is intentionally separate from data_loader.py. It supports:
1) the project's bundled merged CSV, and
2) a CSV uploaded through Streamlit's file_uploader.

The uploaded file is read from its in-memory bytes (BytesIO), which avoids
file-pointer/re-read problems that can make an upload appear not to load.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Optional, Union

import numpy as np
import pandas as pd

PathLike = Union[str, Path]

# Project-relative locations. The loader searches these in order and then
# performs a limited recursive search for a likely merged CSV.
DEFAULT_CSV_CANDIDATES = (
    Path("02_Data/combined_asteroid_data.csv"),
    Path("02_Data/asteroids_approaches_merged.csv"),
    Path("05_Merged_Data/asteroids_approaches_merged.csv"),
    Path("05_Merged_Data/combined_asteroid_data.csv"),
    Path("combined_asteroid_data.csv"),
    Path("asteroids_approaches_merged.csv"),
)

COLUMN_ALIASES = {
    "designation": ["designation", "name", "object", "asteroid", "spkid"],
    "full_name": ["full_name", "fullname", "object_name"],
    "close_approach_date": ["close_approach_date", "approach_date", "date"],
    "distance_au": ["distance_au", "miss_distance_au", "approach_distance_au"],
    "dist_km": ["dist_km", "distance_km", "miss_distance_km"],
    "dist_lunar": ["dist_lunar", "closest_approach_lunar", "lunar_distance"],
    "velocity_km_s": ["velocity_km_s", "relative_velocity_km_s", "max_velocity_km_s"],
    "diameter_km": ["diameter_km", "diameter", "estimated_diameter_km"],
    "pha": ["pha", "potentially_hazardous", "is_pha"],
    "moid_au": ["moid_au", "moid"],
    "moid_lunar_distances": ["moid_lunar_distances", "moid_ld"],
    "e": ["e", "eccentricity"],
    "a": ["a", "semi_major_axis", "semi_major_axis_au"],
    "i": ["i", "inclination", "inclination_deg"],
    "q": ["q", "perihelion_distance"],
    "ad": ["ad", "aphelion_distance"],
    "per": ["per", "orbital_period", "period_days"],
    "per_y": ["per_y", "orbital_period_years", "period_years"],
    "tp_cal": ["tp_cal", "perihelion_date", "perihelion_epoch", "epoch_date"],
    "tp_jd": ["tp_jd", "perihelion_jd", "tp"],
    "absolute_magnitude": ["absolute_magnitude", "h_magnitude", "H"],
    "class": ["class", "orbit_class", "neo_class"],
    "first_obs": ["first_obs", "first_observation"],
    "last_obs": ["last_obs", "last_observation"],
    "data_arc_years": ["data_arc_years", "observation_arc_years"],
}


def _project_root() -> Path:
    """Return the Asteroid_Collision_Simulator folder.

    The source files are in 04_Source_Code and the user's dataset is in
    02_Data. Parent folders are checked as a fallback for alternate layouts.
    """
    return Path(__file__).resolve().parent.parent


def find_default_csv(project_root: Optional[PathLike] = None) -> Path:
    """Find the real merged CSV relative to the simulator, regardless of CWD."""
    root = Path(project_root).resolve() if project_root else _project_root()
    roots = [root, *list(root.parents)]

    # Prefer the exact merged dataset name used by this project.
    exact_names = (
        "02_Data/asteroids_approaches_merged.csv",
        "02_Data/combined_asteroid_data.csv",
        "asteroids_approaches_merged.csv",
        "combined_asteroid_data.csv",
        "05_Merged_Data/asteroids_approaches_merged.csv",
        "05_Merged_Data/combined_asteroid_data.csv",
    )
    checked = set()
    for base in roots:
        for relative in exact_names:
            candidate = (base / relative).resolve()
            if candidate in checked:
                continue
            checked.add(candidate)
            if candidate.is_file():
                return candidate

    # Search only likely data folders around the simulator, not the whole PC.
    patterns = ("*asteroid*merged*.csv", "*combined*asteroid*.csv", "*approach*.csv")
    for base in roots[:3]:
        for folder in (base / "02_Data", base, base / "05_Merged_Data"):
            if folder.is_dir():
                for pattern in patterns:
                    matches = sorted(folder.glob(pattern))
                    if matches:
                        return matches[0]

    searched = "\n".join(str(base / "02_Data") for base in roots[:3])
    raise FileNotFoundError(
        "Could not automatically locate the asteroid CSV. "
        "The simulator checks 02_Data beside 04_Source_Code, then nearby "
        "project folders. Expected location: Asteroid_Collision_Simulator/02_Data/. "
        "Searched:\n" + searched
    )


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result.columns = [str(c).strip().replace("\ufeff", "") for c in result.columns]
    lower_lookup = {str(c).strip().lower(): c for c in result.columns}
    rename = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        if canonical in result.columns:
            continue
        for alias in aliases:
            original = lower_lookup.get(alias.lower())
            if original is not None:
                rename[original] = canonical
                break
    if rename:
        result = result.rename(columns=rename)

    # Common spreadsheet exports occasionally put a blank index column first.
    unnamed = [c for c in result.columns if str(c).lower().startswith("unnamed:")]
    if unnamed:
        result = result.drop(columns=unnamed)
    return result


def _to_bool(series: pd.Series) -> pd.Series:
    true_values = {"true", "1", "yes", "y", "pha"}
    false_values = {"false", "0", "no", "n", "non-pha"}
    def convert(value):
        if pd.isna(value):
            return np.nan
        if isinstance(value, (bool, np.bool_)):
            return bool(value)
        text = str(value).strip().lower()
        if text in true_values:
            return True
        if text in false_values:
            return False
        return np.nan
    return series.map(convert)


def _prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = _normalise_columns(df)
    if df.empty:
        raise ValueError("The selected CSV contains no data rows.")
    if "designation" not in df.columns:
        raise ValueError(
            "This CSV does not contain an asteroid identifier column. "
            "Expected 'designation' (or a recognised alias such as 'name')."
        )

    numeric_columns = [
        "distance_au", "dist_km", "dist_lunar", "distance_min_au",
        "distance_max_au", "velocity_km_s", "v_rel_kmh",
        "velocity_infinity_km_s", "diameter_km", "diameter_m",
        "moid_au", "moid_km", "moid_lunar_distances", "e", "a",
        "i", "q", "ad", "per", "per_y", "tp_jd", "absolute_magnitude",
        "H", "n", "condition_code", "data_arc", "data_arc_years",
        "risk_score",
    ]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    if "pha" in df.columns:
        df["pha"] = _to_bool(df["pha"])
    if "close_approach_date" in df.columns:
        df["close_approach_date"] = pd.to_datetime(
            df["close_approach_date"], errors="coerce"
        )
    if "tp_cal" in df.columns:
        df["tp_cal"] = pd.to_datetime(df["tp_cal"], errors="coerce", utc=True)
    if "designation" in df.columns:
        df["designation"] = df["designation"].astype(str).str.strip()
        df.loc[df["designation"].isin(["", "nan", "None"]), "designation"] = np.nan

    # Some datasets have diameter in metres only; derive km without overwriting.
    if "diameter_km" not in df.columns and "diameter_m" in df.columns:
        df["diameter_km"] = df["diameter_m"] / 1000.0
    elif "diameter_km" in df.columns and "diameter_m" not in df.columns:
        df["diameter_m"] = df["diameter_km"] * 1000.0

    # Some versions call the minimum recorded approach 'closest_approach_lunar'.
    if "dist_lunar" not in df.columns and "closest_approach_lunar" in df.columns:
        df["dist_lunar"] = pd.to_numeric(df["closest_approach_lunar"], errors="coerce")
    if "velocity_km_s" not in df.columns and "max_velocity_km_s" in df.columns:
        df["velocity_km_s"] = pd.to_numeric(df["max_velocity_km_s"], errors="coerce")

    return df


def load_dataset(
    mode: str = "Bundled project dataset",
    uploaded_file=None,
    project_root: Optional[PathLike] = None,
    uploaded_bytes: Optional[bytes] = None,
) -> tuple[pd.DataFrame, str]:
    """Load either the bundled merged CSV or a Streamlit-uploaded CSV.

    Returns (dataframe, source_description).
    """
    if mode.lower().startswith("upload"):
        if uploaded_bytes is not None:
            raw = BytesIO(uploaded_bytes)
        elif uploaded_file is not None:
            # getvalue() does not depend on the current file cursor position.
            raw = BytesIO(uploaded_file.getvalue())
        else:
            raise ValueError("Choose a CSV file in the uploader first.")
        try:
            frame = pd.read_csv(raw, low_memory=False)
        except UnicodeDecodeError:
            raw.seek(0)
            frame = pd.read_csv(raw, encoding="latin-1", low_memory=False)
        source = getattr(uploaded_file, "name", "Uploaded CSV") if uploaded_file is not None else "Uploaded CSV"
    else:
        path = find_default_csv(project_root)
        frame = pd.read_csv(path, low_memory=False)
        source = str(path)

    return _prepare_dataframe(frame), source


def build_asteroid_level(data: pd.DataFrame) -> pd.DataFrame:
    """Collapse multiple close-approach rows into one row per asteroid.

    Uses minimum recorded approach distance, maximum recorded velocity, and
    first available physical/orbital values. Missing scientific values remain
    missing; they are not fabricated.
    """
    df = _prepare_dataframe(data)
    if "designation" not in df:
        raise ValueError("The dataset needs a 'designation' column.")

    aggregations = {}
    first_fields = [
        "full_name", "diameter_km", "diameter_m", "size_category", "pha",
        "absolute_magnitude", "H", "class", "e", "a", "i", "q", "ad",
        "per", "per_y", "tp", "tp_jd", "tp_cal", "moid_au", "moid_km", "moid_lunar_distances",
        "first_obs", "last_obs", "data_arc", "data_arc_years", "spkid",
        "hazard_level", "risk_score", "diameter_is_estimated",
    ]
    for field in first_fields:
        if field in df.columns:
            aggregations[field] = "first"

    min_fields = ["dist_lunar", "distance_au", "dist_km", "close_approach_date"]
    for field in min_fields:
        if field in df.columns:
            aggregations[field] = "min"

    max_fields = ["velocity_km_s", "v_rel_kmh", "velocity_infinity_km_s"]
    for field in max_fields:
        if field in df.columns:
            aggregations[field] = "max"

    if not aggregations:
        return df.drop_duplicates("designation").copy()

    valid = df.dropna(subset=["designation"])
    result = valid.groupby("designation", as_index=False).agg(aggregations)
    if "close_approach_date" in valid.columns:
        counts = valid.groupby("designation")["close_approach_date"].count()
        result["number_of_approaches"] = result["designation"].map(counts)
    else:
        result["number_of_approaches"] = valid.groupby("designation").size().reindex(result["designation"]).to_numpy()
    # Standardised aliases expected by the UI.
    if "dist_lunar" in result.columns:
        result["closest_approach_lunar"] = result["dist_lunar"]
    if "velocity_km_s" in result.columns:
        result["max_velocity_km_s"] = result["velocity_km_s"]
    return result


def select_priority_candidates(data: pd.DataFrame, limit: int = 20) -> pd.DataFrame:
    """Return the strongest multi-factor monitoring candidates.

    Preferred rule matches the project's final 135-candidate analysis: PHA=True,
    diameter >= 0.14 km, and closest recorded approach <= 10 lunar distances.
    If the uploaded CSV lacks one of those fields, use the available subset of
    criteria and explain this in the UI rather than inventing values.
    """
    level = build_asteroid_level(data)
    if level.empty:
        return level

    mask = pd.Series(True, index=level.index)
    criteria_used = 0
    if "pha" in level.columns and level["pha"].notna().any():
        mask &= level["pha"].eq(True)
        criteria_used += 1
    diameter_col = "diameter_km" if "diameter_km" in level.columns else None
    if diameter_col:
        mask &= level[diameter_col].ge(0.14)
        criteria_used += 1
    distance_col = "dist_lunar" if "dist_lunar" in level.columns else None
    if distance_col:
        mask &= level[distance_col].le(10)
        criteria_used += 1
    selected = level.loc[mask].copy()
    if selected.empty:
        # For a different user CSV, show a useful ranked shortlist rather than
        # a blank screen, while clearly labelling it as a fallback shortlist.
        ranking = [c for c in ["dist_lunar", "diameter_km", "velocity_km_s"] if c in level.columns]
        if ranking:
            ascending = [True if c == "dist_lunar" else False for c in ranking]
            selected = level.sort_values(ranking, ascending=ascending, na_position="last").head(limit).copy()
        else:
            selected = level.head(limit).copy()
    else:
        sort_cols, ascending = [], []
        if "dist_lunar" in selected.columns:
            sort_cols.append("dist_lunar"); ascending.append(True)
        if "diameter_km" in selected.columns:
            sort_cols.append("diameter_km"); ascending.append(False)
        if sort_cols:
            selected = selected.sort_values(sort_cols, ascending=ascending, na_position="last")
        selected = selected.head(limit)

    selected.attrs["criteria_used"] = criteria_used
    return selected.reset_index(drop=True)


def load_best_scenario(project_root: Optional[PathLike] = None) -> dict:
    """Compatibility helper for the earlier simulator's expected record keys."""
    data, _ = load_dataset("Bundled project dataset", project_root=project_root)
    candidates = select_priority_candidates(data, limit=1)
    if candidates.empty:
        raise ValueError("No asteroid records could be selected from the dataset.")
    row = candidates.iloc[0]
    return {
        "designation": row.get("designation", "Unknown"),
        "name": row.get("full_name", row.get("designation", "Unknown")),
        "approach_date": row.get("close_approach_date", "Not available"),
        "velocity_km_s": row.get("velocity_km_s", np.nan),
        "distance_km": row.get("dist_km", np.nan),
        "diameter_km": row.get("diameter_km", np.nan),
        "pha": row.get("pha", "Not available"),
    }
