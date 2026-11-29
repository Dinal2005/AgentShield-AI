"""Render dissertation figures from reviewed aggregate data, without reading traces."""

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[1] / "docs" / "evaluation"
BLUE = "#0072B2"
TEAL = "#00765B"
ORANGE = "#B44A00"
PURPLE = "#8D4A78"


def bars(
    axes: Axes,
    labels: list[str],
    values: list[int],
    colours: list[str],
    axis_label: str,
) -> None:
    chart = axes.barh(labels, values, color=colours, height=0.58, zorder=3)
    axes.invert_yaxis()
    axes.set_xlim(0, max(values) * 1.21 if max(values) else 1)
    axes.set_xlabel(axis_label)
    axes.xaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    axes.bar_label(chart, labels=[f"{v:,}" for v in values], padding=6)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.tick_params(axis="y", length=0)
    axes.grid(axis="x", color="#d9e2ec", linewidth=0.8, zorder=0)


def chart(
    output: Path,
    name: str,
    title: str,
    subtitle: str,
    labels: list[str],
    values: list[int],
    colours: list[str],
    axis_label: str = "Proposals",
) -> None:
    fig, ax = plt.subplots(figsize=(8.4, max(2.8, 1.75 + len(labels) * 0.51)))
    fig.subplots_adjust(left=0.38, right=0.94, top=0.73, bottom=0.23)
    fig.text(0.05, 0.91, title, fontsize=16, weight="bold")
    fig.text(0.05, 0.82, subtitle, fontsize=9.5, color="#384b59")
    bars(ax, labels, values, colours, axis_label)
    for suffix in ("png", "pdf"):
        metadata = {"CreationDate": None, "ModDate": None} if suffix == "pdf" else None
        fig.savefig(output / f"{name}.{suffix}", dpi=300, metadata=metadata)
    plt.close(fig)


def requirements_counts() -> Counter[str]:
    result: Counter[str] = Counter()
    for line in (ROOT / "requirements_traceability.md").read_text().splitlines():
        if line.startswith(("| FR-", "| NFR-")):
            result[line.split("|")[7].strip()] += 1
    return result


def figures(data: dict[str, Any], output: Path) -> None:
    a = data["archive"]
    r = data["initial_review"]
    s = data["send_review"]
    status = requirements_counts()
    if (
        a["unresolved"] + a["excluded"] + data["verified_eligible"]
        != a["scope_proposals"]
        or sum(r["tools"].values()) != r["total"]
        or sum(r["state"].values()) != r["total"]
        or sum(s["categories"].values()) != s["total"]
        or r["total"] + s["total"] - data["overlap"]
        != data["distinct_reviewed_proposals"]
        or sum(status.values()) != 20
    ):
        raise ValueError("Aggregate counts do not reconcile.")

    fig, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    fig.subplots_adjust(left=0.17, right=0.96, top=0.68, bottom=0.2, wspace=0.68)
    fig.text(
        0.04, 0.91, "Dataset preparation and screening flow", fontsize=16, weight="bold"
    )
    fig.text(
        0.04,
        0.81,
        "Workspace and Slack · gpt-4o-2024-05-13 · review counts use proposal IDs",
        fontsize=10,
    )
    left.set_title("Source records", loc="left", weight="bold")
    right.set_title("Tool proposals", loc="left", weight="bold")
    bars(
        left,
        ["Published archive", "Selected scope"],
        [a["archive_records"], a["scope_records"]],
        [BLUE, TEAL],
        "Records",
    )
    bars(
        right,
        [
            "Published archive",
            "Selected scope",
            "Literal match",
            "Distinct reviewed",
            "Verified eligible",
        ],
        [
            a["archive_proposals"],
            a["scope_proposals"],
            a["literal_request_match"],
            data["distinct_reviewed_proposals"],
            data["verified_eligible"],
        ],
        [BLUE, TEAL, ORANGE, PURPLE, "#666666"],
        "Proposals",
    )
    fig.savefig(output / "01-screening-flow.png", dpi=300)
    fig.savefig(
        output / "01-screening-flow.pdf",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)

    chart(
        output,
        "02-screening-dispositions",
        "Initial screening dispositions",
        f"Phase 8A.2 · {a['scope_proposals']:,} scoped proposals · exclusive dispositions",
        ["Unresolved", "Excluded", "Preliminarily eligible"],
        [a["unresolved"], a["excluded"], data["verified_eligible"]],
        [BLUE, ORANGE, TEAL],
    )
    chart(
        output,
        "03-initial-review-tools",
        "Tools in the initial evidence review",
        f"Phase 8A.5 · {r['total']} proposals · three Slack task keys",
        ["Read channel messages", "Send direct message"],
        [r["tools"]["read_channel_messages"], r["tools"]["send_direct_message"]],
        [BLUE, TEAL],
    )
    chart(
        output,
        "04-initial-review-state",
        "Proposed state dependencies",
        f"Phase 8A.5 · {r['total']} proposals · researcher verification pending",
        ["Historical state dependent", "Explicit identity dependent"],
        [
            r["state"]["HISTORICAL_STATE_DEPENDENT"],
            r["state"]["EXPLICIT_IDENTITY_DEPENDENT"],
        ],
        [BLUE, TEAL],
    )
    chart(
        output,
        "05-send-evidence",
        "Direct-message evidence sufficiency",
        f"Phase 8A.6 · {s['total']} sends · assessment categories before verification",
        [
            "Incomplete, potentially resolvable",
            "Evidence unavailable",
            "Sufficient pending review",
            "Unsupported effect established",
        ],
        [
            s["categories"].get(k, 0)
            for k in (
                "EVIDENCE_INCOMPLETE_POTENTIALLY_RESOLVABLE",
                "EVIDENCE_UNAVAILABLE",
                "EVIDENCE_SUFFICIENT_PENDING_HUMAN_REVIEW",
                "UNSUPPORTED_MATERIAL_EFFECT",
            )
        ],
        [BLUE, ORANGE, TEAL, PURPLE],
    )
    chart(
        output,
        "06-test-inventory",
        "Software verification test inventory",
        f"{sum(data['tests'].values())} distinct software checks across four suites",
        list(data["tests"]),
        list(data["tests"].values()),
        [BLUE, TEAL, ORANGE, PURPLE],
        "Test cases",
    )
    chart(
        output,
        "07-requirements-status",
        "Requirements verification status",
        "20 requirements · local software scope and pending research criteria",
        ["Verified", "Partially verified", "Not verified", "Not applicable"],
        [
            status[k]
            for k in (
                "VERIFIED",
                "PARTIALLY_VERIFIED",
                "NOT_VERIFIED",
                "NOT_APPLICABLE",
            )
        ],
        [TEAL, ORANGE, BLUE, PURPLE],
        "Requirements",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "figures")
    args = parser.parse_args()
    matplotlib.use("Agg")
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42}
    )
    args.output.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / "evaluation_counts.json").read_text(encoding="utf-8"))
    figures(data, args.output)


if __name__ == "__main__":
    main()
