"""Create the figures of Chapter 4 as PDF files.

Usage: uv run --with matplotlib python analysis/figures.py [--output figures] [--png]

Run it after analyze.py (level majority) and splits.py. The script only draws:
every number comes from the tables in results/analysis/. The only value computed
here is the 95 % Wilson interval of fig-accuracy. --with matplotlib installs the
plotting package for this call only, so that pyproject.toml and uv.lock stay as
they were frozen.

Files (width 17 cm, the text width of the thesis, so include them with
width=\\linewidth; the font size is then the same in every figure):
- fig-accuracy     accuracy per model and condition with intervals (Section 4.2)
- fig-differences  differences between the conditions with intervals (4.2)
- fig-classes      accuracy per complexity class (4.2)
- fig-revenue      questions with and without the term "revenue" (4.2)
- fig-outcomes     distribution of the four outcomes (4.3)
- fig-outofscope   coverage gaps and unanswerable questions (4.4)
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.transforms import ScaledTranslation  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/analysis"
CM = 1 / 2.54  # centimetres to inches
WIDTH = 17 * CM

CONDITIONS = ["A", "B", "C", "D"]
CONDITION_NAMES = {"A": "A: schema only", "B": "B: schema and definitions", "C": "C: semantic layer", "D": "D: router"}
# grey for the baseline without definitions; the three hues stay distinguishable with colour blindness
CONDITION_COLOURS = {"A": "#8c8c8c", "B": "#257de0", "C": "#f47230", "D": "#00b894"}
MODELS = {"opus": ("Claude Opus 5.6", "primary"), "sol": ("GPT-6.2 Sol", "primary"),
          "qwen4": ("Qwen4-35B-A3B", "primary"), "haiku": ("Claude Haiku 5.5", "small primary"),
          "gemma": ("Gemma 4 12B", "small primary"), "astra": ("GPT-6.2 Astra", "exploratory, one run")}
SHORT_NAMES = {"opus": "Claude\nOpus 5.6", "sol": "GPT-6.2\nSol", "qwen4": "Qwen4-\n35B-A3B",
               "haiku": "Claude\nHaiku 5.5", "gemma": "Gemma 4\n12B", "astra": "GPT-6.2 Astra\n(exploratory)"}
# failures first, so that they start at the baseline and can be compared
OUTCOMES = {"silently_wrong": ("silently wrong", "#dc3c3d"), "error": ("error", "#f2a600"),
            "abstention": ("abstention", "#257de0"), "correct": ("correct", "#dedede")}
CLASSES = {"single_fact": "single\nfact", "multi_dim": "multi-\ndim.", "time_comparison": "time",
           "ratio_derived": "ratio"}
INK, SOFT_INK, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
MARGIN = -10  # margin of H5 in percentage points (freeze protocol, Section 7.3)

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "TeX Gyre Heros", "DejaVu Sans"],
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 8,
    "legend.fontsize": 9, "text.color": INK, "axes.labelcolor": SOFT_INK, "xtick.color": SOFT_INK,
    "ytick.color": SOFT_INK, "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "xtick.major.size": 0, "ytick.major.size": 0, "axes.axisbelow": True,
    "pdf.fonttype": 42})  # 42: text stays text in the PDF


def read(name):
    """Read one table of results/analysis and name the model column "model"."""
    path = TABLES / f"{name}.csv"
    if not path.exists():
        raise SystemExit(f"{path.relative_to(ROOT)} not found: run analyze.py and splits.py first")
    return pd.read_csv(path).rename(columns={"model_alias": "model"})


def percent_axis(axis, top=100, label=True):
    """Set up a vertical axis from 0 to 100 % with thin grid lines."""
    axis.set_ylim(0, top)
    axis.set_yticks([0, 25, 50, 75, 100])
    axis.grid(axis="y", color=GRID, linewidth=0.6)
    axis.spines["left"].set_visible(False)
    if not label:
        axis.tick_params(labelleft=False)


def panel_title(axis, title, subtitle):
    """Write a bold title and a small second line above a panel."""
    axis.set_title(title, loc="left", pad=15, fontweight="bold")
    axis.text(0, 1, subtitle, transform=axis.transAxes + ScaledTranslation(0, 4 / 72, axis.figure.dpi_scale_trans),
              color=SOFT_INK, fontsize=8, va="bottom")


def row_names():
    """Model names for the rows of a figure; the exploratory model is marked."""
    return [name + ("\n(exploratory)" if role.startswith("exploratory") else "") for name, role in MODELS.values()]


def condition_legend(figure, **options):
    """Legend of the four conditions below the panels."""
    handles = [Patch(color=CONDITION_COLOURS[condition], label=CONDITION_NAMES[condition]) for condition in CONDITIONS]
    figure.legend(handles=handles, loc="lower center", ncols=4, frameon=False, handlelength=1, handleheight=1,
                  columnspacing=1.6, **options)


def condition_bars(axis, values, errors=None, font_size=8):
    """Draw four bars (A to D) with their value on top.

    Args:
        axis (matplotlib.axes.Axes): The panel.
        values (list[float]): Accuracy per condition in percent.
        errors (list[tuple[float, float]], optional): Interval per condition in percent.
        font_size (float, optional): Size of the values. Defaults to 8.
    """
    for position, condition in enumerate(CONDITIONS):
        value = values[position]
        axis.bar(position, value, width=0.66, color=CONDITION_COLOURS[condition])
        top = value
        if errors:
            low, high = errors[position]
            axis.plot([position, position], [low, high], color=INK, linewidth=1, solid_capstyle="butt")
            top = max(value, high)
        axis.text(position, top + 2, f"{value:.0f}", ha="center", va="bottom", fontsize=font_size)
    axis.set_xticks(range(4), CONDITIONS)
    axis.set_xlim(-0.6, 3.6)


def figure_accuracy():
    """Accuracy per model and condition on the in-scope questions (majority of three runs)."""
    table = read("effects_by_model_majority").set_index("model")
    figure, axes = plt.subplots(2, 3, figsize=(WIDTH, 11 * CM), sharey=True)
    for axis, model in zip(axes.flat, MODELS):
        row = table.loc[model]
        questions = int(row["n_questions"])
        shares = [row[f"accuracy_{condition}"] for condition in CONDITIONS]
        errors = [tuple(100 * limit for limit in proportion_confint(round(share * questions), questions,
                                                                   method="wilson")) for share in shares]
        condition_bars(axis, [100 * share for share in shares], errors)
        percent_axis(axis, top=112)
        panel_title(axis, *MODELS[model])
    for axis in axes[:, 0]:
        axis.set_ylabel("Accuracy (%)")
    figure.subplots_adjust(left=0.075, right=0.995, top=0.91, bottom=0.12, hspace=0.5, wspace=0.1)
    condition_legend(figure)
    return figure


def figure_differences():
    """Differences between two conditions per model, with Newcombe intervals."""
    table = read("tests_majority")
    panels = [("B", "A", "H1, H6a"), ("C", "B", "H2, H6a"), ("C", "A", "H3, H6a"), ("D", "C", "H5, H6a")]
    figure, axes = plt.subplots(2, 2, figsize=(WIDTH, 11 * CM), sharex=True, sharey=True)
    positions = {model: -index - (0.5 if model == "astra" else 0) for index, model in enumerate(MODELS)}
    for axis, (first, second, hypotheses) in zip(axes.flat, panels):
        rows = table[table.test == f"McNemar {first} vs {second}"].set_index("model")
        axis.axvline(0, color=SOFT_INK, linewidth=0.8)
        for model, height in positions.items():
            row = rows.loc[model]
            significant = row["p_holm"] < 0.05
            axis.plot([row["ci_low_pp"], row["ci_high_pp"]], [height, height], color=CONDITION_COLOURS["B"],
                      linewidth=1.5, solid_capstyle="butt")
            axis.plot(row["diff_pp"], height, "o", markersize=6, markeredgewidth=1.5,
                      markeredgecolor=CONDITION_COLOURS["B"],
                      markerfacecolor=CONDITION_COLOURS["B"] if significant else "white")
        if (first, second) == ("D", "C"):
            axis.axvline(MARGIN, color=SOFT_INK, linewidth=1, dashes=(5, 3))
            axis.text(MARGIN - 1.5, positions["astra"], "margin\n\u221210", ha="right", va="center", fontsize=8,
                      color=SOFT_INK)
        axis.set_title(f"{first} minus {second}", loc="left", fontweight="bold")
        axis.set_title(hypotheses, loc="right", fontsize=8, color=SOFT_INK)
        axis.grid(axis="x", color=GRID, linewidth=0.6)
        axis.spines["left"].set_visible(False)
        axis.set_xlim(-30, 76)
        axis.set_xticks(range(-20, 61, 20), ["\u221220", "0", "+20", "+40", "+60"])
        axis.set_yticks(list(positions.values()), row_names())
        axis.tick_params(axis="y", labelsize=9, labelcolor=INK)
        axis.set_ylim(positions["astra"] - 0.6, 0.6)
    for axis in axes[1]:
        axis.set_xlabel("Difference in percentage points")
    marker = {"color": CONDITION_COLOURS["B"], "marker": "o", "markersize": 6, "markeredgewidth": 1.5, "linewidth": 1.5}
    figure.legend(handles=[Line2D([], [], **marker, label="significant after Holm correction"),
                           Line2D([], [], **marker, markerfacecolor="white", label="not significant")],
                  loc="lower center", ncols=2, frameon=False, columnspacing=2.5)
    figure.subplots_adjust(left=0.175, right=0.99, top=0.945, bottom=0.185, hspace=0.24, wspace=0.07)
    return figure


def figure_classes():
    """Accuracy per complexity class, condition, and model (share of runs) as a shaded table."""
    table = read("accuracy_by_class").set_index(["model", "complexity_class"])
    # one hue: white for 100 %, darker for lower accuracy, so that the weak points stand out
    shades = LinearSegmentedColormap.from_list("weak", ["#1757ac", "#338ced", "#84b9f3", "#cce3fd", "#ffffff"])
    figure, axes = plt.subplots(1, 4, figsize=(WIDTH, 7.2 * CM), sharey=True)
    for axis, condition in zip(axes, CONDITIONS):
        values = [[100 * table.loc[(model, name), condition] for name in CLASSES] for model in MODELS]
        axis.pcolormesh(values, cmap=shades, vmin=0, vmax=100, edgecolors="#d5d5d5", linewidth=0.6)
        for row, line in enumerate(values):
            for column, value in enumerate(line):
                axis.text(column + 0.5, row + 0.5, f"{value:.0f}", ha="center", va="center", fontsize=9,
                          color="white" if value < 45 else INK)
        panel_title(axis, *CONDITION_NAMES[condition].split(": "))
        axis.set_xticks([position + 0.5 for position in range(len(CLASSES))], CLASSES.values())
        axis.tick_params(axis="x", labelsize=8)
        axis.set_yticks([position + 0.5 for position in range(len(MODELS))], row_names())
        axis.tick_params(axis="y", labelsize=9, labelcolor=INK)
        axis.spines[["left", "bottom"]].set_visible(False)
    axes[0].invert_yaxis()
    figure.subplots_adjust(left=0.175, right=0.995, top=0.85, bottom=0.13, wspace=0.07)
    return figure


def two_row_bars(rows):
    """Draw a grid of bars: one column per model, one row per group of questions.

    Args:
        rows (list[tuple[str, pandas.DataFrame]]): Heading and table per row; the
            table has the index "model" and one column per condition (shares).

    Returns:
        matplotlib.figure.Figure: The figure.
    """
    figure, axes = plt.subplots(2, 6, figsize=(WIDTH, 11.4 * CM), sharey=True)
    figure.subplots_adjust(left=0.075, right=0.995, top=0.835, bottom=0.11, hspace=0.52, wspace=0.12)
    for index, (heading, table) in enumerate(rows):
        for axis, model in zip(axes[index], MODELS):
            condition_bars(axis, [100 * table.loc[model, condition] for condition in CONDITIONS], font_size=7.5)
            percent_axis(axis, top=112)
            if index == 0:
                axis.set_title(SHORT_NAMES[model], pad=5, fontsize=8, color=SOFT_INK)
        axes[index, 0].set_ylabel("Accuracy (%)")
        # the heading stands above the model names in the first row, directly above the bars in the second
        height = axes[index, 0].get_position().y1 + (0.095 if index == 0 else 0.02)
        figure.text(axes[index, 0].get_position().x0, height, heading, fontweight="bold", va="bottom")
    condition_legend(figure)
    return figure


def figure_revenue():
    """Accuracy on questions that need the definition of "revenue" and on the others."""
    table = read("splits_majority")
    table = table[(table.split == "revenue_term") & table.model.isin(MODELS)]
    rows = []
    headings = {"yes": "questions that need the definition of \u201crevenue\u201d", "no": "other questions"}
    for group, heading in headings.items():
        part = table[table.group == group].set_index("model")
        number = int(part["n_questions"].iloc[0])
        rows.append((f"{number} {heading}", part.rename(columns=lambda name: name.replace("accuracy_", ""))))
    return two_row_bars(rows)


def figure_out_of_scope():
    """Accuracy on the questions outside the semantic layer (share of runs)."""
    table = read("accuracy_by_class")
    return two_row_bars([(heading, table[table.complexity_class == name].set_index("model"))
                         for name, heading in (("coverage_gap", "Coverage gaps: an answer is correct"),
                                               ("unanswerable", "Unanswerable questions: a refusal is correct"))])


def figure_outcomes():
    """Distribution of the four outcomes per model and condition (all 90 questions, share of runs)."""
    table = read("outcome_distribution").set_index(["model", "condition"])
    figure, axes = plt.subplots(2, 3, figsize=(WIDTH, 11 * CM), sharey=True)
    for axis, model in zip(axes.flat, MODELS):
        for position, condition in enumerate(CONDITIONS):
            bottom = 0
            for outcome, (_, colour) in OUTCOMES.items():
                share = 100 * table.loc[(model, condition), outcome]
                # a white edge separates the parts; very small parts would disappear behind it
                axis.bar(position, share, bottom=bottom, width=0.66, color=colour, edgecolor="white",
                         linewidth=0.8 if share > 3 else 0)
                if outcome == "silently_wrong" and share >= 10:
                    axis.text(position, bottom + share / 2, f"{share:.0f}", ha="center", va="center", fontsize=8,
                              color="white")
                bottom += share
        axis.set_xticks(range(4), CONDITIONS)
        axis.set_xlim(-0.6, 3.6)
        percent_axis(axis)
        panel_title(axis, *MODELS[model])
    for axis in axes[:, 0]:
        axis.set_ylabel("Share of runs (%)")
    figure.subplots_adjust(left=0.075, right=0.995, top=0.91, bottom=0.12, hspace=0.5, wspace=0.1)
    figure.legend(handles=[Patch(color=colour, label=name) for name, colour in OUTCOMES.values()], loc="lower center",
                  ncols=4, frameon=False, handlelength=1, handleheight=1, columnspacing=2)
    return figure


FIGURES = {"fig-accuracy": figure_accuracy, "fig-differences": figure_differences, "fig-classes": figure_classes,
           "fig-revenue": figure_revenue, "fig-outcomes": figure_outcomes, "fig-outofscope": figure_out_of_scope}


def main():
    """Command-line entry point: write all figures."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="figures", help="folder for the files (default: figures)")
    parser.add_argument("--png", action="store_true", help="also write PNG files, for a quick look")
    args = parser.parse_args()
    output = Path(args.output) if Path(args.output).is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    for name, draw in FIGURES.items():
        figure = draw()
        # without a date in the file, the same data always give the same PDF
        figure.savefig(output / f"{name}.pdf", metadata={"CreationDate": None})
        if args.png:
            figure.savefig(output / f"{name}.png", dpi=200)
        plt.close(figure)
        print(f"{name} -> {output / name}.pdf")


if __name__ == "__main__":
    main()
