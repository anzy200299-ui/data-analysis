"""Build reasoning-rich full-parameter SFT set for Qwen3.5-9B (2026-12-14).

Include (score==1.0, reasoning_content present, real teacher model != gpt-6.2):
  main    teacher-trajectories-qwen4max      (qwen4-max; #clean rows from mix_lora_v2
                                              + reasoning merged from transcript.json)
  early   teacher-trajectories               (same merge strategy)
  hq      teacher-trajectories-qwen4max-hq   (messages.json, reasoning inline)
  s1000q  synth-1000/teacher-gpt62           (qwen4-max, messages.json)
  s1000g  synth-1000/teacher-glm53           (glm-5.3, messages.json)
  hard    synth-hard/teacher-qwen4max        (qwen4-max, messages.json)
  repair  repair-9b/teacher-gpt62            (glm-5.3 despite dir name)
Exclude:
  simple-9b/teacher-gpt62                    (gpt-6.2-astra, no reasoning)

Filters follow build_teacher_all.py: last action submit, JOB DONE before submit,
write_file used, ASCII-only tool args, no NUL, run paths rewritten to '.'.
Reasoning inlined as <think> blocks in content (ms-swift drops reasoning_content).
"""
import json
import re
from pathlib import Path

BENCH = Path("/mnt/oss/yza/chem-cal/dft-agent-bench")
SFT = BENCH / "sft_dft"
SYSTEM = (BENCH / "simple-9b/student_system.txt").read_text()
TOOLS = json.loads((SFT / "no-think-quarantine/mix_lora_v2.jsonl").read_text().splitlines()[0])["tools"]
OUT = SFT / "teacher_reasoning_20261214.jsonl"
STATS = SFT / "teacher_reasoning_20261214.stats.json"

WORKDIR = re.compile(
    r"(?:/mnt/data/chem-dft/runs|/root/dft-bench/runs|/root/sft-full)/[^/\s\"\\]+/[^/\s\"\\]+(?:/[^/\s\"\\]+)?/workdir"
)
# broader: any absolute run-root path (with or without /workdir suffix), incl. truncated "..."
RUNROOT = re.compile(
    r"(?:/mnt/data/chem-dft/runs|/root/dft-bench/runs|/root/sft-full)(?:/[^/\s\"\\]+){0,4}(?:/workdir)?"
)


def clean(text: str) -> str:
    text = text.replace("\x00", "")
    text = WORKDIR.sub(".", text)
    return RUNROOT.sub(".", text)


def walk(obj):
    if isinstance(obj, str):
        return clean(obj)
    if isinstance(obj, list):
        return [walk(x) for x in obj]
    if isinstance(obj, dict):
        return {k: walk(v) for k, v in obj.items()}
    return obj


def parse_args(raw):
    if isinstance(raw, str):
        return json.loads(raw)
    return raw


def inline_think(msg, reasoning):
    body = clean(reasoning).strip()
    rest = msg.get("content") or ""
    msg["content"] = f"<think>\n{body}\n</think>\n\n{rest}".rstrip()


def normalize_messages(msgs):
    out = []
    for msg in msgs:
        msg = dict(msg)
        calls = []
        for tc in msg.get("tool_calls") or []:
            fn = dict(tc.get("function") or {})
            fn["arguments"] = walk(parse_args(fn.get("arguments")))
            item = {"type": "function", "function": fn}
            if tc.get("id"):
                item["id"] = tc["id"]
            calls.append(item)
        if calls:
            msg["tool_calls"] = calls
        if isinstance(msg.get("content"), str):
            msg["content"] = clean(msg["content"])
        reasoning = msg.get("reasoning_content")
        if msg.get("role") == "assistant" and isinstance(reasoning, str) and reasoning.strip():
            inline_think(msg, reasoning)
        msg.pop("reasoning_content", None)
        out.append(msg)
    return out


def submit_message(transcript):
    last = transcript[-1]
    parts = last.get("content") or []
    if isinstance(parts, str):
        return None
    text, calls = [], []
    for part in parts:
        if part.get("type") == "text":
            text.append(part.get("text") or "")
        elif part.get("type") == "tool_use":
            calls.append({
                "id": part.get("id"),
                "type": "function",
                "function": {"name": part["name"], "arguments": part.get("input") or {}},
            })
    names = [c["function"]["name"] for c in calls]
    if names != ["submit"]:
        return None
    msg = {"role": "assistant", "content": clean("".join(text)), "tool_calls": calls}
    rc = last.get("reasoning_content")
    if isinstance(rc, str) and rc.strip():
        inline_think(msg, rc)
    return msg


