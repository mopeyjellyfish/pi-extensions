#!/usr/bin/env python3
"""audit_sim_trace.py: Generic, engine-agnostic simulation & camera tick-trace continuity auditor.

Detects:
  1. NaN / Inf numerical explosions
  2. Unflagged kinematic position teleports: |(p_t - p_{t-1}) - 0.5*(v_t + v_{t-1})*dt| > max_teleport
  3. C0 acceleration / impulse snaps (single-tick velocity / angular-velocity step discontinuities)
  4. High-frequency sign-flip oscillation / solver chattering
  5. Discrete state hunting (rapid A->B->A->B toggling without hysteresis)

Accepts JSON (list of frames or {"dt": ..., "frames": [...]}), JSONL, or CSV.
Zero external dependencies (Python 3 stdlib only).

Exit codes:
  0 = PASS
  1 = Usage / IO error
  2 = Continuity gate FAILED
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _vec(val: Any, dim: int = 3) -> Optional[List[float]]:
    if val is None:
        return None
    if isinstance(val, (list, tuple)):
        out = [float(x) for x in val]
        while len(out) < dim:
            out.append(0.0)
        return out[:dim]
    return None


def _norm(v: List[float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def _sub(a: List[float], b: List[float]) -> List[float]:
    return [x - y for x, y in zip(a, b)]


def _add(a: List[float], b: List[float]) -> List[float]:
    return [x + y for x, y in zip(a, b)]


def _scale(a: List[float], s: float) -> List[float]:
    return [x * s for x in a]


def _is_finite_vec(v: Optional[List[float]]) -> bool:
    return v is None or all(math.isfinite(x) for x in v)


def load_trace(path: Path, default_dt: float) -> Tuple[float, List[Dict[str, Any]]]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Empty trace file: {path}")

    if path.suffix.lower() == ".csv":
        reader = csv.DictReader(text.splitlines())
        frames: List[Dict[str, Any]] = []
        for idx, row in enumerate(reader):
            pos = [float(row[k]) for k in ("x", "y", "z") if k in row and row[k] != ""]
            vel = [float(row[k]) for k in ("vx", "vy", "vz") if k in row and row[k] != ""]
            ang = [float(row[k]) for k in ("wx", "wy", "wz") if k in row and row[k] != ""]
            if not ang and "yaw_rate" in row and row["yaw_rate"] != "":
                ang = [0.0, float(row["yaw_rate"]), 0.0]
            frames.append(
                {
                    "tick": int(row.get("tick", idx)),
                    "id": row.get("id", "default") or "default",
                    "pos": pos if pos else None,
                    "vel": vel if vel else None,
                    "ang_vel": ang if ang else None,
                    "yaw": float(row["yaw"]) if "yaw" in row and row["yaw"] != "" else None,
                    "state": row.get("state"),
                    "respawn": str(row.get("respawn", "")).lower() in ("1", "true", "yes"),
                    "impact": str(row.get("impact", "")).lower() in ("1", "true", "yes"),
                }
            )
        return default_dt, frames

    if path.suffix.lower() == ".jsonl":
        return default_dt, [json.loads(line) for line in text.splitlines() if line.strip()]

    data = json.loads(text)
    if isinstance(data, dict):
        dt = float(data.get("dt", default_dt))
        frames = list(data.get("frames") or data.get("ticks") or data.get("samples") or [])
        return dt, frames
    if isinstance(data, list):
        return default_dt, data
    raise ValueError("Unsupported JSON root (expected object with 'frames' or array of frame objects)")


def audit_frames(
    frames: List[Dict[str, Any]],
    dt: float,
    max_teleport: float = 0.08,
    max_accel: float = 85.0,
    max_ang_accel: float = 60.0,
    max_sign_flips: int = 6,
    state_window_s: float = 0.5,
    max_state_toggles: int = 4,
) -> Dict[str, Any]:
    by_entity: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for idx, f in enumerate(frames):
        eid = str(f.get("id", f.get("entity", "default")))
        rec = dict(f)
        rec.setdefault("tick", idx)
        by_entity[eid].append(rec)

    violations: List[Dict[str, Any]] = []
    if not frames:
        violations.append({"kind": "empty_trace", "detail": "No simulation frames to audit"})
    entity_summaries: Dict[str, Any] = {}

    window_ticks = max(2, int(round(state_window_s / max(dt, 1e-6))))

    for eid, seq in sorted(by_entity.items()):
        seq.sort(key=lambda r: int(r.get("tick", 0)))
        teleports = 0
        accel_snaps = 0
        ang_snaps = 0
        non_finite = 0
        max_pos_err = 0.0
        peak_accel = 0.0
        peak_ang_accel = 0.0
        peak_speed = 0.0

        prev_pos: Optional[List[float]] = None
        prev_vel: Optional[List[float]] = None
        prev_ang: Optional[List[float]] = None
        prev_tick: Optional[int] = None

        accel_y_signs: List[int] = []
        ang_y_signs: List[int] = []
        states: List[Tuple[int, str]] = []

        for rec in seq:
            tick = int(rec.get("tick", 0))
            pos = _vec(rec.get("pos") or rec.get("position"))
            vel = _vec(rec.get("vel") or rec.get("velocity"))
            ang = _vec(rec.get("ang_vel") or rec.get("angular_velocity"))
            if ang is None and rec.get("yaw_rate") is not None:
                ang = [0.0, float(rec["yaw_rate"]), 0.0]

            if not (_is_finite_vec(pos) and _is_finite_vec(vel) and _is_finite_vec(ang)):
                non_finite += 1
                violations.append({"entity": eid, "tick": tick, "kind": "non_finite", "detail": "NaN or Inf in state"})
                continue

            if vel is not None:
                peak_speed = max(peak_speed, _norm(vel))

            respawn = bool(rec.get("respawn", False))
            impact = bool(rec.get("impact", False))
            step_ticks = 1 if prev_tick is None else max(1, tick - prev_tick)
            step_dt = dt * step_ticks

            if not respawn and prev_pos is not None and pos is not None:
                if prev_vel is not None and vel is not None:
                    expected_dp = _scale(_add(prev_vel, vel), 0.5 * step_dt)
                    pos_err = _norm(_sub(_sub(pos, prev_pos), expected_dp))
                else:
                    pos_err = _norm(_sub(pos, prev_pos))
                max_pos_err = max(max_pos_err, pos_err)
                if pos_err > max_teleport * step_ticks:
                    teleports += 1
                    if teleports <= 5:
                        violations.append(
                            {
                                "entity": eid,
                                "tick": tick,
                                "kind": "kinematic_teleport",
                                "pos_error_m": round(pos_err, 5),
                                "limit_m": round(max_teleport * step_ticks, 5),
                            }
                        )

            if not respawn and prev_vel is not None and vel is not None:
                dv = _sub(vel, prev_vel)
                acc_mag = _norm(dv) / step_dt
                peak_accel = max(peak_accel, acc_mag)
                if not impact and acc_mag > max_accel:
                    accel_snaps += 1
                    if accel_snaps <= 5:
                        violations.append(
                            {
                                "entity": eid,
                                "tick": tick,
                                "kind": "c0_accel_snap",
                                "accel_mps2": round(acc_mag, 3),
                                "limit_mps2": max_accel,
                            }
                        )
                # Track dominant lateral/vertical acceleration sign flips
                dom = dv[0] if abs(dv[0]) >= abs(dv[1]) else dv[1]
                accel_y_signs.append(1 if dom > 0.05 else (-1 if dom < -0.05 else 0))

            if not respawn and prev_ang is not None and ang is not None:
                dw = _sub(ang, prev_ang)
                ang_acc = _norm(dw) / step_dt
                peak_ang_accel = max(peak_ang_accel, ang_acc)
                if not impact and ang_acc > max_ang_accel:
                    ang_snaps += 1
                    if ang_snaps <= 5:
                        violations.append(
                            {
                                "entity": eid,
                                "tick": tick,
                                "kind": "c0_angular_snap",
                                "ang_accel_rps2": round(ang_acc, 3),
                                "limit_rps2": max_ang_accel,
                            }
                        )
                dom_w = dw[1] if abs(dw[1]) >= abs(dw[2]) else dw[2]
                ang_y_signs.append(1 if dom_w > 0.02 else (-1 if dom_w < -0.02 else 0))

            if rec.get("state") is not None:
                states.append((tick, str(rec["state"])))

            prev_pos = pos
            prev_vel = vel
            prev_ang = ang
            prev_tick = tick

        # Check consecutive alternating sign flips (chattering)
        max_flip_run = 0
        for series_name, signs in (("linear_accel", accel_y_signs), ("angular_accel", ang_y_signs)):
            run = 0
            best = 0
            for i in range(1, len(signs)):
                if signs[i] != 0 and signs[i - 1] != 0 and signs[i] == -signs[i - 1]:
                    run += 1
                    best = max(best, run)
                elif signs[i] != 0:
                    run = 0
            max_flip_run = max(max_flip_run, best)
            if best >= max_sign_flips:
                violations.append(
                    {
                        "entity": eid,
                        "tick": seq[-1]["tick"],
                        "kind": "chatter_oscillation",
                        "channel": series_name,
                        "alternating_ticks": best,
                        "limit": max_sign_flips,
                    }
                )

        # Check discrete state hunting within sliding window
        max_toggles = 0
        for i in range(len(states)):
            t0 = states[i][0]
            toggles = 0
            for j in range(i + 1, len(states)):
                if states[j][0] - t0 > window_ticks:
                    break
                if states[j][1] != states[j - 1][1]:
                    toggles += 1
            max_toggles = max(max_toggles, toggles)
        if max_toggles >= max_state_toggles:
            violations.append(
                {
                    "entity": eid,
                    "tick": states[-1][0],
                    "kind": "state_hunting",
                    "toggles_in_window": max_toggles,
                    "window_s": state_window_s,
                    "limit": max_state_toggles,
                }
            )

        entity_summaries[eid] = {
            "samples": len(seq),
            "peak_speed_mps": round(peak_speed, 3),
            "max_kinematic_pos_error_m": round(max_pos_err, 5),
            "peak_accel_mps2": round(peak_accel, 3),
            "peak_ang_accel_rps2": round(peak_ang_accel, 3),
            "max_alternating_sign_run": max_flip_run,
            "max_state_toggles_in_window": max_toggles,
            "teleports": teleports,
            "accel_snaps": accel_snaps,
            "ang_snaps": ang_snaps,
            "non_finite": non_finite,
        }

    return {
        "passed": len(violations) == 0,
        "dt": dt,
        "total_frames": len(frames),
        "entities": entity_summaries,
        "violation_count": len(violations),
        "violations": violations,
    }


def _run_self_test() -> int:
    dt = 1.0 / 60.0
    # 1. Smooth C1 curve trace -> MUST PASS
    smooth = []
    pos = [0.0, 0.0, 0.0]
    vel = [0.0, 0.0, 15.0]
    for t in range(180):
        yaw_rate = 0.4 * math.sin(t * 0.05)
        ax = -vel[2] * yaw_rate * 0.2
        new_vel = [vel[0] + ax * dt, 0.0, vel[2]]
        pos = _add(pos, _scale(_add(vel, new_vel), 0.5 * dt))
        vel = new_vel
        smooth.append({"tick": t, "id": "actor", "pos": list(pos), "vel": list(vel), "yaw_rate": yaw_rate, "state": "cruise"})

    res_ok = audit_frames(smooth, dt)
    assert res_ok["passed"], f"Expected smooth trace to pass, got: {res_ok}"

    # 2. Buggy trace with pos += teleport, boolean yaw snap, and state hunting -> MUST FAIL
    buggy = [dict(f) for f in smooth]
    buggy[50] = dict(buggy[50], pos=_add(buggy[50]["pos"], [0.45, 0.0, 0.0]))  # 45cm pos+= teleport
    buggy[90] = dict(buggy[90], yaw_rate=buggy[89]["yaw_rate"] + 2.5)  # 150 rad/s^2 boolean assist snap
    for idx, st in enumerate(["grip", "drift", "grip", "drift", "grip"]):
        buggy[120 + idx] = dict(buggy[120 + idx], state=st)

    res_bad = audit_frames(buggy, dt)
    kinds = {v["kind"] for v in res_bad["violations"]}
    assert not res_bad["passed"], "Expected buggy trace to fail"
    assert {"kinematic_teleport", "c0_angular_snap", "state_hunting"}.issubset(kinds), f"Missing expected violation kinds: {kinds}"
    print("audit_sim_trace.py self-test PASSED (smooth=PASS, teleport+snap+hunting=FAIL)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit simulation/camera tick traces for continuity violations.")
    ap.add_argument("trace", nargs="?", help="Path to JSON, JSONL, or CSV trace file")
    ap.add_argument("--dt", type=float, default=1.0 / 60.0, help="Fixed simulation step in seconds (default: 1/60)")
    ap.add_argument("--max-teleport", type=float, default=0.08, help="Max non-kinematic position jump per tick in meters (default: 0.08)")
    ap.add_argument("--max-accel", type=float, default=85.0, help="Max non-impact acceleration jump in m/s^2 (default: 85.0)")
    ap.add_argument("--max-ang-accel", type=float, default=60.0, help="Max non-impact angular acceleration in rad/s^2 (default: 60.0)")
    ap.add_argument("--max-sign-flips", type=int, default=6, help="Max consecutive alternating sign flips before flagging chatter (default: 6)")
    ap.add_argument("--json", action="store_true", help="Print full JSON report")
    ap.add_argument("--self-test", action="store_true", help="Run built-in pass/fail verification")
    args = ap.parse_args()

    if args.self_test:
        return _run_self_test()
    if not args.trace:
        ap.print_help()
        return 1

    dt, frames = load_trace(Path(args.trace), args.dt)
    report = audit_frames(
        frames,
        dt=dt,
        max_teleport=args.max_teleport,
        max_accel=args.max_accel,
        max_ang_accel=args.max_ang_accel,
        max_sign_flips=args.max_sign_flips,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(f"[{status}] audit_sim_trace: {report['total_frames']} frames, dt={report['dt']:.6f}s, violations={report['violation_count']}")
        for eid, s in report["entities"].items():
            print(
                f"  entity={eid}: samples={s['samples']} peak_speed={s['peak_speed_mps']}m/s "
                f"max_pos_err={s['max_kinematic_pos_error_m']}m peak_accel={s['peak_accel_mps2']}m/s^2 "
                f"peak_ang_accel={s['peak_ang_accel_rps2']}rad/s^2 sign_flips={s['max_alternating_sign_run']}"
            )
        for v in report["violations"][:15]:
            print(f"  ! {v}")

    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
