"""Reproduce the Antalya PVsyst monthly analysis. Author: Gani Aksöz."""

from pathlib import Path
from zipfile import BadZipFile

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

ROOT = Path(__file__).resolve().parent
CAPACITY_KWP = 22.0
REPORT_PR = 84.29
MONTHS = "January February March April May June July August September October November December".split()


def load_monthly(path: Path = ROOT / "monthly_production.xlsx") -> pd.DataFrame:
    """Read the monthly block up to the workbook's TOTAL marker."""
    raw = pd.read_excel(path, sheet_name="Monthly Production", header=2,
                        engine="openpyxl", dtype=object)
    if not {"Month", "Energy (kWh)"}.issubset(raw.columns):
        raise ValueError("Expected Month and Energy (kWh) columns in row 3")
    if raw.index[raw.Month == "TOTAL"].tolist() != [12]:
        raise ValueError("Expected 12 months followed by TOTAL")
    df = raw.iloc[:12][["Month", "Energy (kWh)"]].copy()
    if df.Month.tolist() != MONTHS:
        raise ValueError("Expected January through December in order")
    energy = df.pop("Energy (kWh)")
    if not all(type(x) in (int, float) and 0 <= x < float("inf") for x in energy):
        raise ValueError("Expected finite, non-negative numeric energy in kWh")
    if not energy.sum():
        raise ValueError("Annual production must be positive for seasonal shares")
    df["Energy_kWh"] = pd.to_numeric(energy)
    df["Month_Num"] = range(1, 13)
    return df


def summarize(df: pd.DataFrame) -> dict:
    """Calculate annual indicators from displayed monthly grid energy."""
    energy = df["Energy_kWh"]
    return dict(total=energy.sum(), average=energy.mean(),
                specific=energy.sum() / CAPACITY_KWP,
                peak=df.loc[energy.idxmax(), "Month"],
                low=df.loc[energy.idxmin(), "Month"])


def baseline(df: pd.DataFrame) -> tuple[float, float]:
    """Measure training fit only. Month number is the sole feature."""
    x, y = df[["Month_Num"]], df["Energy_kWh"]
    fitted = LinearRegression().fit(x, y).predict(x)
    return mean_absolute_error(y, fitted), r2_score(y, fitted)


def seasonal_energy(df: pd.DataFrame) -> dict:
    """Group simulated kWh by meteorological season."""
    return {
        "Winter\n(Dec-Feb)": df.loc[df["Month_Num"].isin([12, 1, 2]),  "Energy_kWh"].sum(),
        "Spring\n(Mar-May)": df.loc[df["Month_Num"].isin([3, 4, 5]),   "Energy_kWh"].sum(),
        "Summer\n(Jun-Aug)": df.loc[df["Month_Num"].isin([6, 7, 8]),   "Energy_kWh"].sum(),
        "Autumn\n(Sep-Nov)": df.loc[df["Month_Num"].isin([9, 10, 11]), "Energy_kWh"].sum(),
    }


