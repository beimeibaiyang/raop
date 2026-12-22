#!/usr/bin/env python3
"""Recompute the manuscript's reported aggregates from public CSV files."""

from __future__ import annotations

import csv
import math
import statistics
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
METRICS = {
    "DRWL": "DRWL",
    "vias": "#DRVias",
    "DRC": "#DRCs",
    "PT": "place_design_time",
    "RT": "DR Total Time (s)",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def geometric_mean(values: list[float]) -> float:
    if not values or any(value <= 0 for value in values):
        raise ValueError("geometric means require nonempty positive values")
    return math.exp(sum(math.log(value) for value in values) / len(values))


def ratio_summary(candidate: dict[str, float], reference: dict[str, float]):
    if candidate.keys() != reference.keys():
        raise ValueError("candidate and reference design sets differ")
    ratios = [candidate[design] / reference[design] for design in candidate]
    return {
        "ratio": geometric_mean(ratios),
        "change": 100.0 * (geometric_mean(ratios) - 1.0),
        "median": statistics.median(100.0 * (ratio - 1.0) for ratio in ratios),
        "wtl": (
            sum(ratio < 1.0 for ratio in ratios),
            sum(ratio == 1.0 for ratio in ratios),
            sum(ratio > 1.0 for ratio in ratios),
        ),
    }


def assert_close(actual: float, expected: float, tolerance: float = 5e-6) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(f"expected {expected}, obtained {actual}")


def load_main_table():
    path = ROOT / "results/ispd2015/main/table1_e0_e1_e4.csv"
    rows = read_csv(path)
    if len(rows) != 21 or rows[-1]["design"] != "average_ratio_vs_E4":
        raise AssertionError("unexpected ISPD 2015 main-table shape")
    data_rows, aggregate_row = rows[:-1], rows[-1]
    groups = {}
    for group in ("E0", "E1", "E4"):
        groups[group] = {
            metric: {
                row["design"]: float(row[f"{group}_{suffix}"])
                for row in data_rows
            }
            for metric, suffix in {
                "DRWL": "DRWL",
                "vias": "DRVias",
                "DRC": "DRCs",
                "PT": "PT_s",
                "RT": "RT_s",
            }.items()
        }
    return groups, aggregate_row


def load_simple_variant(path: Path):
    rows = read_csv(path)
    expected = 20 if "ispd2015" in path.parts else 8
    if len(rows) != expected or len({row["design"] for row in rows}) != expected:
        raise AssertionError(f"unexpected row count in {path}: {len(rows)}")
    return {
        metric: {row["design"]: float(row[column]) for row in rows}
        for metric, column in METRICS.items()
    }


# Numeric cells displayed in Tables II and III, in METRICS order.
DISPLAYED_MEANS = {
    "E0": "1.00 1.01 18.29 0.23 1.38",
    "E1": "1.02 0.98 1.56 0.49 1.15",
    "E4": "1.00 1.00 1.00 1.00 1.00",
    "E2": "0.99 1.01 2.62 1.02 1.00",
    "E2b": "0.99 1.00 2.39 1.03 0.77",
    "E2c": "1.00 1.00 2.10 0.63 0.96",
    "E3": "1.00 1.00 1.05 1.03 0.98",
    "E5a": "1.00 1.00 2.54 0.95 1.02",
    "E5b": "1.00 1.00 1.03 0.97 1.02",
    "E5c": "1.00 1.00 1.05 1.01 0.99",
}


def check_display(group, values):
    displayed = " ".join(f"{v:.2f}" for v in values)
    require(displayed == DISPLAYED_MEANS[group], (group, displayed))


def check_ispd_main(groups, aggregate_row):
    print("ISPD 2015 main comparison")
    for reference, expected_reduction, expected_wtl in (
        ("E0", 73.8166585395, (19, 0, 1)),
        ("E1", 27.4861678692, (18, 0, 2)),
    ):
        summary = ratio_summary(groups["E4"]["DRC"], groups[reference]["DRC"])
        reduction = -summary["change"]
        assert_close(reduction, expected_reduction)
        if summary["wtl"] != expected_wtl:
            raise AssertionError(f"unexpected E4/{reference} W/T/L")
        print(f"  E4 vs {reference}: DRC reduction {reduction:.2f}%; W/T/L {summary['wtl']}")

    for group in ("E0", "E1", "E4"):
        means = []
        for metric, suffix in {
            "DRWL": "DRWL",
            "vias": "DRVias",
            "DRC": "DRCs",
            "PT": "PT_s",
            "RT": "RT_s",
        }.items():
            ratios = [
                groups[group][metric][design] / groups["E4"][metric][design]
                for design in groups["E4"][metric]
            ]
            actual = sum(ratios) / len(ratios)
            means.append(actual)
            expected = float(aggregate_row[f"{group}_{suffix}"])
            assert_close(actual, expected, tolerance=1e-12)
        check_display(group, means)
    print("  Table II arithmetic ratio row: PASS")


def check_ispd_ablations(groups):
    print("ISPD 2015 controls and branch ablations")
    files = {
        "E2": "E2_fixed_scalar.csv",
        "E2b": "E2b_fixed_xy.csv",
        "E2c": "E2c_fixed_no_deflation.csv",
        "E3": "E3_static_selector.csv",
        "E5a": "E5a_without_legacy.csv",
        "E5b": "E5b_without_xy.csv",
        "E5c": "E5c_without_no_deflation.csv",
    }
    variants = {
        group: load_simple_variant(ROOT / "results/ispd2015/ablations" / name)
        for group, name in files.items()
    }
    variants["E4"] = groups["E4"]

    published = {
        row["experiment"]: row
        for row in read_csv(
            ROOT / "results/ispd2015/ablations/table2_ablation_average_ratios.csv"
        )
    }
    suffixes = {
        "DRWL": "DRWL_avg_ratio_vs_E4",
        "vias": "DRVias_avg_ratio_vs_E4",
        "DRC": "DRCs_avg_ratio_vs_E4",
        "PT": "PT_avg_ratio_vs_E4",
        "RT": "RT_avg_ratio_vs_E4",
    }
    require(published.keys() == variants.keys() and len(read_csv(
        ISPD / "ablations/table2_ablation_average_ratios.csv")) == 8, "Table III rows")
    for group in variants:
        require(variants[group]["DRC"].keys() == groups["E4"]["DRC"].keys(), group)
        means = []
        for metric, column in suffixes.items():
            ratios = [
                variants[group][metric][design] / groups["E4"][metric][design]
                for design in groups["E4"][metric]
            ]
            means.append(sum(ratios) / len(ratios))
            assert_close(
                means[-1],
                float(published[group][column]),
                tolerance=1e-12,
            )
        check_display(group, means)
    print("  Table III arithmetic ratios: PASS")

    for group, expected, expected_wtl in (
        ("E2", 21.22, (11, 8, 1)),
        ("E3", 4.16, (6, 14, 0)),
    ):
        summary = ratio_summary(groups["E4"]["DRC"], variants[group]["DRC"])
        assert_close(-summary["change"], expected, tolerance=0.005)
        if summary["wtl"] != expected_wtl:
            raise AssertionError(f"unexpected E4/{group} W/T/L")
        print(f"  E4 vs {group}: DRC reduction {-summary['change']:.2f}%; W/T/L {summary['wtl']}")

    expected_branch = {
        "E5a": (1, 96.86, -96.86, (1, 0, 0)),
        "E5b": (5, 8.78, -2.35, (4, 0, 1)),
        "E5c": (6, 13.21, -12.53, (6, 0, 0)),
    }
    for group, (count, reduction, median, wtl) in expected_branch.items():
        affected = {
            design
            for design in groups["E4"]["DRC"]
            if groups["E4"]["DRC"][design] != variants[group]["DRC"][design]
        }
        summary = ratio_summary(
            {design: groups["E4"]["DRC"][design] for design in affected},
            {design: variants[group]["DRC"][design] for design in affected},
        )
        if len(affected) != count or summary["wtl"] != wtl:
            raise AssertionError(f"unexpected affected-case record for {group}")
        assert_close(-summary["change"], reduction, tolerance=0.005)
        assert_close(summary["median"], median, tolerance=0.005)
        print(f"  E4 vs {group}, affected cases: n={count}, reduction {-summary['change']:.2f}%")
    return {**groups, **variants}


def check_selector_records():
    print("Table V selector allocation and threshold stability")
    trace = read_csv(
        ROOT / "results/ispd2015/decision_trace/decision_trace_and_margins.csv"
    )
    allocation = Counter(row["base_category"] for row in trace)
    expected = Counter({"legacy": 1, "xy": 5, "no_deflation": 6, "scalar": 8})
    if allocation != expected:
        raise AssertionError(f"unexpected selector allocation: {allocation}")
    stability = read_csv(
        ROOT / "results/ispd2015/thresholds/configuration_stability.csv"
    )
    by_threshold = read_csv(ISPD / "thresholds/threshold_stability.csv")
    require(len(stability) == 20 and len(by_threshold) == 5, "OAT coverage")
    for row in by_threshold:
        conf = [r for r in stability if r["threshold"] == row["threshold"]]
        require({int(r["delta_percent"]) for r in conf} == {-10, -5, 5, 10}
                and sum(int(r["unchanged_count"]) for r in conf) ==
                int(row["unchanged_decisions"]) == 80 - int(row["changed_decisions"]),
                row["threshold"])
    unchanged = sum(int(row["unchanged_count"]) for row in stability)
    changed_designs = {
        design
        for row in stability
        for design in row["changed_designs"].split(";")
        if design
    }
    if unchanged != 394 or len(changed_designs) != 3:
        raise AssertionError("threshold-stability totals do not match the manuscript")
    changes = read_csv(
        ROOT / "results/ispd2015/thresholds/classification_changes.csv"
    )
    if len(changes) != 6 or {row["threshold"] for row in changes} != {
        "top1_mass",
        "hv_imbalance",
    }:
        raise AssertionError("unexpected threshold classification-change record")
    print(f"  allocation {dict(allocation)}; OAT unchanged {unchanged}/400; fully stable 17/20")


def check_iccad_standard():
    print("Tables VI and VII: ICCAD 2017 standard comparison")
    data = {
        group: load_simple_variant(ROOT / "results/iccad2017_standard" / filename)
        for group, filename in {
            "E0": "E0_no_inflation.csv",
            "E1": "E1_fixed_legacy.csv",
            "E4": "E4_raop.csv",
        }.items()
    }
    for reference, expected_reduction, expected_wtl in (
        ("E0", 30.4367811199, (5, 0, 3)),
        ("E1", 7.5667438775, (3, 0, 5)),
    ):
        summary = ratio_summary(data["E4"]["DRC"], data[reference]["DRC"])
        assert_close(-summary["change"], expected_reduction)
        if summary["wtl"] != expected_wtl:
            raise AssertionError(f"unexpected ICCAD E4/{reference} W/T/L")
        print(f"  E4 vs {reference}: DRC reduction {-summary['change']:.2f}%; W/T/L {summary['wtl']}")
    for g, expected_row in (("E0", [1.020, 1.005, 1.824, 0.203, 1.040]),
                            ("E1", [1.031, 0.998, 1.144, 0.442, 0.895])):
        for metric, target in zip(METRICS, expected_row):
            mean = statistics.mean(data[g][metric][n] / x for n, x in data["E4"][metric].items())
            require(round(mean, 3) == target, (g, metric))
    # Per-design DRC counts in manuscript order.
    counts = {
        "des_perf_b_md1": (22883, 17273, 22908),
        "des_perf_b_md2": (21221, 16357, 21482),
        "edit_dist_1_md1": (189343, 43198, 31577),
        "edit_dist_a_md2": (570249, 357514, 428571),
        "fft_2_md2": (16958, 11331, 7554),
        "fft_a_md2": (10056, 9723, 9846),
        "fft_a_md3": (9867, 19392, 9917),
        "pci_bridge32_a_md1": (5916, 5761, 5826),
    }
    for design, expected_counts in counts.items():
        actual = tuple(g["DRC"][design] for g in (data["E0"], data["E1"], data["E4"]))
        require(actual == expected_counts, (design, actual))
    expected_e1 = {"DRWL": 1.0306549184, "vias": 0.9980966833, "DRC": 1.1436807795, "PT": 0.4420057597, "RT": 0.8947545003}
    for metric, expected in expected_e1.items():
        ratios = [
            data["E1"][metric][design] / data["E4"][metric][design]
            for design in data["E4"][metric]
        ]
        assert_close(sum(ratios) / len(ratios), expected)
    print("  Table VI arithmetic ratios: PASS")


def check_equal_route():
    print("Tables VIII and IX: ICCAD 2017 equal-route-opportunity control")
    e1 = load_simple_variant(ROOT / "results/iccad2017_equal_route/G1_EQB15.csv")
    e4 = load_simple_variant(ROOT / "results/iccad2017_equal_route/G4_EQB15.csv")
    # Per-design DRC counts in manuscript order.
    counts = {
        "des_perf_b_md1": (17785, 23215),
        "des_perf_b_md2": (16357, 21349),
        "edit_dist_1_md1": (48787, 34527),
        "edit_dist_a_md2": (393168, 433578),
        "fft_2_md2": (11499, 7711),
        "fft_a_md2": (12803, 9768),
        "fft_a_md3": (9891, 10097),
        "pci_bridge32_a_md1": (5795, 5921),
    }
    for design, expected_counts in counts.items():
        actual = tuple(g["DRC"][design] for g in (e1, e4))
        require(actual == expected_counts, (design, actual))
    expected = {
        "DRC": (0.958013, 2.128495, (3, 0, 5)),
        "DRWL": (0.982446, 0.938068, (3, 0, 5)),
        "vias": (1.004875, 1.580226, (1, 0, 7)),
        "PT": (1.051135, 6.786848, (2, 0, 6)),
        "RT": (1.292371, 7.575607, (2, 0, 6)),
    }
    for metric, (ratio, median, wtl) in expected.items():
        summary = ratio_summary(e4[metric], e1[metric])
        assert_close(summary["ratio"], ratio, tolerance=5e-7)
        assert_close(summary["median"], median, tolerance=5e-7)
        if summary["wtl"] != wtl:
            raise AssertionError(f"unexpected equal-route {metric} W/T/L")
        print(f"  {metric}: ratio {summary['ratio']:.6f}; change {summary['change']:+.2f}%; median {summary['median']:+.6f}%; W/T/L {wtl}")

    audit = read_csv(
        ROOT / "audit/iccad2017_equal_route/budget_audit_public.csv"
    )
    require({(r["variant"], r["design"]) for r in audit} ==
            {(v, n) for v in ("G1_EQB15", "G4_EQB15") for n in e1["DRC"]}, "audit keys")
    if len(audit) != 16 or any((r["status"], r["route_iters"], r["gr_calls"]) !=
                              ("PASS", "15", "16") for r in audit):
        raise AssertionError("equal-route opportunity audit is incomplete")
    print("  opportunity-count audit: 16/16 PASS")


ISPD = ROOT / "results/ispd2015"
LEGACY = "XPlace-Route (Fixed Legacy)"
POLICIES = {LEGACY: "E1", "Scalar": "E2", "XY": "E2b",
            "No-Deflation": "E2c", "RAOP": "E4"}
COLUMNS = dict(zip(METRICS, ("DRWL_um", "Vias", "DRC", "PT_s", "RT_s")))
CITATION = "Li et al., DAC 2025, Table I"


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def keyed(filename, *keys):
    rows = read_csv(ISPD / filename)
    index = {tuple(r[k] for k in keys): r for r in rows}
    require(len(index) == len(rows), f"duplicate key in {filename}")
    return index


def stats(ratios):
    gm = geometric_mean(ratios)
    counts = [sum((x > 1) - (x < 1) == i for x in ratios) for i in (-1, 0, 1)]
    return gm, "/".join(map(str, counts))


def check_fixed(groups):
    data = keyed("fixed_policy/S8_full_policy_per_design.csv", "Design", "Policy")
    summary = keyed("fixed_policy/S8a_fixed_policy_summary.csv", "Fixed_policy", "Metric")
    names = [n[4:] for n in groups["E4"]["DRC"]]
    require(len(names) == 20 and len(data) == 100 and len(summary) == 20, "S8 shape")
    for (n, policy), row in data.items():
        for metric, col in COLUMNS.items():
            require(float(row[col]) == groups[POLICIES[policy]][metric]["mgc_" + n],
                    (n, policy, metric))
    for n, policy, col, value in (
        ("matrix_mult_2", "XY", "DRC", 13193),
        ("matrix_mult_2", "Scalar", "Vias", 845931),
        ("fft_a", "RAOP", "Vias", 190199),
        ("superblue16_a", "RAOP", "DRWL_um", 31625516.772),
    ):
        require(float(data[n, policy][col]) == value, (n, policy, col))
    expected = {
        LEGACY: (0.7251, 27.49, "18/0/2", 2.4209, 1.0462),
        "Scalar": (0.7878, 21.22, "11/8/1", 0.9884, 1.0286),
        "XY": (0.8233, 17.67, "10/5/5", 0.9945, 1.3645),
        "No-Deflation": (0.6285, 37.15, "12/7/1", 1.7033, 1.4805),
    }
    for policy, target in expected.items():
        values = {}
        for metric, col in COLUMNS.items():
            row = summary[policy, metric]
            gm, wtl = stats([float(data[n, "RAOP"][col]) / float(data[n, policy][col])
                             for n in names])
            assert_close(gm, float(row["GM_RAOP_over_control"]), 1e-13)
            require(int(row["n"]) == 20 and wtl == row["WTL_RAOP_vs_control"],
                    (policy, metric, wtl))
            values[metric] = gm
        drc = values["DRC"]
        wins = summary[policy, "DRC"]["WTL_RAOP_vs_control"]
        result = (round(drc, 4), round(100 * (1 - drc), 2), wins,
                  round(values["PT"], 4), round(values["RT"], 4))
        require(result == target, (policy, result))
        if policy == "XY":
            require([round(100 * (values[k] - 1), 2) for k in ("DRWL", "vias")]
                    == [0.73, -0.42], "XY secondary metrics")
        print(f"  Table IV {policy}: {drc:.4f}, {result[1]:.2f}%, W/T/L {wins}, "
              f"PT {result[3]:.4f}, RT {result[4]:.4f}")
    print("Table S8 / Table S8(a): 100 records, 20/20 geometric means and W/T/L PASS")
    return data


def check_states(data):
    points = keyed("state_benefit/figure4_points.csv", "panel", "design")
    trace = keyed("decision_trace/decision_trace_and_margins.csv", "design")
    groups = keyed("state_benefit/S9_state_benefit_groups.csv", "Group")
    bins = {"H/V >= 3.0": [], "H/V < 3.0": [], "probe <= -0.10": [], "probe > -0.10": []}
    require(len(points) == 33 and len(groups) == 4, "state evidence shape")
    for (name,), row in trace.items():
        n = name[4:]
        if row["base_category"] == "legacy":
            continue
        for panel, key, alt in (("a", "hv_imbalance", "XY"),
                                ("b", "probe_overflow_gain", "No-Deflation")):
            if panel == "b" and row["base_category"] == "xy":
                continue
            x = float(row[key])
            scalar = int(data[n, "Scalar"]["DRC"])
            other = int(data[n, alt]["DRC"])
            point = points[panel, n]
            require((float(point["x"]), point["alternative"], int(point["scalar"]),
                     int(point["DRC"])) == (x, alt, scalar, other), (panel, n))
            assert_close(float(point["y"]), math.log(scalar / other), 1e-13)
            if panel == "a":
                group = "H/V >= 3.0" if x >= 3 else "H/V < 3.0"
            else:
                group = "probe <= -0.10" if x <= -0.10 else "probe > -0.10"
            bins[group].append(other / scalar)
    for key, ratios in bins.items():
        row = groups[key,]
        gm, wtl = stats(ratios)
        require(int(row["n"]) == len(ratios) and row["WTL_alternative_vs_reference"] == wtl
                and row["Reference"] == "Scalar"
                and row["Alternative"] == ("XY" if key.startswith("H/V") else "No-Deflation"), key)
        assert_close(gm, float(row["GM_DRC_ratio"]), 1e-13)
        print(f"  Table S9 {key}: n={len(ratios)}, GM {gm:.4f}, W/T/L {wtl}")
    print("Fig. 4: 19 + 14 coordinates PASS")


def check_observations(data):
    rows = keyed("quality_provenance/S13_single_run_quality_observations.csv", "Design")
    exceptions = {("matrix_mult_a", "No-Deflation"), ("matrix_mult_a", "RAOP"),
                  ("matrix_mult_b", "XY")}
    require(len(rows) == 2 and {k for k, r in data.items() if r["Quality_note"]} == exceptions,
            "S13 exception markers")
    for n, policy in exceptions:
        r = rows[n,]
        rec = data[n, policy]
        require(int(r["Runs"]) == 1 and float(r["Returned_seconds_not_RT"]) != float(rec["RT_s"])
                and all(float(r[k]) == float(rec[k]) for k in ("DRC", "DRWL_um", "Vias")), n)
    subset = keyed("threshold_sensitivity/S10_routed_threshold_sensitivity.csv", "Design", "Setting")
    defaults = {n for n, setting in subset if setting == "default"}
    require(defaults == {"matrix_mult_1", "matrix_mult_2", "superblue16_a"}
            and len(subset) == 9, "S10 coverage")
    # S10 uses RAOP stopping rules, including the 0.005 Legacy tolerance.
    # Only the default rows are matched to S8 RAOP. Timings are batch-specific.
    changes = read_csv(ISPD / "thresholds/classification_changes.csv")
    by_hash = {}
    for change in changes:
        prefix = "hv_" if change["threshold"] == "hv_imbalance" else "top1_"
        setting = prefix + format(float(change["perturbed_threshold"]), ".2f").replace(".", "p")
        n = change["design"][4:]
        r = subset[n, setting]
        require(r["Selected_policy"].lower() == change["rerun_verified_category"], (n, setting))
        outcome = (n, r["DRC"], r["RT_s"])
        require(by_hash.setdefault(change["def_sha256"], outcome) == outcome, (n, setting))
    require(len(by_hash) == 4, "S10 shared perturbation layouts")
    for n in defaults:
        require(subset[n, "default"]["DRC"] == data[n, "RAOP"]["DRC"], n)
    require(subset["matrix_mult_1", "top1_0p18"]["DRC"] == "14533", "S10 Legacy")
    print("Tables S10 and S13: 9 configurations, 3 defaults, 2 quality observations PASS")


def check_published(data):
    normalized = keyed("published_comparison/S11_common_baseline_normalized_DRC.csv", "Design")
    metrics = keyed("published_comparison/S12_DCGP_and_XPlaceRoute_all_metrics.csv",
                    "Design", "Method_source")
    require(len(normalized) == 20 and len(metrics) == 80, "published comparison shape")
    ratios = []
    for (n,), row in normalized.items():
        require(row["Published_source"] == CITATION, n)
        for method, key, local in (
            ("RAOP (local)", "RAOP_DRC_local", "RAOP"),
            ("XPlace-Route (local)", "XPlaceRoute_DRC_local", LEGACY),
            ("DCGP (published)", "DCGP_DRC_published", None),
            ("XPlace-Route (published)", "XPlaceRoute_DRC_published", None),
        ):
            r = metrics[n, method]
            require(r["DRC"] == row[key], (n, method))
            if local:
                require(all(float(r[k]) == float(data[n, local][k]) for k in COLUMNS.values()),
                        (n, method, "S8 vs S12"))
            else:
                require(r["Source"] == CITATION, method)
        q = ((int(row["RAOP_DRC_local"]) / int(row["XPlaceRoute_DRC_local"])) /
             (int(row["DCGP_DRC_published"]) / int(row["XPlaceRoute_DRC_published"])))
        assert_close(q, float(row["normalized_ratio_q"]), 1e-13)
        ratios.append(q)
    gm, wtl = stats(ratios)
    median = statistics.median(ratios)
    reduction = 100 * (1 - gm)
    require((round(gm, 4), round(reduction, 2), wtl, round(median, 4)) ==
            (0.9490, 5.10, "7/0/13", 1.0408), "normalized DCGP results")
    print(f"Table X / Tables S11 and S12: GM {gm:.4f}, {reduction:.2f}% lower normalized "
          f"ratio, W/T/L {wtl}, median {median:.4f} PASS")

def main() -> None:
    groups, aggregate_row = load_main_table()
    check_ispd_main(groups, aggregate_row)
    variants = check_ispd_ablations(groups)
    data = check_fixed(variants)
    check_selector_records()
    check_states(data)
    check_observations(data)
    check_iccad_standard()
    check_equal_route()
    check_published(data)
    readme = (ROOT / "README.md").read_text()
    require("| RAOP vs. Fixed No-Deflation | 37.15% | 12/7/1 |" in readme,
            "README No-Deflation DRC row")
    print("All public result checks passed.")


if __name__ == "__main__":
    main()
