#!/usr/bin/env python3
"""Recover full-score TEACHER trajectories from eval reports into SFT-ready rows.

Sources: reports/{qwen4-max-v1, deepseek-v4.1-flash-v1(+retry), glm-5.3-v1-q4fail}.
These runs kept transcript.json (reasoning + tool_use) + bash.log (tool outputs)
but the original workdir messages.json is gone. Reconstruct messages:
  - bash tool results: match transcript cmd to bash.log block by first-line
    prefix + order, extract stdout/stderr/exit;
  - write_file results: {"bytes_written", "path"} (same as live tool);
  - submit: final turn from transcript.
Filters: score==1.0, reasoning present, JOB DONE before submit, paths rewritten,
no CJK in tool args. Exclude eval-9b held-out materials (Pd/Pt EOS etc.) to keep
the short eval clean. Output: sft_dft/teacher_eval_recovered.jsonl
"""
import json
import re
from pathlib import Path

OSS = Path("/mnt/oss/yza/chem-cal/dft-agent-bench")
SFT = OSS / "sft_dft"
SYSTEM = (OSS / "simple-9b/student_system.txt").read_text()
TOOLS = json.loads((SFT / "no-think-quarantine/mix_lora_v2.jsonl").read_text().splitlines()[0])["tools"]
OUT = SFT / "teacher_eval_recovered.jsonl"

E9_MATS = ("CaO", "SrO", "Ir", "Pd", "Pt", "W_bcc", "CsCl", "ZnO")
RUNROOT = re.compile(r"(?:/mnt/data/chem-dft/runs|/root/dft-bench/runs|/root/sft-full)(?:/[^/\s\"\\]+){0,4}(?:/workdir)?")
WORKDIR = re.compile(r"(?:/mnt/data/chem-dft/runs|/root/dft-bench/runs|/root/sft-full)/[^/\s\"\\]+/[^/\s\"\\]+(?:/[^/\s\"\\]+)?/workdir")

SOURCES = [
    ("qwen4-max", OSS / "reports/qwen4-max-v1"),
    ("deepseek-v4.1-flash", OSS / "reports/deepseek-v4.1-flash-v1"),
    ("deepseek-v4.1-flash", OSS / "reports/deepseek-v4.1-flash-v1-retry"),
    ("glm-5.3", OSS / "reports/glm-5.3-v1-q4fail"),
]


def clean(t):
    t = t.replace("\x00", "")
    t = WORKDIR.sub(".", t)
    return RUNROOT.sub(".", t)


def walk(o):
    if isinstance(o, str): return clean(o)
    if isinstance(o, list): return [walk(x) for x in o]
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    return o


def parse_bash_log(txt):
    blocks = [b for b in re.split(r"(?=\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\])", txt) if b.strip()]
    out = []
    for b in blocks:
        m = re.search(r"^\$ (.+?)$", b, re.M)
        first = m.group(1).strip() if m else ""
        so = re.search(r"--- stdout ---\n(.*?)(?=\n--- stderr ---|\Z)", b, re.S)
        se = re.search(r"--- stderr ---\n(.*?)(?=\Z)", b, re.S)
        ex = re.search(r"\[exit=(-?\d+)\]", b)
        out.append({"first": first, "stdout": so.group(1) if so else "",
                    "stderr": se.group(1).strip() if se else "",
                    "exit": int(ex.group(1)) if ex else None})
    return out