def dashboard(df: pd.DataFrame, output: Path, show: bool = False) -> None:
    """Save the four original panels and optionally open the interactive view."""
    energy_kwh = df["Energy_kWh"]
    stats = summarize(df)
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("22 kWp PV System — Simulated Grid Energy\nAntalya, Turkey",
                 fontsize=15, fontweight="bold", y=1.01)
    fig.patch.set_facecolor("#F8F9FA")

    # Color scheme: blue for peak month, red for lowest, light blue for the rest
    colors = [
        "#1565C0" if e == max(energy_kwh) else
        "#EF5350" if e == min(energy_kwh) else
        "#42A5F5"
        for e in energy_kwh
    ]

    # --- CHART 1: Monthly Energy Production (Bar Chart) ---
    ax1 = axes[0, 0]
    bars = ax1.bar(df["Month"], df["Energy_kWh"], color=colors,
                   edgecolor="white", linewidth=0.8)
    ax1.set_title("Monthly Energy Production", fontweight="bold", pad=10)
    ax1.set_ylabel("Energy (kWh)")
    ax1.set_facecolor("#F0F4F8")
    ax1.tick_params(axis="x", rotation=45)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

    # Annotate each bar with its value
    for bar, val in zip(bars, energy_kwh):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 40,
                 f"{val:,}", ha="center", va="bottom", fontsize=7.5, color="#333")
    ax1.set_ylim(0, max(energy_kwh) * 1.15)

    # --- CHART 2: Cumulative Annual Energy (Line Chart) ---
    ax2 = axes[0, 1]
    cumulative = df["Energy_kWh"].cumsum()    # cumsum → running total across months
    ax2.plot(df["Month"], cumulative, color="#1E88E5", linewidth=2.5, marker="o",
             markersize=5, markerfacecolor="white", markeredgewidth=2)
    ax2.fill_between(df["Month"], cumulative, alpha=0.12, color="#1E88E5")
    ax2.set_title("Cumulative Annual Energy", fontweight="bold", pad=10)
    ax2.set_ylabel("Cumulative Energy (kWh)")
    ax2.set_facecolor("#F0F4F8")
    ax2.tick_params(axis="x", rotation=45)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

    # Annotate the final data point with the total annual output
    ax2.annotate(f"{int(cumulative.iloc[-1]):,} kWh",
                 xy=(11, cumulative.iloc[-1]),
                 xytext=(8, cumulative.iloc[-1] - 6500),
                 fontsize=9, color="#1565C0", fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#1565C0"))

    # --- CHART 3: Seasonal Distribution (Pie Chart) ---
    ax3 = axes[1, 0]
    # Group months into meteorological seasons
    seasons = seasonal_energy(df)
    season_colors = ["#90CAF9", "#A5D6A7", "#FFCC80", "#EF9A9A"]
    wedges, texts, autotexts = ax3.pie(
        seasons.values(),
        labels=seasons.keys(),
        colors=season_colors,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops=dict(edgecolor="white", linewidth=1.5)
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_fontweight("bold")
    ax3.set_title("Seasonal Distribution", fontweight="bold", pad=10)

    # --- CHART 4: System Summary (Info Panel) ---
    ax4 = axes[1, 1]
    ax4.set_facecolor("#E3F2FD")
    ax4.axis("off")    # turn off axes — we only want to display text
    metrics = [
        ("System Size",       f"{CAPACITY_KWP} kWp"),
        ("Annual Output",     f"{stats['total']:,} kWh"),
        ("Specific Yield",    f"{stats['specific']:.0f} kWh/kWp"),
        ("Performance Ratio", f"{REPORT_PR}%"),
        ("Peak Month",        stats["peak"]),
        ("Lowest Month",      stats["low"]),
        ("Panel Area",        "105 m²"),
        ("No. of Modules",    "40 × 550 W"),
    ]
    ax4.set_title("System Summary", fontweight="bold", pad=10)
    for i, (label, value) in enumerate(metrics):
        y_pos = 0.88 - i * 0.115
        ax4.text(0.05, y_pos, label + ":", fontsize=10, color="#555",
                 transform=ax4.transAxes, va="center")
        ax4.text(0.95, y_pos, value, fontsize=10, fontweight="bold",
                 color="#1565C0", transform=ax4.transAxes, va="center", ha="right")
        # Draw a thin separator line between rows
        if i < len(metrics) - 1:
            ax4.plot([0.03, 0.97], [y_pos - 0.055, y_pos - 0.055],
                     color="#BBDEFB", linewidth=0.8,
                     transform=ax4.transAxes, clip_on=False)

    plt.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    if show:
        plt.show()
    plt.close(fig)


def main() -> None:
    """Run the fixed Antalya case from any working directory."""
    try:
        df = load_monthly()
        dashboard(df, ROOT / "outputs/pv_analysis.png", plt.get_backend().lower() != "agg")
    except (OSError, BadZipFile, ValueError, KeyError) as exc:
        raise SystemExit(f"Analysis failed: {exc}") from exc
    stats = summarize(df)
    print(f"Simulated monthly sum: {stats['total']:,} kWh (PVsyst annual row: 31,613 kWh)")
    print(f"Specific yield: {stats['specific']:.1f} kWh/kWp/year")
    print(f"Monthly average: {stats['average']:.0f} kWh")
    print(f"Peak: {stats['peak']} | Lowest: {stats['low']} | Report PR: {REPORT_PR}%")
    mae, r2 = baseline(df)
    print(f"Linear regression (in-sample only): MAE {mae:.0f} kWh | R2 {r2:.3f}")
    print("Saved outputs/pv_analysis.png")


if __name__ == "__main__":
    main()