def cjk_in_args(messages) -> int:
    """Reject CJK in tool args; benign scientific unicode (Å, —, ±) is allowed."""
    n = 0
    for msg in messages:
        for tc in msg.get("tool_calls") or []:
            blob = json.dumps(tc["function"]["arguments"], ensure_ascii=False)
            if any(0x3000 <= ord(ch) <= 0x9FFF or 0xF900 <= ord(ch) <= 0xFAFF
                   or 0xFF00 <= ord(ch) <= 0xFFEF for ch in blob):
                n += 1
    return n


def job_done_before_submit(messages) -> bool:
    return any(m.get("role") == "tool" and "JOB DONE" in str(m.get("content", "")) for m in messages)


HESI_RE = re.compile(r"\b(Hmm+|Wait\b|Actually,|Or maybe|maybe I|I'm not sure|Let me reconsider|Did I|should I)\b|等等|不对|或许|让我再想|到底是|究竟是", re.I)


def low_value_gate(row):
    """Drop trajectories that teach bad habits (2026-12-18 audit):
    - polling loops: >=20 repeated identical bash commands (W1 turn-burning)
    - rumination: >=2500 think chars/turn over >=40 turns (indecisive monologue)
    - hesitant short repairs: hesitation density >=28 per 10k think chars
    """
    msgs = row["messages"]
    a = [m for m in msgs if m["role"] == "assistant"]
    cmds = []
    think_chars = 0
    hesi = 0
    for m in a:
        t = "\n".join(re.findall(r"<think>(.*?)</think>", m.get("content") or "", re.S))
        think_chars += len(t)
        hesi += len(HESI_RE.findall(t))
        for tc in m.get("tool_calls") or []:
            f = tc["function"]
            if f["name"] == "bash":
                arg = f["arguments"]
                if isinstance(arg, str):
                    try: arg = json.loads(arg)
                    except Exception: arg = {}
                cmds.append((arg.get("cmd") or "").strip())
    from collections import Counter
    dup = sum(v - 1 for v in Counter(cmds).values() if v >= 3)
    turns = max(len(a), 1)
    if dup >= 20:
        return f"polling_loop_dup{dup}"
    if think_chars / turns >= 2500 and turns >= 40:
        return "rumination"
    if row.get("source", "").startswith("repair-9b") and hesi / max(think_chars, 1) * 10000 >= 28:
        if row.get("task_id") not in RESTORE_WHITELIST:
            return "hesitant_repair"
    # env-debug dominated: >=4 turns and >=40% of turns debugging machine issues
    env_re = re.compile(r"nproc|nohang|cpuset|other (agents|tasks|instances)|leftover pw|load average|shared node|other benchmark|ps aux|pkill", re.I)
    env_t = 0
    for m in a:
        t = "\n".join(re.findall(r"<think>(.*?)</think>", m.get("content") or "", re.S))
        if len(t) > 300 and len(env_re.findall(t)) >= 3:
            env_t += 1
    if env_t >= 4 and env_t / turns >= 0.4:
        return "env_debug_dominated"
    if row.get("task_id") in EXTRA_DROP:
        return "manual_review_drop"
    return None


RESTORE_WHITELIST = {
    "R9_fix_startingpot_C_dia_e40", "R9_fix_kpoints_missing_C_dia_e40",
    "R9_fix_ecutwfc_missing_NaCl_rs_e50", "R9_fix_calc_missing_Na_bcc_e50",
    "R9_fix_calc_missing_Nb_bcc_e50", "R9_fix_cell_wrong_keyword_Al_fcc_e50",
    "R9_fix_cell_wrong_keyword_Na_bcc_e30", "R9_fix_comma_after_slash_Al_fcc_e30",
}
EXTRA_DROP = {
    "R9_cold_GaN_zb_e40_k6", "R9_cold_LiF_rs_e40_k6",
    "R9_fix_card_before_positions_BP_zb_e50", "R9_fix_electrons_no_amp_GaAs_zb_e40",
    "R9_fix_cell_wrong_keyword_Nb_bcc_e30", "R9_fix_ecutwfc_missing_Na_bcc_e30",
    "R9_fix_ecutwfo_K_bcc_e50", "R9_fix_comma_after_slash_Mn_bcc_e30",
}


