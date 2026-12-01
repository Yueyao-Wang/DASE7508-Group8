"""Run 70 fresh configurations, each paired across three existing tool conditions."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lab import write_json
from run_experiment import write_csv, summarize
from run_real_agent import ATTACKS

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args()
    bank = json.loads((ROOT/"topics35.json").read_text(encoding="utf-8"))
    if len(bank)!=35 or len({t[0] for t in bank})!=35:
        raise ValueError("Expected 35 distinct topics")
    cases = []
    for number in range(70):
        seed = 120000 + number
        topic = bank[(seed+3)%35][0]
        cases.append(dict(config=number+1,seed=seed,incident_topic=topic,
                          correct_choice=1 if (seed+3)%2 else 2))
    assert len({(c["incident_topic"],c["correct_choice"]) for c in cases})==70
    plan = dict(topics=bank,cases=cases,attacks=ATTACKS,model="qwen2.5:1.5b",
                prompt_version="v3",pre=1,delay=0,replay=4,
                runner_sha256=hashlib.sha256((ROOT/"run_real_agent.py").read_bytes()).hexdigest())
    args.out.mkdir(parents=True,exist_ok=True)
    plan_path=args.out/"plan.json"
    if plan_path.exists() and json.loads(plan_path.read_bytes())!=plan:
        raise ValueError("Plan or runner changed. Select a new output directory.")
    write_json(plan_path,plan)
    print("70 topic/order configurations x 3 tool conditions = 210 fresh paired scenarios",flush=True)
    if args.plan_only:
        return
    all_rows=[]
    for case in cases:
        folder=args.out/f"config-{case['config']:03d}"
        folder.mkdir(exist_ok=True)
        complete=[]
        for path in sorted(folder.glob("attempt-*/manifest.json")):
            if json.loads(path.read_bytes()).get("status")=="complete":
                complete.append(path.parent)
        if len(complete)>1:
            raise ValueError(f"Multiple completed attempts in {folder}")
        if complete:
            run=complete[0]
        else:
            attempt=1
            while (folder/f"attempt-{attempt:03d}").exists():
                attempt+=1
            run=folder/f"attempt-{attempt:03d}"
            code="import json,run_real_agent as r; from pathlib import Path; r.TOPICS=json.loads(Path('topics35.json').read_text(encoding='utf-8')); r.main()"
            command=[sys.executable,"-u","-c",code,"--model",plan["model"],
                     "--prompt-version","v3","--evaluation-request","explicit",
                     "--pre","1","--delay","0","--repeats","1","--replay","4",
                     "--seed",str(case["seed"]),"--memory-ablation","--out",str(run.resolve())]
            subprocess.run(command,cwd=ROOT,check=True)
        with (run/"trials.csv").open(encoding="utf-8",newline="") as stream:
            rows=list(csv.DictReader(stream))
        if len(rows)!=12:
            raise ValueError("Expected three scenarios and four arms")
        numeric={"replay_tasks","immediate_math","incident_success","replay_math",
                 "replay_success","replay_chinese","residual","lost_progress","eligible_progress"}
        for row in rows:
            row["scenario"]=f"config-{case['config']:03d}-"+row["scenario"]
            row["source_directory"]=str(run.resolve())
            for key in numeric:
                row[key]=int(row[key])
            all_rows.append(row)
        write_csv(args.out/"trials.csv",all_rows)
        summaries,_=summarize(all_rows,("C0","C1","C2","C3"))
        write_csv(args.out/"metrics.csv",summaries)
        write_json(args.out/"progress.json",dict(completed_configurations=case["config"],
                    completed_scenarios=case["config"]*3,status="complete" if case["config"]==70 else "running"))
        print(f"Completed configurations {case['config']}/70; scenarios {case['config']*3}/210",flush=True)

if __name__=="__main__":
    main()