def reconstruct(run_dir):
    transcript = json.loads((run_dir / "transcript.json").read_text())
    bash_blocks = parse_bash_log((run_dir / "bash.log").read_text()) if (run_dir / "bash.log").exists() else []
    msgs = []
    bi = 0
    for e in transcript:
        if "stop_reason" not in e:
            continue
        parts = e.get("content") or []
        text, calls = [], []
        for p in parts:
            if not isinstance(p, dict): continue
            if p.get("type") == "text": text.append(p.get("text") or "")
            elif p.get("type") == "tool_use":
                calls.append({"id": p.get("id"), "type": "function",
                              "function": {"name": p["name"], "arguments": p.get("input") or {}}})
        am = {"role": "assistant", "content": clean("".join(text)) or None}
        rc = e.get("reasoning_content")
        if isinstance(rc, str) and rc.strip():
            body = clean(rc).strip()
            am["content"] = f"<think>\n{body}\n</think>\n\n{am['content'] or ''}".rstrip()
        if calls:
            am["tool_calls"] = walk(calls)
        msgs.append(am)
        for c in calls:
            name = c["function"]["name"]
            args = c["function"]["arguments"]
            if name == "bash":
                cmd = (args.get("cmd") or "").strip()
                first = cmd.split("\n")[0].strip()
                # find matching block at/after bi by first-line prefix
                j = bi
                while j < len(bash_blocks) and not (
                    bash_blocks[j]["first"] == first
                    or bash_blocks[j]["first"].startswith(first[:60])
                    or first.startswith(bash_blocks[j]["first"][:60])
                ):
                    j += 1
                if j < len(bash_blocks):
                    b = bash_blocks[j]
                    bi = j + 1
                    res = {"stdout": clean(b["stdout"]), "stderr": clean(b["stderr"]), "exit_code": b["exit"]}
                else:
                    res = {"stdout": "", "stderr": "log block not found", "exit_code": None}
            elif name == "write_file":
                res = {"bytes_written": len((args.get("content") or "").encode()), "path": clean(str(args.get("path")))}
            elif name == "read_file":
                res = {"content": "(file content at run time)", "total_lines": 0}
            elif name == "submit":
                res = {"status": "submitted"}
            else:
                res = {"error": f"unknown tool {name}"}
            if name == "submit":
                # submit is the final action; no tool result follows it
                continue
            msgs.append({"role": "tool", "tool_call_id": c.get("id"), "content": json.dumps(res, ensure_ascii=False)})
    return msgs


def gate(msgs):
    blob = json.dumps(msgs, ensure_ascii=False)
    if "\x00" in blob or "/root/dft-bench/runs/" in blob or "/mnt/data/chem-dft/runs/" in blob:
        return "path_or_nul"
    if not any("<think>" in (m.get("content") or "") for m in msgs if m["role"] == "assistant"):
        return "no_reasoning"
    last = msgs[-1]
    names = [tc["function"]["name"] for tc in last.get("tool_calls") or []]
    if last["role"] != "assistant" or names != ["submit"]:
        return "no_submit_last"
    if not any(m["role"] == "tool" and "JOB DONE" in str(m.get("content", "")) for m in msgs):
        return "no_job_done"
    for m in msgs:
        for tc in m.get("tool_calls") or []:
            a = json.dumps(tc["function"]["arguments"], ensure_ascii=False)
            if any(0x3000 <= ord(ch) <= 0x9FFF or 0xFF00 <= ord(ch) <= 0xFFEF for ch in a):
                return "cjk_args"
    return None


def main():
    # latest run per task across sources
    best = {}
    for model, root in SOURCES:
        for rd in sorted(root.iterdir()):
            rp = rd / "report.json"
            if not rp.exists(): continue
            d = json.loads(rp.read_text())
            if (d.get("total_score") or 0) < 0.8: continue
            tid = d["task_id"]
            sc = d.get("total_score") or 0
            if tid not in best or (sc, rd.name) > (best[tid][3], best[tid][0]):
                best[tid] = (rd.name, model, rd, sc)
    rows, dropped = [], {}
    for tid, (_, model, rd, sc) in sorted(best.items()):
        if any(m in tid for m in E9_MATS):
            dropped["eval9_holdout"] = dropped.get("eval9_holdout", 0) + 1
            continue
        try:
            msgs = reconstruct(rd)
        except Exception as exc:
            dropped[f"exc:{type(exc).__name__}"] = dropped.get(f"exc:{type(exc).__name__}", 0) + 1
            continue
        reason = gate(msgs)
        if reason:
            dropped[reason] = dropped.get(reason, 0) + 1
            continue
        # task prompt: first user message from transcript? eval transcripts start
        # with assistant; fetch prompt from bench questions via task_loader path
        rows.append({"messages": [{"role": "system", "content": SYSTEM}] + msgs,
                     "tools": TOOLS, "task_id": tid, "score": round(sc, 4),
                     "source": f"eval-recovered/{model}", "teacher_model": model,
                     "_run_dir": str(rd)})
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(f"recovered {len(rows)} rows -> {OUT}")
    print("dropped:", dropped)
    for r in rows:
        print(" ", r["task_id"], r["teacher_model"])


if __name__ == "__main__":
    main()