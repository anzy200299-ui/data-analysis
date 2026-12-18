#!/usr/bin/env python3
"""GPT judge review of all teacher trajectories (508 kept + 23 quarantined).
Model: gpt-6.3-astra via dawnfm. Output: /root/gpt_review/judgments.jsonl
"""
import json, re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, "/mnt/data/chem-dft/py/lib/python3.11/site-packages")
from openai import OpenAI

API_KEY = "sk-dfm-70-REDACTED"
BASE = "https://dawnfm.gravarc.cn/v1"
MODEL = "gpt-6.3-astra"
SFT = Path("/mnt/oss/yza/chem-cal/dft-agent-bench/sft_dft")
OUT = Path("/root/gpt_review"); OUT.mkdir(exist_ok=True)
client = OpenAI(api_key=API_KEY, base_url=BASE)
_lock = threading.Lock()

PROMPT = """You are auditing teacher trajectories used to SFT a small (9B) DFT-computation agent (Quantum ESPRESSO: scf / vc-relax / bands+DOS / EOS). The student imitates these trajectories token-by-token, so ANY bad habit gets learned.

Judge TRAINING VALUE. Criteria:
GOOD (keep): efficient diagnosis (read QE error, fix root cause once, whole-file rewrite), real verification (JOB DONE grep, numeric geometry check), clean submit at end, useful recovery demos (error->diagnose->fix->verify), correct physics (metal smearing, nspin for magnets, tetrahedra for DOS).
BAD (drop): hesitation loops (Hmm/Wait/Actually/maybe repeatedly without progress), polling loops (same command many times), long indecisive monologues, debugging the MACHINE (nproc/other agents/load) more than physics, sed-patching symptoms not root cause, ending without submit, fabricated results.
Brief environmental adaptation (1-3 turns, e.g. reduce mpirun ranks after SIGKILL then finish cleanly) is ACCEPTABLE recovery demo. score>=0.8 means final answer numerically right; judge PROCESS quality.

Reply ONLY JSON: {"value":1-5,"keep":true/false,"reason":"<one sentence>","bad_habits":["..."]}
value: 5=excellent 4=good 3=acceptable 2=low 1=harmful. keep=false if value<=2.

TRAJECTORY DIGEST:
"""

def digest(r, max_chars=9000):
    msgs = r["messages"]
    a = [m for m in msgs if m["role"]=="assistant"]
    lines = [f"task={r['task_id']} teacher={r['teacher_model']} score={r['score']} turns={len(a)}"]
    for i,m in enumerate(a):
        c = m.get("content") or ""
        thinks = re.findall(r"<think>(.*?)</think>", c, re.S)
        t = " ".join(thinks).replace("\n"," ")
        acts=[]
        for tc in m.get("tool_calls") or []:
            f=tc["function"]; arg=f["arguments"]
            if isinstance(arg,str):
                try: arg=json.loads(arg)
                except: arg={}
            if f["name"]=="bash": acts.append("bash: "+(arg.get("cmd") or "").replace("\n"," ; ")[:130])
            elif f["name"]=="write_file": acts.append(f"write_file {arg.get('path','?')}")
            elif f["name"]=="submit": acts.append("SUBMIT "+json.dumps(arg.get("task_outputs",{}),ensure_ascii=False)[:90])
            else: acts.append(f["name"])
        err=""
        idx=msgs.index(m)
        for nxt in msgs[idx+1:idx+4]:
            if nxt.get("role")=="tool":
                s=str(nxt.get("content",""))
                em=re.search(r"Error in routine\s+(\w+)", s)
                if em: err=f" [QE ERROR: {em.group(1)}]"
                elif "JOB DONE" in s: err=" [JOB DONE]"
                break
        tlen=len(t)
        tex=(t[:220]+(" … "+t[-100:] if tlen>340 else "")) if t else "(no think)"
        lines.append(f"T{i+1} think({tlen}c): {tex}")
        for act in acts: lines.append(f"   -> {act}{err if act==acts[-1] else ''}")
    txt="\n".join(lines)
    if len(txt)>max_chars:
        txt=txt[:max_chars//2]+"\n...[middle omitted]...\n"+txt[-(max_chars//2):]
    return txt

def judge(r):
    for attempt in range(3):
        try:
            resp=client.chat.completions.create(model=MODEL,
                messages=[{"role":"user","content":PROMPT+digest(r)}],
                temperature=0.1, max_tokens=400)
            text=resp.choices[0].message.content.strip()
            m=re.search(r"\{.*\}", text, re.S)
            j=json.loads(m.group(0))
            j.update(task_id=r["task_id"], source=r["source"], score=r["score"])
            return j
        except Exception as exc:
            if attempt==2: return dict(task_id=r["task_id"],source=r["source"],error=str(exc)[:150])
            time.sleep(5*(attempt+1))

def main():
    rows=[json.loads(l) for l in open(SFT/"teacher_reasoning_20261214.jsonl")]
    quar=[json.loads(l) for l in open(SFT/"low-value-quarantine/removed_final.jsonl")]
    for r in quar: r["_quarantined"]=True
    allrows=rows+quar
    done=set(); outp=OUT/"judgments.jsonl"
    if outp.exists():
        for l in open(outp):
            try:
                j=json.loads(l); done.add(j["task_id"]+"|"+j["source"])
            except: pass
    todo=[r for r in allrows if r["task_id"]+"|"+r["source"] not in done]
    print(f"total {len(allrows)} already {len(done)} todo {len(todo)}", flush=True)
    n=0
    with ThreadPoolExecutor(max_workers=8) as pool, outp.open("a") as h:
        futs={pool.submit(judge,r):r for r in todo}
        for fut in as_completed(futs):
            j=fut.result(); r=futs[fut]
            if r.get("_quarantined"): j["was_quarantined"]=True
            with _lock:
                h.write(json.dumps(j,ensure_ascii=False)+"\n"); h.flush()
            n+=1
            if n%25==0: print(f"judged {n}/{len(todo)}", flush=True)
    print("ALL DONE", flush=True)

if __name__=="__main__":
    main()