def quality_gate(messages):
    blob = json.dumps(messages, ensure_ascii=False)
    if "\x00" in blob or "/mnt/data/chem-dft/runs/" in blob or "/root/dft-bench/runs/" in blob or "/root/sft-full/" in blob:
        return "path_or_nul"
    if messages[0]["role"] != "user":
        return "no_user_first"
    last = messages[-1]
    names = [tc["function"]["name"] for tc in last.get("tool_calls") or []]
    if last["role"] != "assistant" or names != ["submit"]:
        return "no_submit_last"
    if not job_done_before_submit(messages):
        return "no_job_done"
    # input files must be authored: write_file tool or bash heredoc/redirect
    wrote = ('"name": "write_file"' in blob or '"name":"write_file"' in blob
             or "cat >" in blob or "cat <<" in blob or "cat &lt;&lt;" in blob
             or "<< 'EOF'" in blob or '<< \\"EOF\\"' in blob or "<<EOF" in blob
             or "python3 - <<" in blob or "python - <<" in blob)
    if not wrote:
        return "no_write_file"
    if cjk_in_args(messages):
        return "non_ascii_args"
    if not any("<think>" in (m.get("content") or "") for m in messages if m["role"] == "assistant"):
        return "no_reasoning"
    return None


def row_from(messages, task_id, source, model, score=1.0):
    messages = [dict(m) for m in messages]
    reason = quality_gate(messages)
    if reason:
        return None, reason
    messages.insert(0, {"role": "system", "content": SYSTEM})
    return {
        "messages": messages,
        "tools": TOOLS,
        "task_id": task_id,
        "score": score,
        "source": source,
        "teacher_model": model,
    }, "ok"


def build_messages_batch(source, root, skey="score"):
    rows, dropped = [], {}
    index = [json.loads(l) for l in open(root / "index.jsonl") if l.strip()]
    for r in index:
        if (r.get(skey) or 0) < 0.8:
            dropped["score"] = dropped.get("score", 0) + 1
            continue
        if "gpt-6.2" in (r.get("model") or ""):
            dropped["gpt62_model"] = dropped.get("gpt62_model", 0) + 1
            continue
        folder = root / r["task_id"]
        try:
            msgs = normalize_messages(json.loads((folder / "messages.json").read_text()))
            # append final submit turn from transcript if missing
            names = [tc["function"]["name"] for tc in msgs[-1].get("tool_calls") or []]
            if msgs[-1]["role"] != "assistant" or names != ["submit"]:
                sub = submit_message(json.loads((folder / "transcript.json").read_text()))
                if sub is None:
                    dropped["no_submit_last"] = dropped.get("no_submit_last", 0) + 1
                    continue
                msgs.append(walk(sub))
            row, reason = row_from(msgs, r["task_id"], source, r.get("model"), r.get(skey) or 1.0)
        except Exception as exc:
            reason, row = f"exc:{type(exc).__name__}", None
        if row is None:
            dropped[reason] = dropped.get(reason, 0) + 1
        else:
            rows.append(row)
    return rows, dropped


def build_merged_batch(source, traj_root, mix_rows, suffix="#clean"):
    """main/early: messages from mix jsonl, reasoning from transcript.json."""
    rows, dropped = [], {}
    byid = {}
    for r in mix_rows:
        byid.setdefault(r["task_id"], r)
    index = [json.loads(l) for l in open(traj_root / "index.jsonl") if l.strip()]
    for r in index:
        if (r.get("total_score") or 0) < 0.8:
            dropped["score"] = dropped.get("score", 0) + 1
            continue
        tid = r["task_id"]
        mix = byid.get(tid + suffix)
        folder = traj_root / tid
        if mix is None or not (folder / "transcript.json").exists():
            dropped["missing_source"] = dropped.get("missing_source", 0) + 1
            continue
        try:
            transcript = json.loads((folder / "transcript.json").read_text())
            turns = [e for e in transcript if "stop_reason" in e]
            msgs = normalize_messages(mix["messages"])
            if msgs and msgs[0]["role"] == "system":
                msgs = msgs[1:]  # re-added uniformly in row_from
            a_idx = [i for i, m in enumerate(msgs) if m["role"] == "assistant"]
            if len(a_idx) != len(turns):
                dropped["turn_mismatch"] = dropped.get("turn_mismatch", 0) + 1
                continue
            aligned = True
            for i, e in zip(a_idx, turns):
                mc = [(tc["function"]["name"], clean(json.dumps(tc["function"]["arguments"], sort_keys=True)))
                      for tc in msgs[i].get("tool_calls") or []]
                tc2 = [(x["name"], clean(json.dumps(x.get("input") or {}, sort_keys=True)))
                       for x in e["content"] if isinstance(x, dict) and x.get("type") == "tool_use"]
                if mc != tc2:
                    aligned = False
                    break
                rc = e.get("reasoning_content")
                if isinstance(rc, str) and rc.strip():
                    inline_think(msgs[i], rc)
            if not aligned:
                dropped["calls_mismatch"] = dropped.get("calls_mismatch", 0) + 1
                continue
            row, reason = row_from(msgs, tid, source, r.get("model"), r.get("total_score") or 1.0)
        except Exception as exc:
            reason, row = f"exc:{type(exc).__name__}", None
        if row is None:
            dropped[reason] = dropped.get(reason, 0) + 1
        else:
            rows.append(row)
    return rows, dropped


