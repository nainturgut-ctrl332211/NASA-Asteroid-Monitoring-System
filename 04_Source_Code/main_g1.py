"""NASA Near-Earth Asteroid Orbital Explorer G1 — replacement UI.

Run from the project root:
    streamlit run 04_Source_Code/main_p1.py

This is a 2D, top-down educational orbital visualisation. The ellipse for an
asteroid is reconstructed from its semi-major axis (a) and eccentricity (e).
Inclination (i) is displayed as a property but is not visible in a top-down
projection. The plot is schematic, not a live ephemeris or impact prediction.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

SOURCE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SOURCE_DIR.parent
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from data_loader_g1 import load_dataset, build_asteroid_level, select_priority_candidates

st.set_page_config(
    page_title="NASA Asteroid Orbital Explorer G1",
    page_icon="☄️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 18% 12%, #101d3b 0%, #070d1d 42%, #030711 100%); color:#eaf2ff;}
[data-testid="stHeader"] {background:transparent;}
.block-container {padding-top:1.35rem; padding-bottom:2rem; max-width:1600px;}
.hero {padding:10px 0 15px 0; border-bottom:1px solid rgba(91,177,255,.20); margin-bottom:18px;}
.hero h1 {font-size:2rem; letter-spacing:.035em; color:#f3f8ff; margin:0;}
.hero p {color:#a6bad7; margin:6px 0 0 0;}
.panel {background:rgba(12,24,47,.78); border:1px solid rgba(91,177,255,.22); border-radius:14px; padding:14px 16px;}
.panel-title {font-size:1.02rem; font-weight:700; color:#eaf4ff; border-bottom:1px solid rgba(120,170,225,.2); padding-bottom:9px; margin-bottom:12px;}
.small-note {font-size:.82rem; color:#9fb0ca; line-height:1.5;}
[data-testid="stMetric"] {background:rgba(17,32,59,.72); border:1px solid rgba(88,157,230,.22); padding:10px 13px; border-radius:12px;}
div[data-testid="stButton"] button {border-radius:9px;}
</style>
<div class="hero">
<h1>☄️ NASA NEAR-EARTH ASTEROID ORBITAL EXPLORER</h1>
<p>2D glowing orbital map · hover timing · direction arrow · NASA asteroid measurements · Separate priority shortlist and complete asteroid catalogue</p>
</div>
""", unsafe_allow_html=True)

# ----------------------- DATA SOURCE MODES -----------------------
with st.container():
    left, right = st.columns([1.1, 2.4], gap="large")
    with left:
        st.markdown('<div class="panel-title">📡 DATA SOURCE</div>', unsafe_allow_html=True)
        dataset_mode = st.radio(
            "Choose dataset mode",
            ["Bundled project dataset", "Upload your own CSV"],
            index=0,
            help="Bundled mode reads the asteroid CSV from the project's 02_Data folder. Upload mode reads the CSV you select below.",
        )
    with right:
        uploaded_file = None
        if dataset_mode == "Upload your own CSV":
            uploaded_file = st.file_uploader(
                "Upload merged asteroid CSV",
                type=["csv"],
                key="asteroid_csv_upload_g1",
                help="Use your merged 40-column dataset, or another CSV containing designation and asteroid properties.",
            )
        else:
            st.caption("Bundled mode automatically connects to your existing asteroid CSV in 02_Data. No second upload is needed.")

@st.cache_data(show_spinner=False)
def _read_bundled():
    return load_dataset("Bundled project dataset")

@st.cache_data(show_spinner=False)
def _read_uploaded(file_bytes: bytes, file_name: str):
    # Passing bytes into the loader makes upload parsing independent of the
    # uploader's current stream cursor and fixes stale/empty upload reads.
    from io import BytesIO
    class UploadedBytes:
        name = file_name
        def getvalue(self):
            return file_bytes
    return load_dataset("Upload your own CSV", uploaded_file=UploadedBytes())

