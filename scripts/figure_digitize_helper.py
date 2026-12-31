#!/usr/bin/env python3
"""Pure-stdlib pixel-to-data calibration and back-projection helper for
Polio Phenotype Atlas Milestone M6 (v2.4).

Reads a calibration + raw pixel-coordinate JSON, fits either a 2D affine model
(removing scan skew when >=2 ticks exist on both axes) or independent 1D OLS
models (for categorical X), verifies tick RMS residuals, transforms pixel
coordinates to data coordinates for linear/log2/log10/categorical_ordered axes,
back-projects the SERIALIZED rounded data values back to pixel coordinates for
overlay verification, and emits strict v2.4 digitized_figure_points rows.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any


VALID_SCALES = {"linear", "log2", "log10", "categorical_ordered"}


def fwd_scale(val: float, scale: str) -> float:
    if scale == "linear":
        return float(val)
    if scale == "log2":
        if val <= 0:
            raise ValueError(f"Non-positive value {val} for log2 axis")
        return math.log2(val)
    if scale == "log10":
        if val <= 0:
            raise ValueError(f"Non-positive value {val} for log10 axis")
        return math.log10(val)
    raise ValueError(f"Unsupported numeric scale: {scale!r}")


def inv_scale(tval: float, scale: str) -> float:
    if scale == "linear":
        return float(tval)
    if scale == "log2":
        return 2.0 ** tval
    if scale == "log10":
        return 10.0 ** tval
    raise ValueError(f"Unsupported numeric scale: {scale!r}")


def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[pivot_row][col]) < 1e-12:
            raise ValueError("Singular calibration matrix; ticks may be collinear or identical")
        M[col], M[pivot_row] = M[pivot_row], M[col]
        piv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= piv
        for r in range(n):
            if r == col:
                continue
            factor = M[r][col]
            for j in range(col, n + 1):
                M[r][j] -= factor * M[col][j]
    return [M[i][n] for i in range(n)]


def fit_ols(X: list[list[float]], y: list[float]) -> list[float]:
    """Ordinary least squares beta = (X^T X)^-1 X^T y via normal equations."""
    m = len(X[0])
    XtX = [[0.0] * m for _ in range(m)]
    Xty = [0.0] * m
    for row, yi in zip(X, y):
        for i in range(m):
            Xty[i] += row[i] * yi
            for j in range(m):
                XtX[i][j] += row[i] * row[j]
    return solve_linear_system(XtX, Xty)


def fit_1d_affine(p_vals: list[float], u_vals: list[float]) -> tuple[float, float]:
    """Fit u = a + b * p."""
    if len(p_vals) < 2:
        raise ValueError("Need at least 2 calibration ticks per numeric axis")
    beta = fit_ols([[1.0, p] for p in p_vals], u_vals)
    return beta[0], beta[1]


def invert_2x2_affine(
    ax: float, bx: float, cx: float,
    ay: float, by: float, cy: float,
) -> tuple[float, float, float, float, float, float]:
    """Invert (u = ax + bx*px + cx*py, v = ay + by*px + cy*py) -> (px, py)."""
    det = bx * cy - cx * by
    if abs(det) < 1e-12:
        raise ValueError("Degenerate 2D affine calibration determinant")
    # [bx cx]^-1 = (1/det) [cy -cx; -by bx]
    ipx_u = cy / det
    ipx_v = -cx / det
    ipy_u = -by / det
    ipy_v = bx / det
    ipx_0 = -(ipx_u * ax + ipx_v * ay)
    ipy_0 = -(ipy_u * ax + ipy_v * ay)
    return ipx_0, ipx_u, ipx_v, ipy_0, ipy_u, ipy_v


def round_sig(val: float, sig: int = 4) -> float:
    if val == 0.0:
        return 0.0
    if not math.isfinite(val):
        raise ValueError(f"Non-finite digitized value: {val}")
    return float(f"{val:.{sig}g}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Calibrate pixel reads and build overlay_spec + v2.4 rows.")
    parser.add_argument("--input", required=True, help="Calibration & raw pixel JSON input.")
    parser.add_argument("--overlay-spec-out", required=True, help="Output overlay_spec.json for render_figure_overlay.")
    parser.add_argument("--rows-out", required=True, help="Output digitized_figure_points rows JSON array.")
    parser.add_argument("--verified", action="store_true", help="Set overlay_verified=TRUE (use ONLY after visual overlay check).")
    parser.add_argument("--max-rms-px", type=float, default=2.5, help="Fail if tick RMS calibration residual exceeds this px threshold.")
    parser.add_argument("--allow-high-rms", action="store_true", help="Allow RMS residual above --max-rms-px with warning.")
    parser.add_argument("--sig-figs", type=int, default=4, help="Significant digits for continuous data coordinates (default 4).")
    parser.add_argument("--round-y-int", action="store_true", help="Round y_value (and y_lower/y_upper) to nearest integer.")
    parser.add_argument("--round-x-int", action="store_true", help="Round continuous x_value to nearest integer.")
    parser.add_argument("--clamp-y-min", type=float, default=None, help="Clamp continuous y_value/y_lower/y_upper at this minimum (raw kept in extra.y_unclamped).")
    parser.add_argument("--clamp-y-max", type=float, default=None, help="Clamp continuous y_value/y_lower/y_upper at this maximum (raw kept in extra.y_unclamped).")
    parser.add_argument("--exact-counts", action="store_true", help="Use printed y_value directly with calibration_method=exact_bar_count_verified (still requires px/py for overlay).")
    args = parser.parse_args()

    cfg = json.load(open(args.input, "r", encoding="utf-8"))
    meta = cfg["meta"]
    x_scale = cfg["x_axis"]["scale"]
    y_scale = cfg["y_axis"]["scale"]
    if x_scale not in VALID_SCALES:
        raise ValueError(f"Invalid x_axis.scale: {x_scale!r}")
    if y_scale not in VALID_SCALES or y_scale == "categorical_ordered":
        raise ValueError(f"Invalid numeric y_axis.scale: {y_scale!r}")

    y_ticks = cfg["y_axis"]["ticks"]
    if len(y_ticks) < 2:
        raise ValueError("y_axis.ticks requires at least 2 ticks")

    x_ticks = cfg["x_axis"].get("ticks", [])
    use_2d = (x_scale != "categorical_ordered" and len(x_ticks) >= 2 and len(y_ticks) >= 2)

    # First check if ticks have both px and py variation (non-degenerate 2D).
    # We fit independent 1D OLS along X and Y by default, and add a skew term
    # when >=3 ticks exist on an axis with orthogonal pixel variation > 1 px.
    def fit_axis_with_optional_skew(ticks: list[dict[str, Any]], scale: str, primary: str) -> tuple[float, float, float, float, float]:
        """Return (a0, a_px, a_py, rms_px, skew_deg) for u = a0 + a_px*px + a_py*py."""
        p_pri = [float(t[primary]) for t in ticks]
        other = "py" if primary == "px" else "px"
        p_oth = [float(t[other]) for t in ticks]
        u = [fwd_scale(float(t["value"]), scale) for t in ticks]
        oth_span = max(p_oth) - min(p_oth)
        if len(ticks) >= 3 and oth_span >= 5.0:
            # Guard against collinear points by checking rank variance
            try:
                beta = fit_ols([[1.0, float(t["px"]), float(t["py"])] for t in ticks], u)
                a0, apx, apy = beta[0], beta[1], beta[2]
                # Verify RMS residual in primary pixel units
                slope = apx if primary == "px" else apy
                if abs(slope) < 1e-12:
                    raise ValueError("Zero primary slope")
                res_px = [((a0 + apx * float(t["px"]) + apy * float(t["py"])) - ui) / slope for t, ui in zip(ticks, u)]
                rms = math.sqrt(sum(r * r for r in res_px) / len(res_px))
                orth_slope = apy if primary == "px" else apx
                skew = math.degrees(math.atan2(orth_slope, abs(slope)))
                return a0, apx, apy, rms, skew
            except ValueError:
                pass
        a0, slope = fit_1d_affine(p_pri, u)
        apx, apy = (slope, 0.0) if primary == "px" else (0.0, slope)
        res_px = [((a0 + slope * pi) - ui) / slope for pi, ui in zip(p_pri, u)]
        rms = math.sqrt(sum(r * r for r in res_px) / len(res_px))
        return a0, apx, apy, rms, 0.0

    # Optional explicit skew-angle rotation (estimated from axis endpoints if provided).
    axis_skew_deg = 0.0
    if cfg.get("axis_lines_for_skew"):
        # e.g., horizontal baseline [[x1, y1, x2, y2]]
        lx1, ly1, lx2, ly2 = [float(v) for v in cfg["axis_lines_for_skew"][0]]
        axis_skew_deg = math.degrees(math.atan2(ly2 - ly1, lx2 - lx1))

    y_a0, y_apx, y_apy, rms_y_px, skew_y = fit_axis_with_optional_skew(y_ticks, y_scale, "py")

    if x_scale != "categorical_ordered":
        if len(x_ticks) < 2:
            raise ValueError("Numeric x_axis.ticks requires at least 2 ticks")
        x_a0, x_apx, x_apy, rms_x_px, skew_x = fit_axis_with_optional_skew(x_ticks, x_scale, "px")
        # If no cross-axis tick variation was provided but an explicit baseline skew exists,
        # apply orthogonal small-angle rotation around the first tick.
        if abs(x_apy) < 1e-12 and abs(y_apx) < 1e-12 and abs(axis_skew_deg) > 0.05:
            th = math.radians(axis_skew_deg)
            c_th, s_th = math.cos(th), math.sin(th)
            x0_px, x0_py = float(x_ticks[0]["px"]), float(x_ticks[0]["py"])
            y0_px, y0_py = float(y_ticks[0]["px"]), float(y_ticks[0]["py"])
            bx, by = x_apx, y_apy
            x_apx = bx * c_th
            x_apy = bx * s_th
            x_a0 = fwd_scale(float(x_ticks[0]["value"]), x_scale) - (x_apx * x0_px + x_apy * x0_py)
            y_apx = -by * s_th
            y_apy = by * c_th
            y_a0 = fwd_scale(float(y_ticks[0]["value"]), y_scale) - (y_apx * y0_px + y_apy * y0_py)
            # Recompute tick residuals under rotated frame
            rms_x_px = math.sqrt(sum((((x_a0 + x_apx * float(t["px"]) + x_apy * float(t["py"])) - fwd_scale(float(t["value"]), x_scale)) / bx) ** 2 for t in x_ticks) / len(x_ticks))
            rms_y_px = math.sqrt(sum((((y_a0 + y_apx * float(t["px"]) + y_apy * float(t["py"])) - fwd_scale(float(t["value"]), y_scale)) / by) ** 2 for t in y_ticks) / len(y_ticks))
            skew_deg = axis_skew_deg
        else:
            skew_deg = skew_y if abs(skew_y) >= abs(skew_x) else skew_x

        inv_px0, inv_px_u, inv_px_v, inv_py0, inv_py_u, inv_py_v = invert_2x2_affine(
            x_a0, x_apx, x_apy, y_a0, y_apx, y_apy
        )
    else:
        x_a0 = x_apx = x_apy = 0.0
        rms_x_px = 0.0
        skew_deg = skew_y
        if cfg.get("axis_lines_for_skew"):
            # Categories have no numerical x transform. Fit y against vertical
            # distance from the measured baseline, retaining raw category x.
            tilt = math.tan(math.radians(axis_skew_deg))
            heights = [float(t["py"]) - tilt * float(t["px"]) for t in y_ticks]
            values = [fwd_scale(float(t["value"]), y_scale) for t in y_ticks]
            y_a0, y_apy = fit_1d_affine(heights, values)
            y_apx = -tilt * y_apy
            errors = [(y_a0 + y_apy * h - v) / y_apy for h, v in zip(heights, values)]
            rms_y_px = math.sqrt(sum(e * e for e in errors) / len(errors))
            skew_deg = axis_skew_deg
        inv_px0 = inv_px_u = inv_px_v = inv_py0 = inv_py_u = inv_py_v = 0.0

    calib_method_default = meta.get("calibration_method")
    if not calib_method_default:
        max_ticks = max(len(x_ticks), len(y_ticks))
        calib_method_default = "pixel_grid_multi_tick_ols" if max_ticks >= 3 else "pixel_grid_affine_2pt"

    print(
        f"Calibration summary for {meta['source_id']} {meta['figure_id']}: "
        f"x_scale={x_scale} (n={len(x_ticks)}, rms={rms_x_px:.2f} px), "
        f"y_scale={y_scale} (n={len(y_ticks)}, rms={rms_y_px:.2f} px), "
        f"skew={skew_deg:.2f} deg"
    )
    high_rms = (rms_x_px > args.max_rms_px) or (rms_y_px > args.max_rms_px)
    if high_rms:
        msg = (
            f"RMS calibration residual exceeds {args.max_rms_px:.2f} px "
            f"(x={rms_x_px:.2f}, y={rms_y_px:.2f}); check axis scale (log vs linear) or tick coordinates"
        )
        if not args.allow_high_rms:
            print(f"ERROR: {msg}", file=sys.stderr)
            return 2
        print(f"WARNING: {msg}", file=sys.stderr)

    if abs(skew_deg) > 10.0 and (not cfg.get("axis_lines_for_skew") or abs(skew_deg - axis_skew_deg) > 10.0):
        print(
            f"ERROR: implausible inferred skew ({skew_deg:.2f} deg); "
            "check for nearly collinear ticks",
            file=sys.stderr,
        )
        return 2

    # Optional categorical-series colors for overlay inspection
    palette = ["#E61919", "#D95F02", "#984EA3", "#E7298A", "#1B9E77", "#B8860B"]
    series_colors: dict[str, str] = {}

    rows: list[dict[str, Any]] = []
    overlay_pts: list[dict[str, Any]] = []
    point_counter_by_series: dict[tuple[str, str], int] = {}
    seen_fig_pt_ids: set[str] = set()
    max_round_trip_px = 0.0

    def fmt_y(val: float) -> int | float:
        if args.round_y_int:
            return int(round(val))
        return round_sig(val, args.sig_figs)

    def fmt_x(val: float) -> int | float:
        if args.round_x_int:
            return int(round(val))
        return round_sig(val, args.sig_figs)

    def data_to_px(x_val: float | None, y_val: float, raw_px: float) -> tuple[float, float]:
        v = fwd_scale(y_val, y_scale)
        if x_scale == "categorical_ordered":
            py_b = (v - y_a0 - y_apx * raw_px) / y_apy
            return raw_px, py_b
        assert x_val is not None
        u = fwd_scale(x_val, x_scale)
        px_b = inv_px0 + inv_px_u * u + inv_px_v * v
        py_b = inv_py0 + inv_py_u * u + inv_py_v * v
        return px_b, py_b

    for idx, pt in enumerate(cfg["points"]):
        px = float(pt["px"])
        py = float(pt["py"])
        slabel = str(pt["series_label"])
        panel_val = str(pt.get("panel_id", meta.get("panel_id", "NA")))
        skey = (panel_val, slabel)
        if slabel not in series_colors:
            series_colors[slabel] = str(pt.get("color") or palette[len(series_colors) % len(palette)])
        porder = int(pt.get("point_order", point_counter_by_series.get(skey, 0) + 1))
        point_counter_by_series[skey] = max(point_counter_by_series.get(skey, 0), porder)

        # Forward transform
        if x_scale == "categorical_ordered":
            x_val_out: float | None = float(pt["x_value"]) if pt.get("x_value") is not None else None
        else:
            u_raw = x_a0 + x_apx * px + x_apy * py
            x_val_out = fmt_x(inv_scale(u_raw, x_scale))

        raw_y_unclamped = None
        if args.exact_counts:
            raw_yv = pt.get("y_value")
            if raw_yv is None or isinstance(raw_yv, bool) or not isinstance(raw_yv, (int, float)):
                raise ValueError(f"Point {idx} ({slabel}) requires numeric non-boolean y_value under --exact-counts")
            y_val_out: int | float = int(raw_yv) if float(raw_yv).is_integer() else float(raw_yv)
        else:
            v_raw = y_a0 + y_apx * px + y_apy * py
            yv_tmp = inv_scale(v_raw, y_scale)
            if args.clamp_y_min is not None and yv_tmp < args.clamp_y_min:
                raw_y_unclamped = round_sig(yv_tmp, args.sig_figs)
                yv_tmp = args.clamp_y_min
            if args.clamp_y_max is not None and yv_tmp > args.clamp_y_max:
                raw_y_unclamped = round_sig(yv_tmp, args.sig_figs)
                yv_tmp = args.clamp_y_max
            y_val_out = fmt_y(yv_tmp)

        y_lo_out: int | float | None = None
        y_hi_out: int | float | None = None
        py_lo_back: float | None = None
        py_hi_back: float | None = None
        if pt.get("py_lo") is not None:
            v_lo = y_a0 + y_apx * px + y_apy * float(pt["py_lo"])
            lo_tmp = inv_scale(v_lo, y_scale)
            if args.clamp_y_min is not None and lo_tmp < args.clamp_y_min:
                lo_tmp = args.clamp_y_min
            if args.clamp_y_max is not None and lo_tmp > args.clamp_y_max:
                lo_tmp = args.clamp_y_max
            y_lo_out = fmt_y(lo_tmp)
            _, py_lo_back = data_to_px(x_val_out, float(y_lo_out), px)
        if pt.get("py_hi") is not None:
            v_hi = y_a0 + y_apx * px + y_apy * float(pt["py_hi"])
            hi_tmp = inv_scale(v_hi, y_scale)
            if args.clamp_y_min is not None and hi_tmp < args.clamp_y_min:
                hi_tmp = args.clamp_y_min
            if args.clamp_y_max is not None and hi_tmp > args.clamp_y_max:
                hi_tmp = args.clamp_y_max
            y_hi_out = fmt_y(hi_tmp)
            _, py_hi_back = data_to_px(x_val_out, float(y_hi_out), px)
        # Ensure lower <= value <= upper even if user passed top/bottom reversed
        if y_lo_out is not None and y_hi_out is not None and float(y_lo_out) > float(y_hi_out):
            y_lo_out, y_hi_out = y_hi_out, y_lo_out
            py_lo_back, py_hi_back = py_hi_back, py_lo_back

        # Back-project stored rounded values to verify round-trip overlay accuracy independently per axis
        if args.exact_counts:
            if x_scale != "categorical_ordered" and not args.round_x_int:
                px_b_chk, _ = data_to_px(x_val_out, float(y_val_out), px)
                max_round_trip_px = max(max_round_trip_px, abs(px_b_chk - px))
            px_back, py_back = px, py
        else:
            px_back, py_back = data_to_px(x_val_out, float(y_val_out), px)
            dx_rt = abs(px_back - px) if (x_scale != "categorical_ordered" and not args.round_x_int) else 0.0
            dy_rt = abs(py_back - py) if not args.round_y_int else 0.0
            rt_px = math.hypot(dx_rt, dy_rt)
            if rt_px > max_round_trip_px:
                max_round_trip_px = rt_px

        op: dict[str, Any] = {
            "px": round(px_back, 2),
            "py": round(py_back, 2),
            "color": series_colors[slabel],
            "label": str(pt.get("overlay_label", porder)),
        }
        if py_lo_back is not None and py_hi_back is not None:
            op["py_lo"] = round(py_lo_back, 2)
            op["py_hi"] = round(py_hi_back, 2)
        overlay_pts.append(op)

        default_id = (
            f"{meta['id_prefix']}_{panel_val}_{slabel}_{porder:03d}"
            if panel_val != "NA"
            else f"{meta['id_prefix']}_{slabel}_{porder:03d}"
        )
        fig_pt_id = str(pt.get("fig_pt_id") or default_id)
        if fig_pt_id in seen_fig_pt_ids:
            raise ValueError(f"Duplicate fig_pt_id generated: {fig_pt_id!r}")
        seen_fig_pt_ids.add(fig_pt_id)
        extra_dict = dict(pt.get("extra", {}))
        if raw_y_unclamped is not None:
            extra_dict["y_unclamped"] = raw_y_unclamped
        extra_dict.update({
            "calib_rms_x_px": round(rms_x_px, 2),
            "calib_rms_y_px": round(rms_y_px, 2),
            "dpi": meta.get("dpi", 300),
            "n_x_ticks": len(x_ticks),
            "n_y_ticks": len(y_ticks),
            "scan_skew_deg": round(skew_deg, 2),
        })

        row: dict[str, Any] = {
            "fig_pt_id": fig_pt_id,
            "setting_id": meta["setting_id"],
            "figure_id": meta["figure_id"],
            "panel_id": str(pt.get("panel_id", meta.get("panel_id", "NA"))),
            "figure_class": str(pt.get("figure_class", meta["figure_class"])),
            "series_label": slabel,
            "target_agent": str(pt.get("target_agent", meta.get("target_agent", "other"))),
            "point_order": porder,
            "x_variable": str(pt.get("x_variable", meta["x_variable"])),
            "x_scale": x_scale,
            "x_label_raw": str(pt.get("x_label_raw", x_val_out if x_val_out is not None else "")),
            "x_unit": str(pt.get("x_unit", meta.get("x_unit", "NA"))),
            "y_variable": str(pt.get("y_variable", meta["y_variable"])),
            "y_scale": y_scale,
            "y_value": y_val_out,
            "y_unit": str(pt.get("y_unit", meta["y_unit"])),
            "calibration_method": str(pt.get("calibration_method", calib_method_default)),
            "overlay_verified": "TRUE" if args.verified else "FALSE",
            "value_provenance": str(
                pt.get(
                    "value_provenance",
                    meta.get(
                        "value_provenance",
                        "digitized_from_figure_exact" if args.exact_counts else "digitized_from_figure_approx",
                    ),
                )
            ),
            "is_primary_extract": str(pt.get("is_primary_extract", meta.get("is_primary_extract", "TRUE"))),
            "locator": str(pt.get("locator", meta["locator"])),
            "extra": extra_dict,
        }
        if x_val_out is not None:
            row["x_value"] = x_val_out
        if y_lo_out is not None:
            row["y_lower"] = y_lo_out
        if y_hi_out is not None:
            row["y_upper"] = y_hi_out
        if pt.get("n_represented") is not None:
            nr = pt["n_represented"]
            if isinstance(nr, bool) or not isinstance(nr, int) or nr < 0:
                raise ValueError(f"Point {idx} ({fig_pt_id}): n_represented must be nonnegative integer, got {nr!r}")
            row["n_represented"] = nr
        elif meta.get("n_represented") is not None:
            nr = meta["n_represented"]
            if isinstance(nr, bool) or not isinstance(nr, int) or nr < 0:
                raise ValueError(f"meta.n_represented must be nonnegative integer, got {nr!r}")
            row["n_represented"] = nr
        if pt.get("notes") is not None:
            row["notes"] = str(pt["notes"])
        rows.append(row)

    if args.verified and max_round_trip_px > 2.0:
        print(
            f"ERROR: serialized coordinate round-trip displacement ({max_round_trip_px:.2f} px) exceeds 2.0 px; "
            "increase --sig-figs before marking --verified",
            file=sys.stderr,
        )
        return 2

    axes_spec: dict[str, Any] = {
        "x_ticks": [{"px": float(t["px"]), "py": float(t["py"]), "label": str(t.get("label", t["value"]))} for t in x_ticks],
        "y_ticks": [{"px": float(t["px"]), "py": float(t["py"]), "label": str(t.get("label", t["value"]))} for t in y_ticks],
    }
    if cfg.get("axis_lines"):
        axes_spec["axis_lines"] = cfg["axis_lines"]

    os.makedirs(os.path.dirname(os.path.abspath(args.overlay_spec_out)), exist_ok=True)
    with open(args.overlay_spec_out, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"axes": axes_spec, "points": overlay_pts}, f, indent=2)
        f.write("\n")

    os.makedirs(os.path.dirname(os.path.abspath(args.rows_out)), exist_ok=True)
    with open(args.rows_out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Wrote {len(rows)} row(s) -> {args.rows_out} and overlay spec -> {args.overlay_spec_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