def main():
    mix_rows = [json.loads(l) for l in open(SFT / "no-think-quarantine/mix_lora_v2.jsonl")]
    all_rows, stats = [], {}
    jobs = [
        ("main-qwen4max", lambda: build_merged_batch("teacher-trajectories-qwen4max", BENCH / "teacher-trajectories-qwen4max", mix_rows)),
        ("early", lambda: build_merged_batch("teacher-trajectories", BENCH / "teacher-trajectories", [json.loads(l) for l in open(SFT / "no-think-quarantine/mix.jsonl")], suffix="")),
        ("hq", lambda: build_messages_batch("teacher-trajectories-qwen4max-hq", BENCH / "teacher-trajectories-qwen4max-hq", "total_score")),
        ("synth1000-q4max", lambda: build_messages_batch("synth-1000/teacher-gpt62", BENCH / "synth-1000/teacher-gpt62")),
        ("synth1000-glm53", lambda: build_messages_batch("synth-1000/teacher-glm53", BENCH / "synth-1000/teacher-glm53")),
        ("synth-hard", lambda: build_messages_batch("synth-hard/teacher-qwen4max", BENCH / "synth-hard/teacher-qwen4max")),
        ("repair9-glm53", lambda: build_messages_batch("repair-9b/teacher-gpt62", BENCH / "repair-9b/teacher-gpt62")),
        ("synth-weak-q4max", lambda: build_messages_batch("synth-weak/teacher-qwen4max", BENCH / "synth-weak/teacher-qwen4max")),
    ]
    # eval-recovered teacher rows (already SFT-shaped, gates passed)
    rec_path = SFT / "teacher_eval_recovered.jsonl"
    if rec_path.exists():
        rec_rows = [json.loads(l) for l in open(rec_path) if l.strip()]
        rec_rows = [r for r in rec_rows if not low_value_gate(r)]
        stats["eval-recovered"] = {"kept": len(rec_rows),
                                   "think_turns": sum(1 for r in rec_rows for m in r["messages"]
                                                      if m["role"] == "assistant" and "<think>" in (m.get("content") or "")),
                                   "dropped": {}}
        all_rows.extend(rec_rows)
        print(f"eval-recovered: kept={len(rec_rows)}", flush=True)
    seen = set()
    for name, fn in jobs:
        rows, dropped = fn()
        dedup = []
        for r in rows:
            key = (r["source"], r["task_id"])
            if key in seen:
                continue
            seen.add(key)
            dedup.append(r)
        lv_dropped = {}
        final = []
        for r in dedup:
            why = low_value_gate(r)
            if why:
                lv_dropped[why] = lv_dropped.get(why, 0) + 1
            else:
                final.append(r)
        if lv_dropped:
            dropped["low_value"] = lv_dropped
        dedup = final
        think_turns = sum(1 for r in dedup for m in r["messages"]
                          if m["role"] == "assistant" and "<think>" in (m.get("content") or ""))
        stats[name] = {"kept": len(dedup), "think_turns": think_turns, "dropped": dropped}
        all_rows.extend(dedup)
        print(f"{name}: kept={len(dedup)} think_turns={think_turns} dropped={dropped}", flush=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in all_rows))
    STATS.write_text(json.dumps({"n": len(all_rows), "sources": stats,
                                 "system_prompt": "simple-9b/student_system.txt",
                                 "excluded": "simple-9b gpt-6.2 (no reasoning)"}, indent=2) + "\n")
    print(f"wrote {OUT} n={len(all_rows)}")


if __name__ == "__main__":
    main()