try:
    if dataset_mode == "Upload your own CSV":
        if uploaded_file is None:
            st.info("Upload a CSV to activate the simulator. Your bundled project files remain unchanged.")
            st.stop()
        data, source_description = _read_uploaded(uploaded_file.getvalue(), uploaded_file.name)
    else:
        data, source_description = _read_bundled()
except Exception as exc:
    st.error(f"Dataset could not be loaded: {exc}")
    st.markdown("**For bundled mode:** place your asteroid CSV in `02_Data/` beside `04_Source_Code/`.\n\n**For upload mode:** upload a CSV containing an asteroid identifier column such as `designation`.")
    st.stop()

asteroid_level = build_asteroid_level(data)
if asteroid_level.empty:
    st.error("No valid asteroid records were found in this dataset.")
    st.stop()

priority = select_priority_candidates(data, limit=20)
if priority.empty:
    priority = asteroid_level.head(20).copy()

# ----------------------- HELPERS -----------------------
def number(row, keys, default=np.nan):
    for key in keys:
        if key in row.index:
            try:
                value = float(row[key])
                if np.isfinite(value):
                    return value
            except (TypeError, ValueError):
                continue
    return default


def display_value(row, keys, unit="", digits=3):
    for key in keys:
        if key in row.index:
            value = row[key]
            if pd.notna(value):
                if isinstance(value, (float, np.floating, int, np.integer)):
                    return f"{float(value):,.{digits}f}{unit}"
                if isinstance(value, (pd.Timestamp,)):
                    return value.strftime("%Y-%m-%d")
                return f"{value}{unit}"
    return "Not available"


def ellipse(a_au: float, eccentricity: float, points: int = 500):
    e = float(np.clip(eccentricity, 0.0, 0.95))
    a = float(np.clip(a_au, 0.15, 12.0))
    theta = np.linspace(0, 2 * np.pi, points)
    x = a * (np.cos(theta) - e)
    y = a * np.sqrt(max(1.0 - e * e, 0.0)) * np.sin(theta)
    return x, y


def orbital_timing(selected: pd.Series, a_au: float, e: float, eccentric_anomaly: np.ndarray):
    """Return time along orbit. Absolute dates require a perihelion epoch.

    Supports a calendar perihelion epoch (tp_cal/perihelion_date) or a
    Julian-date perihelion epoch (tp_jd/tp). With period only, reports elapsed
    time since perihelion rather than inventing a calendar date.
    """
    period_years = number(selected, ["per_y", "orbital_period_years"], np.nan)
    if not np.isfinite(period_years):
        period_days = number(selected, ["per", "orbital_period_days"], np.nan)
        if np.isfinite(period_days) and period_days > 0:
            period_years = period_days / 365.25
    if not np.isfinite(period_years) or period_years <= 0:
        return None, None

    mean_anomaly = eccentric_anomaly - e * np.sin(eccentric_anomaly)
    elapsed_days = (np.mod(mean_anomaly, 2 * np.pi) / (2 * np.pi)) * period_years * 365.25

    epoch = None
    for key in ["tp_cal", "perihelion_date", "perihelion_epoch", "epoch_date"]:
        if key in selected.index and pd.notna(selected[key]):
            parsed = pd.to_datetime(selected[key], errors="coerce", utc=True)
            if pd.notna(parsed):
                epoch = parsed
                break
    if epoch is None:
        jd = number(selected, ["tp_jd", "tp", "perihelion_jd"], np.nan)
        # Julian date is normally around 2.4 million; reject other numeric forms.
        if np.isfinite(jd) and 2_000_000 < jd < 3_000_000:
            epoch = pd.Timestamp("2000-01-01T12:00:00Z") + pd.to_timedelta(jd - 2451545.0, unit="D")

    if epoch is None:
        return elapsed_days, None
    dates = [epoch + pd.to_timedelta(float(days), unit="D") for days in elapsed_days]
    return elapsed_days, dates


