#!/usr/bin/env python3
"""Teacher collection for synth-1000 (original-schema tasks), model gpt-6.2-astra.

Renders prompts with the bench's own task_loader, seeds student_scf.in for
repair tasks, injects the broken-file preface for repairs only.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("/mnt/oss/yza/chem-cal/dft-agent-bench/synth-1000")
QUESTIONS = ROOT / "questions"
OUT = Path(os.environ.get("TEACHER_OUT", str(ROOT / "teacher-gpt62")))
RUNS = Path(os.environ.get("TEACHER_RUNS", "/mnt/data/chem-dft/runs/synth1000-teacher"))
BENCH = Path("/mnt/data/chem-dft/bench")
PSEUDO = BENCH / "pseudos" / "GBRV_USPP_PBE_v1.5"
SOLVE = BENCH / "solvers/v1/agent/solve.py"
PROMPT = Path("/mnt/oss/yza/chem-cal/dft-agent-bench/repair-9b/teacher_system.txt")
MODEL = os.environ.get("TEACHER_MODEL", "gpt-6.2-astra")
WORKERS = int(os.environ.get("TEACHER_WORKERS", "8"))

sys.path.insert(0, str(BENCH))
from harness.lib.task_loader import load_task, render_prompt  # noqa: E402
sys.path.insert(0, "/mnt/oss/yza/chem-cal/dft-agent-bench/synth-200")
from teacher_collect import load_key  # noqa: E402


def score_task(task, workdir, submitted):
    """Score via the bench evaluator against ground_truth."""
    from harness.lib.evaluator import extract_t1_fields, extract_t2_fields, extract_t3_fields
    kind = task["task"]["type"]
    gt = task["ground_truth"]
    try:
        if kind == "vc_relax":
            rel = (submitted or {}).get("vc_relax_out")
            if not rel:
                return {"score": 0.0, "reason": "missing submit"}
            p = workdir / rel
            if not p.is_file() or "JOB DONE." not in p.read_text(errors="replace"):
                return {"score": 0.0, "reason": "no JOB DONE"}
            got = extract_t1_fields(relax_out_path=p, extraction_config={"symprec": 0.001})
            passed = 0
            total = 0
            for k, spec in gt.items():
                w = task["scoring"]["field_weights"].get(k, 0)
                total += w
                if k not in got:
                    continue
                rule = spec.get("rule")
                g, r = got[k], spec["value"]
                if rule == "exact":
                    ok = g == r
                elif rule == "relative":
                    ok = abs(g - r) / max(abs(r), 1e-9) <= spec["tolerance"]
                elif rule == "absolute":
                    ok = abs(g - r) <= spec["tolerance"]
                else:
                    ok = False
                if ok:
                    passed += w
            score = passed / total if total else 0.0
            return {"score": round(score, 4), "reason": "fields"}
        if kind == "eos":
            rel = (submitted or {}).get("eos_points_csv")
            if not rel:
                return {"score": 0.0, "reason": "missing submit"}
            p = workdir / rel
            if not p.is_file():
                return {"score": 0.0, "reason": "no csv"}
            got = extract_t3_fields(eos_points_csv_path=p, fit_json_path=None,
                                    atoms_per_primitive_cell=task["material"]["atoms_per_primitive_cell"],
                                    extraction_config=task["evaluator"]["extraction_config"])
            passed = total = 0.0
            for k, spec in gt.items():
                w = task["scoring"]["field_weights"].get(k, 0)
                total += w
                if k not in got:
                    continue
                g, r = got[k], spec["value"]
                rule = spec.get("rule")
                if rule in ("relative", "graded_relative"):
                    ok = abs(g - r) / max(abs(r), 1e-9) <= spec["tolerance"]
                elif rule == "absolute":
                    ok = abs(g - r) <= spec["tolerance"]
                else:
                    ok = g == r
                if ok:
                    passed += w
            return {"score": round(passed / total if total else 0.0, 4), "reason": "fields"}
        # bands_dos: require the full chain + gap closeness
        keys = ("scf_out", "bands_out", "bands_data", "dos_dat", "nscf_dos_out")
        paths = {}
        for k in keys:
            rel = (submitted or {}).get(k)
            if not rel:
                return {"score": 0.0, "reason": f"missing {k}"}
            p = workdir / rel
            if not p.is_file():
                return {"score": 0.0, "reason": f"no file {k}"}
            paths[k] = p
        for k in ("scf_out", "bands_out", "nscf_dos_out"):
            if "JOB DONE." not in paths[k].read_text(errors="replace"):
                return {"score": 0.0, "reason": f"no JOB DONE {k}"}
        got = extract_t2_fields(
            scf_out_path=paths["scf_out"], bands_out_path=paths["bands_out"],
            bands_dat_path=paths["bands_data"], dos_dat_path=paths["dos_dat"],
            nscf_dos_out_path=paths["nscf_dos_out"],
            initial_structure=task["material"]["initial_structure"],
            extraction_config=task["evaluator"]["extraction_config"],
            is_metal_per_gt=bool(task["synth_meta"]["recipe"].get("magnetic")) or task["material"]["structure"] in ("fcc", "bcc", "hcp", "afm_rs"),
            target_spacegroup=task["material"]["space_group_number"],
        )
        passed = total = 0.0
        for k, spec in gt.items():
            if k == "dos_curve":
                continue  # curve compare needs ref file plumbing; weight redistributed below
            w = task["scoring"]["field_weights"].get(k, 0)
            total += w
            if k not in got:
                continue
            g, r = got[k], spec["value"]
            rule = spec.get("rule")
            if rule == "exact":
                ok = g == r
            elif rule in ("absolute", "graded_absolute"):
                ok = abs(g - r) <= spec["tolerance"]
            elif rule == "k_label_match":
                ok = g == r
            else:
                ok = False
            if ok:
                passed += w
        return {"score": round(passed / total if total else 0.0, 4), "reason": "fields"}
    except Exception as exc:
        return {"score": 0.0, "reason": f"score error {type(exc).__name__}: {exc}"}


def prepare(task, workdir):
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True)
    (workdir / "task_prompt.txt").write_text(render_prompt(BENCH, task), encoding="utf-8")
    files = (task.get("student_attempt") or {}).get("files") or {}
    for name, content in files.items():
        (workdir / name).write_text(content, encoding="utf-8")
    (workdir / "pseudos").symlink_to(PSEUDO, target_is_directory=True)


def run(tid, timeout=3600):
    task = load_task(BENCH, tid)
    opaque = "t" + hashlib.sha1(tid.encode()).hexdigest()[:10]
    run_dir = RUNS / time.strftime("%Y-%m-%dT%H-%M-%SZ") / opaque
    workdir = run_dir / "workdir"
    prepare(task, workdir)
    (run_dir / "task_id.txt").write_text(tid)
    out = run_dir / "result.json"
    env = os.environ.copy()
    env["DAWNFM_API_KEY"] = load_key()
    env["DFT_PREFACE_BROKEN"] = "1" if (task.get("student_attempt") or {}).get("files") else "0"
    env["DFT_SYSTEM_PROMPT"] = str(PROMPT)
    env["DFT_BENCH_CONDA_PREFIX"] = "/mnt/data/chem-dft/py"
    env["QE_GPU_WRAPPER_DIR"] = "/mnt/data/chem-dft/qe-bin"
    env["QE_MPI_NP"] = "4"
    env["OMP_NUM_THREADS"] = "1"
    env["PATH"] = "/mnt/data/chem-dft/qe-bin:/mnt/data/chem-dft/py/bin:" + env.get("PATH", "")
    env["PYTHONPATH"] = str(SOLVE.parent.parent)
    env["DFT_SOLVER_CONFIG"] = "/mnt/oss/yza/chem-cal/dft-agent-bench/providers-dawnfm.yaml"
    kind = task["task"]["type"]
    turns = {"vc_relax": "30", "bands_dos": "40", "eos": "36"}[kind]
    cmd = ["/mnt/data/chem-dft/py/bin/python", str(SOLVE),
           "--prompt", str(workdir / "task_prompt.txt"),
           "--workdir", str(workdir), "--out", str(out),
           "--model", MODEL, "--max-turns", turns]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(workdir), env=env, timeout=timeout)
    submitted = {}
    if out.exists():
        submitted = json.loads(out.read_text()).get("task_outputs") or {}
    report = score_task(task, workdir, submitted)
    report.update({"task_id": tid, "model": MODEL,
                   "wall_s": round(time.monotonic() - t0, 1), "exit_code": proc.returncode})
    return run_dir, report


def keep(tid, run_dir, report):
    dest = OUT / tid
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    wd = run_dir / "workdir"
    for name in ("transcript.json", "messages.json", "bash.log", "task_prompt.txt", "student_scf.in"):
        src = wd / name
        if src.exists():
            shutil.copy(src, dest / name)
    (dest / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    meta = {"task_id": tid, "model": MODEL, "score": report.get("score"),
            "reason": report.get("reason"), "wall_s": report.get("wall_s"),
            "train_system_prompt": "simple-9b/student_system.txt"}
    (dest / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    with (OUT / "index.jsonl").open("a", encoding="utf-8") as h:
        h.write(json.dumps(meta) + "\n")
    try:
        sys.path.insert(0, "/mnt/oss/yza/chem-cal/dft-agent-bench/repair-9b")
        from render_readable import render
        (dest / "trace.md").write_text(render(dest), encoding="utf-8")
    except Exception:
        pass


def work(tid):
    if (OUT / tid / "meta.json").exists():
        return tid, "skip", None
    best = None
    for attempt in (1, 2):
        try:
            run_dir, report = run(tid)
        except Exception as exc:
            print(f"ERROR {tid} {exc}", flush=True)
            continue
        print(f"DONE {tid} a{attempt} score={report.get('score')} {report.get('reason')}", flush=True)
        if best is None or report.get("score", 0) > best[1].get("score", 0):
            best = (run_dir, report)
        if report.get("score", 0) >= 0.9:
            keep(tid, run_dir, report)
            return tid, "collected", report.get("score")
    return tid, "missing", None if best is None else best[1].get("score")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    print(f"model {MODEL} workers {WORKERS}", flush=True)
    seen = set()
    got = 0
    idle = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {}
        while True:
            ordered = sorted(QUESTIONS.glob("*/SYN3_*.json"),
                             reverse=os.environ.get("TEACHER_REVERSE", "0") == "1")
            for path in ordered:
                tid = path.stem
                if tid in seen or (OUT / tid / "meta.json").exists():
                    seen.add(tid)
                    continue
                seen.add(tid)
                futures[pool.submit(work, tid)] = tid
            for fut in list(futures):
                if fut.done():
                    futures.pop(fut)
                    tid, status, score = fut.result()
                    if status == "collected":
                        got += 1
                    print(f"{status} {tid} score={score} collected={got}", flush=True)
            build_alive = any(
                "build_synth1000.py" in Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
                for pid in os.listdir("/proc") if pid.isdigit()
            )
            idle = idle + 1 if (not futures and not build_alive) else 0
            if idle >= 3:
                break
            time.sleep(20)
    print(f"teacher done collected={got}", flush=True)


if __name__ == "__main__":
    main()
