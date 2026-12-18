#!/usr/bin/env python3
"""Score a simple eval-9b run from the solver result.json and workdir."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/mnt/data/chem-dft/bench")


def energy_of(text: str):
    found = re.findall(r"!\s+total energy\s+=\s+([-\d.]+) Ry", text)
    return float(found[-1]) if found else None


def job_done(path: Path) -> bool:
    if not path.is_file():
        return False
    return "JOB DONE." in path.read_text(encoding="utf-8", errors="replace")


def score_task(task: dict, workdir: Path, submitted: dict) -> dict:
    skill = task["skill"]
    ref = task["reference"]

    def out_of(key):
        rel = (submitted or {}).get(key)
        if not isinstance(rel, str) or not rel:
            return None
        path = workdir / rel
        return path if path.is_file() else None

    if skill in ("scf", "metal", "repair", "mag"):
        path = out_of("scf_out")
        if path is None or not job_done(path):
            return {"score": 0.0, "reason": "no finished scf"}
        text = path.read_text(encoding="utf-8", errors="replace")
        got = energy_of(text)
        denom = max(abs(ref["energy_ry"]), 1e-6)
        energy_ok = got is not None and abs(got - ref["energy_ry"]) / denom <= ref["energy_tol_rel"]
        if skill != "mag":
            return {"score": 1.0 if energy_ok else 0.5, "reason": "ok" if energy_ok else "energy_off", "energy_ry": got}
        mags = re.findall(r"total magnetization\s+=\s+([-\d.]+)", text)
        mag = float(mags[-1]) if mags else None
        mag_ok = mag is not None and abs(mag - ref["total_magnetization"]) <= ref["mag_tol"]
        score = (0.5 if energy_ok else 0.0) + (0.5 if mag_ok else 0.0)
        return {"score": score, "reason": "ok" if score == 1 else "partial", "energy_ry": got, "magnetization": mag}

    if skill == "vc_relax":
        path = out_of("vc_relax_out")
        if path is None or not job_done(path):
            return {"score": 0.0, "reason": "no finished relax"}
        from harness.lib.evaluator import extract_t1_fields
        got = extract_t1_fields(relax_out_path=path, extraction_config={"symprec": 0.001})
        tol = ref["lattice_tol_rel"]
        lattice_ok = all(abs(got[k] - ref[k]) / max(abs(ref[k]), 1e-6) <= tol for k in ("a", "b", "c"))
        sg_ok = int(got["space_group_number"]) == int(ref["space_group_number"])
        score = (0.7 if lattice_ok else 0.0) + (0.3 if sg_ok else 0.0)
        return {"score": round(score, 4), "reason": "ok" if score >= 0.9 else "partial",
                "space_group_number": got["space_group_number"]}

    if skill == "bands":
        scf, bands, data = out_of("scf_out"), out_of("bands_out"), out_of("bands_data")
        if not (scf and bands and data and job_done(scf) and job_done(bands) and data.stat().st_size > 0):
            return {"score": 0.0, "reason": "bands chain incomplete"}
        text = bands.read_text(encoding="utf-8", errors="replace")
        match = re.search(
            r"highest occupied, lowest unoccupied level \(ev\):\s+([-\d.]+)\s+([-\d.]+)",
            text, re.I,
        )
        if ref.get("gap_type") == "metal":
            return {"score": 1.0, "reason": "metal chain complete"}
        if not match or ref.get("gap_ev") is None:
            return {"score": 0.7, "reason": "chain complete, gap unread"}
        gap = max(0.0, float(match.group(2)) - float(match.group(1)))
        gap_ok = abs(gap - ref["gap_ev"]) <= ref.get("gap_tol_ev", 0.4)
        return {"score": 1.0 if gap_ok else 0.7, "reason": "ok" if gap_ok else "gap_off", "gap_ev": round(gap, 4)}

    if skill == "eos":
        path = out_of("eos_points_csv")
        if path is None:
            return {"score": 0.0, "reason": "no csv"}
        vols, energies = [], []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = [p.strip() for p in line.replace(",", " ").split() if p.strip()]
            try:
                nums = [float(p) for p in parts]
            except ValueError:
                continue
            if len(nums) >= 3:
                vols.append(nums[1])
                energies.append(nums[2])
        if len(vols) < 5:
            return {"score": 0.0, "reason": f"only {len(vols)} points"}
        import numpy as np
        coeff = np.polyfit(vols, energies, 2)
        a, b, _c = coeff
        v0 = float(-b / (2 * a)) if a > 0 else float(vols[int(np.argmin(energies))])
        rel = abs(v0 - ref["v0_ang3"]) / max(abs(ref["v0_ang3"]), 1e-6)
        ok = rel <= ref.get("v0_tol_rel", 0.04)
        return {"score": 1.0 if ok else 0.5, "reason": "ok" if ok else "v0_off", "v0_ang3": v0}

    return {"score": 0.0, "reason": f"unknown skill {skill}"}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--result", required=True)
    args = ap.parse_args()
    task = json.loads(Path(args.task).read_text())
    result = json.loads(Path(args.result).read_text())
    report = score_task(task, Path(args.workdir), result.get("task_outputs") or {})
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