def direction_arrow(a: float, e: float, eccentricity_anomaly: float, direction: int, length: float = 0.42):
    """Return a point and forward tangent arrow on the orbital ellipse."""
    x = a * (math.cos(eccentricity_anomaly) - e)
    y = a * math.sqrt(max(1 - e * e, 0)) * math.sin(eccentricity_anomaly)
    dx = -a * math.sin(eccentricity_anomaly)
    dy = a * math.sqrt(max(1 - e * e, 0)) * math.cos(eccentricity_anomaly)
    norm = math.hypot(dx, dy) or 1.0
    return x, y, x + direction * length * dx / norm, y + direction * length * dy / norm


def current_orbit_position(selected: pd.Series, e: float):
    """Estimate current eccentric anomaly from perihelion epoch + orbital period.

    Returns (E, status). If either timing input is absent, no real-time position
    can be calculated and the caller must label its fallback as illustrative.
    """
    period_years = number(selected, ["per_y", "orbital_period_years"], np.nan)
    if not np.isfinite(period_years):
        period_days = number(selected, ["per", "orbital_period_days"], np.nan)
        if np.isfinite(period_days) and period_days > 0:
            period_years = period_days / 365.25
    if not np.isfinite(period_years) or period_years <= 0:
        return None, "No valid orbital period: current position cannot be calculated."

    epoch = None
    for key in ["tp_cal", "perihelion_date", "perihelion_epoch", "epoch_date"]:
        if key in selected.index and pd.notna(selected[key]):
            parsed = pd.to_datetime(selected[key], errors="coerce", utc=True)
            if pd.notna(parsed):
                epoch = parsed
                break
    if epoch is None:
        jd = number(selected, ["tp_jd", "tp", "perihelion_jd"], np.nan)
        if np.isfinite(jd) and 2_000_000 < jd < 3_000_000:
            epoch = pd.Timestamp("2000-01-01T12:00:00Z") + pd.to_timedelta(jd - 2451545.0, unit="D")
    if epoch is None:
        return None, "No perihelion epoch: current position cannot be calculated."

    now = pd.Timestamp.now(tz="UTC")
    period_days = period_years * 365.25
    mean_anomaly = (2.0 * math.pi * ((now - epoch).total_seconds() / 86400.0) / period_days) % (2.0 * math.pi)
    # Newton-Raphson solution of Kepler's equation: M = E - e sin(E).
    E = mean_anomaly if e < 0.8 else math.pi
    for _ in range(30):
        f = E - e * math.sin(E) - mean_anomaly
        fp = 1.0 - e * math.cos(E)
        step = f / fp
        E -= step
        if abs(step) < 1e-11:
            break
    return E % (2.0 * math.pi), f"Estimated from perihelion epoch and orbital period at {now.strftime('%Y-%m-%d %H:%M UTC')}."

def make_orbit_figure(selected: pd.Series, show_planets: bool, show_context: bool):
    fig = go.Figure()
    # Four planets provide scale/context. Their paths are illustrative guides.
    planets = [
        ("Mercury", 0.387, "#a9a9a9", 5),
        ("Venus", 0.723, "#e7c27b", 7),
        ("Earth", 1.000, "#4aa8ff", 9),
        ("Mars", 1.524, "#e87955", 7),
        ("Jupiter", 5.203, "#d6ad86", 10),
    ]
    theta = np.linspace(0, 2 * np.pi, 500)
    if show_planets:
        for planet_name, radius, color, marker_size in planets:
            # Soft outer glow followed by a crisp orbital line.
            fig.add_trace(go.Scatter(x=radius*np.cos(theta), y=radius*np.sin(theta), mode="lines",
                line=dict(color=color, width=8), opacity=0.055, hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=radius*np.cos(theta), y=radius*np.sin(theta), mode="lines",
                line=dict(color=color, width=1.1, dash="dot"), name=f"{planet_name} orbit", opacity=.62,
                hovertemplate=f"{planet_name} orbit · {radius:.3f} AU<extra></extra>"))
            fig.add_trace(go.Scatter(x=[radius], y=[0], mode="markers+text",
                marker=dict(size=marker_size, color=color, line=dict(color="white", width=.6)),
                text=[planet_name], textposition="top center", textfont=dict(size=10, color="#dceaff"),
                name=planet_name, hovertemplate=f"{planet_name}<extra></extra>"))

    # Sun glow + core.
    for size, opacity in [(58, .035), (38, .07), (22, .15)]:
        fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", marker=dict(size=size, color="#ffb52e", opacity=opacity),
                                 hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers+text", marker=dict(size=13, color="#fff2a6", line=dict(color="#ff9d24", width=2)),
                             text=["SUN"], textposition="bottom center", textfont=dict(color="#ffe8a3", size=11), name="Sun",
                             hovertemplate="Sun · centre of the solar-system reference frame<extra></extra>"))

    a = number(selected, ["a", "semi_major_axis", "semi_major_axis_au"])
    e = number(selected, ["e", "eccentricity"], 0.0)
    q = number(selected, ["q", "perihelion_distance"])
    # If a is missing but q and e exist, derive a=q/(1-e). Otherwise show a
    # clearly-labelled schematic orbit based on the available close-approach AU.
    if not np.isfinite(a) and np.isfinite(q) and 0 <= e < 0.99:
        a = q / (1.0 - e)
    if not np.isfinite(a):
        approach_au = number(selected, ["distance_au"])
        a = max(1.05, 1.0 + approach_au) if np.isfinite(approach_au) else 2.0
        e = 0.25
        orbit_is_estimate = True
    else:
        orbit_is_estimate = False
    a = float(np.clip(a, .2, 12.0))
    e = float(np.clip(e if np.isfinite(e) else 0.0, 0.0, .95))
    # Parametric ellipse: E is eccentric anomaly. Hover data is attached to
    # every point so users can inspect position and timing along the orbit.
    eccentric_anomaly = np.linspace(0, 2 * np.pi, 721)
    ox = a * (np.cos(eccentric_anomaly) - e)
    oy = a * np.sqrt(max(1.0 - e * e, 0.0)) * np.sin(eccentric_anomaly)
    elapsed_days, absolute_dates = orbital_timing(selected, a, e, eccentric_anomaly)
    if absolute_dates is not None:
        hover_dates = [d.strftime("%Y-%m-%d %H:%M UTC") for d in absolute_dates]
        hover_text = [f"Estimated date: {d}<br>Elapsed since perihelion: {days:.1f} days" for d, days in zip(hover_dates, elapsed_days)]
        timing_note = "Hover over the orbit to see estimated dates calculated from the supplied perihelion epoch and orbital period."
    elif elapsed_days is not None:
        hover_text = [f"Time from perihelion: {days:.1f} days<br>Absolute calendar date unavailable (no perihelion epoch in this record)." for days in elapsed_days]
        timing_note = "This asteroid has an orbital period but no usable perihelion epoch. Hover shows elapsed time from perihelion, not a calendar date."
    else:
        hover_text = ["Orbital timing unavailable: the record needs a valid orbital period and, for a calendar date, a perihelion epoch." for _ in eccentric_anomaly]
        timing_note = "Orbital timing is unavailable for this record because a valid orbital period is missing."

    # Layered cyan glow and white-cyan core for the selected orbit.
    fig.add_trace(go.Scatter(x=ox, y=oy, mode="lines", line=dict(color="#00d9ff", width=18), opacity=.055,
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=ox, y=oy, mode="lines", line=dict(color="#00bfff", width=9), opacity=.13,
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(
        x=ox, y=oy, mode="lines", line=dict(color="#73eaff", width=2.8),
        name="Selected asteroid orbit",
        customdata=np.column_stack([eccentric_anomaly, elapsed_days if elapsed_days is not None else np.full_like(eccentric_anomaly, np.nan), hover_text]),
        hovertemplate="Orbital position<br>X: %{x:.3f} AU<br>Y: %{y:.3f} AU<br>%{customdata[2]}<extra></extra>"
    ))

    # Mark perihelion (closest point to the Sun).
    peri_x, peri_y = a * (1-e), 0.0
    fig.add_trace(go.Scatter(x=[peri_x], y=[peri_y], mode="markers", marker=dict(size=11, color="#ff9d42", line=dict(color="#fff0c2", width=1)),
                             name="Asteroid perihelion", hovertemplate="Perihelion · closest point to Sun<extra></extra>"))

    # Current position: calculate it only when a perihelion epoch and period exist.
    marker_E, position_status = current_orbit_position(selected, e)
    position_is_calculated = marker_E is not None
    if marker_E is None:
        # Fallback is deliberately labelled as illustrative, never as "now".
        marker_E = 1.1

    # In this simplified top-down projection, inclination > 90° is treated as
    # retrograde (clockwise); otherwise prograde (counter-clockwise) is assumed.
    inclination = number(selected, ["i", "inclination", "inclination_deg"], np.nan)
    direction = -1 if np.isfinite(inclination) and inclination > 90 else 1
    direction_label = "Clockwise (retrograde; based on inclination)" if direction < 0 else "Counter-clockwise (prograde assumed)"

    # Red ring highlights the asteroid's calculated current position when the
    # required orbital timing data exists. Otherwise it marks a schematic point.
    px = a * (math.cos(marker_E) - e)
    py = a * math.sqrt(max(1-e*e, 0)) * math.sin(marker_E)
    position_label = "Estimated current orbital position" if position_is_calculated else "Illustrative position (not a live position)"
    fig.add_trace(go.Scatter(x=[px], y=[py], mode="markers",
        marker=dict(size=27, color="rgba(0,0,0,0)", line=dict(color="#ff3030", width=3.5)),
        name="Current-position highlight", hovertemplate=f"{position_label}<br>{position_status}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[px], y=[py], mode="markers+text",
        marker=dict(size=10, color="#ff3b30", line=dict(color="#ffffff", width=1.2)),
        text=[str(selected.get("designation", "Asteroid"))], textposition="top right",
        textfont=dict(size=10, color="#ffd7d7"), name="Asteroid position",
        hovertemplate=f"{position_label}<br>X: %{{x:.4f}} AU<br>Y: %{{y:.4f}} AU<br>{position_status}<extra></extra>"))

    # Arrow begins at the red position marker and points forward along the orbit.
    arrow_x, arrow_y, arrow_x2, arrow_y2 = direction_arrow(a, e, marker_E, direction, length=max(0.28, min(0.55, a * 0.10)))
    fig.add_annotation(x=arrow_x2, y=arrow_y2, ax=arrow_x, ay=arrow_y,
                       xref="x", yref="y", axref="x", ayref="y",
                       showarrow=True, arrowhead=3, arrowsize=2.0, arrowwidth=4,
                       arrowcolor="#ffb347", text="", name="Direction of travel")
    fig.add_trace(go.Scatter(x=[arrow_x2], y=[arrow_y2], mode="markers",
        marker=dict(size=6, color="#ffb347"), name="Direction arrow tip",
        hovertemplate=f"Direction of travel<br>{direction_label}<extra></extra>"))

    axis_extent = max(6.2, min(18.0, a * (1.0 + e) * 1.12))
    fig.update_layout(
        height=650, margin=dict(l=10, r=10, t=35, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(3,9,22,.72)",
        font=dict(color="#e8f2ff", family="Arial"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(title="X distance (AU)", range=[-axis_extent, axis_extent], zeroline=False, gridcolor="rgba(105,145,190,.13)", scaleanchor="y", scaleratio=1),
        yaxis=dict(title="Y distance (AU)", range=[-axis_extent, axis_extent], zeroline=False, gridcolor="rgba(105,145,190,.13)"),
        hoverlabel=dict(bgcolor="#0c1a32", font_color="white"),
    )
    return fig, a, e, orbit_is_estimate, timing_note, direction_label, position_status, position_is_calculated

# ----------------------- CONTROLS + VISUALISATION -----------------------
main_col, control_col = st.columns([3.2, 1.12], gap="large")
with control_col:
    st.markdown('<div class="panel-title">🎛️ MISSION CONTROL</div>', unsafe_allow_html=True)
    st.caption(f"Connected CSV: {source_description}")
    st.metric("Unique asteroids", f"{len(asteroid_level):,}")
    st.caption(f"Loaded {len(data):,} close-approach records across {len(data.columns)} columns.")
    st.metric("Hazardous / priority shortlist", f"{len(priority):,}")
    st.markdown("---")
    st.markdown("**CHOOSE ASTEROID SECTION**")
    asteroid_section = st.radio(
        "Select a collection",
        ["Hazardous / Priority", "All Asteroids"],
        horizontal=False,
        key="asteroid_section_g1",
        help="Hazardous / Priority shows the filtered monitoring shortlist. All Asteroids lets you search every unique asteroid in the loaded CSV.",
    )
    if asteroid_section == "Hazardous / Priority":
        selection_pool = priority
        selector_label = f"Choose from {len(priority):,} priority candidates"
        selector_key = "selected_priority_asteroid_p1"
    else:
        selection_pool = asteroid_level
        selector_label = f"Search all {len(asteroid_level):,} unique asteroids"
        selector_key = "selected_all_asteroid_p1"
        st.success(f"All Asteroids section active · {len(asteroid_level):,} unique asteroids available.")

    options = selection_pool["designation"].dropna().astype(str).drop_duplicates().tolist()
    if not options:
        st.error("No asteroid designations are available in this section.")
        st.stop()
    selected_name = st.selectbox(
        selector_label,
        options,
        index=0,
        key=selector_key,
        help="Type a designation or asteroid name to search the list.",
    )
    selected = selection_pool.loc[selection_pool["designation"].astype(str).eq(selected_name)].iloc[0]
    show_planets = st.toggle("Show planetary orbits", value=True, key="show_planets_g1")
    show_context = st.toggle("Show orbit context", value=True, key="show_context_g1")
    st.markdown("---")
    st.markdown("**SELECTED OBJECT**")
    st.write(f"**{selected.get('designation', 'Unknown')}**")
    st.caption(str(selected.get("full_name", "")))
    st.markdown('<div class="small-note">Switch sections to browse the priority shortlist or the complete unique-asteroid collection. Selecting any asteroid updates the orbital map and property panel.</div>', unsafe_allow_html=True)

with main_col:
    st.markdown('<div class="panel-title">🌌 2D TOP-DOWN SOLAR SYSTEM · GLOWING ORBITAL MAP</div>', unsafe_allow_html=True)
    fig, semi_major_axis, eccentricity, estimated_orbit, timing_note, direction_label, position_status, position_is_calculated = make_orbit_figure(selected, show_planets, show_context)
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False, "scrollZoom": True, "responsive": True}, key="orbital_map_g1")
    st.info("🔴 The red circle marks the estimated current asteroid position when timing data is available. The orange arrow in front shows its direction of travel. Hover over the orbit for position and timing details.")
    st.caption(timing_note)
    st.caption(f"Direction indicator: {direction_label}. {position_status}")
    if not position_is_calculated:
        st.warning("A true current position needs a valid orbital period and perihelion epoch. The red circle is illustrative for this asteroid, not its verified position today.")
    if estimated_orbit:
        st.warning("This row has no usable semi-major axis. A schematic orbit was drawn from available distance information; it is not a measured orbital solution.")
    else:
        st.caption("Asteroid orbit uses the dataset's semi-major axis (a) and eccentricity (e). The 2D top-down view does not encode inclination (i). Planet paths are reference guides, not live positions.")

# ----------------------- AUTOMATIC PROPERTY PANEL -----------------------
st.markdown("### 🛰️ Selected asteroid — live properties")
st.caption("Changing the selected asteroid updates these measurements automatically. Missing source values remain 'Not available'.")
property_specs = [
    ("Designation", ["designation"], "", 0),
    ("Full name", ["full_name"], "", 0),
    ("Close approach date", ["close_approach_date"], "", 0),
    ("Approach distance", ["dist_lunar"], " lunar distances", 2),
    ("Distance", ["dist_km"], " km", 0),
    ("Distance", ["distance_au"], " AU", 5),
    ("Velocity", ["velocity_km_s"], " km/s", 2),
    ("Diameter", ["diameter_km"], " km", 4),
    ("Diameter", ["diameter_m"], " m", 1),
    ("Potentially hazardous", ["pha"], "", 0),
    ("Absolute magnitude (H)", ["absolute_magnitude", "H"], "", 2),
    ("Eccentricity (e)", ["e"], "", 4),
    ("Semi-major axis (a)", ["a"], " AU", 4),
    ("Inclination (i)", ["i"], "°", 3),
    ("Perihelion (q)", ["q"], " AU", 4),
    ("Aphelion (ad)", ["ad"], " AU", 4),
    ("Orbital period", ["per_y"], " years", 3),
    ("MOID", ["moid_au"], " AU", 5),
    ("Orbit class", ["class"], "", 0),
    ("Observation arc", ["data_arc_years"], " years", 2),
]
# Avoid showing both diameter representations if one is available.
property_specs = [p for p in property_specs if not (p[0] == "Diameter" and p[1] == ["diameter_m"] and pd.notna(selected.get("diameter_km", np.nan)))]
cols = st.columns(4)
for index, (label, keys, unit, digits) in enumerate(property_specs):
    with cols[index % 4]:
        st.metric(label, display_value(selected, keys, unit, digits))

# Summary row: values are source data, not a computed NASA risk score.
st.markdown("---")
metric_cols = st.columns(4)
metric_cols[0].metric("Semi-major axis", f"{semi_major_axis:.3f} AU")
metric_cols[1].metric("Eccentricity", f"{eccentricity:.4f}")
metric_cols[2].metric("PHA classification", str(selected.get("pha", "Not available")))
metric_cols[3].metric("Approach distance", display_value(selected, ["dist_lunar"], " LD", 2))

with st.expander("View the active section asteroid table"):
    active_table = priority if asteroid_section == "Hazardous / Priority" else asteroid_level
    preferred = [c for c in ["designation", "full_name", "diameter_km", "dist_lunar", "velocity_km_s", "pha", "e", "a", "i"] if c in active_table.columns]
    st.caption(f"Showing {len(active_table):,} asteroid records from the {asteroid_section} section.")
    st.dataframe(active_table[preferred], use_container_width=True, hide_index=True, height=450)

with st.expander("Dataset information and scientific limitations"):
    st.write(f"**Loaded source:** `{source_description}`")
    st.write(f"**Raw rows:** {len(data):,} · **Unique asteroids:** {len(asteroid_level):,} · **Columns:** {len(data.columns)}")
    st.write("The orbital drawing is a 2D educational reconstruction using the provided semi-major axis and eccentricity. It is not a time-accurate ephemeris, does not integrate gravitational forces, and must not be interpreted as an impact forecast. PHA status is a classification, not a prediction that an asteroid will hit Earth.")
    st.write("The shortlist applies the project's screening logic where fields are available: PHA = True, diameter ≥ 0.14 km, and closest recorded approach ≤ 10 lunar distances. These are project-defined filters, not an official NASA risk score.")
