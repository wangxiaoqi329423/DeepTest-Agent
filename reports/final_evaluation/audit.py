"""从归档重算实验指标。默认只验证；--export DIR 将 JSON、CSV 输出到指定目录。"""
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from agent.test_generator import generate
from agent.test_planner import CumulativePlan
from tools.result_parser import parse_result

B = "auto-20261208T095002Z-695c7235"
C = "auto-20261208T093653Z-a06c5073"
IDS = ["DT-001", "DT-002", "DT-003", "DT-004", "DT-005"]


def audit():
    with ZipFile(HERE / "evidence.zip") as z, TemporaryDirectory() as scratch:
        files = set(z.namelist())
        hashes = json.loads((HERE / "sha256.json").read_text("utf8"))
        assert files == set(hashes)
        for name in files:
            assert hashlib.sha256(z.read(name)).hexdigest() == hashes[name], name

        def read(path):
            return json.loads(z.read(path))

        def code(path):
            return z.read(path).decode("utf8").replace("\r\n", "\n")

        runs = {}
        suites = {}
        for path in sorted(f for f in files if f.endswith("/result.json")):
            loc = path.removesuffix("/result.json")
            d = read(path)
            if "/" not in loc:
                runs[loc] = {k: d.get(k) for k in ("status", "stage", "stop_reason", "model", "planned",
                            "passed", "failed", "elapsed_seconds", "pytest_seconds", "api_calls", "replay_of")}
            if loc + "/stdout.log" not in files or loc + "/plan.json" not in files:
                continue
            plans = {k: CumulativePlan.model_validate(v) for k, v in read(loc+"/plan.json").items()}
            regenerated = Path(scratch) / "test_generated.py"
            names = generate(plans, regenerated)
            saved = code(loc + "/work/generated/test_generated.py")
            assert saved == regenerated.read_text("utf8")
            assert names == [f.name for f in ast.parse(saved).body if isinstance(f, ast.FunctionDef)]
            proc = read(loc + "/process.json")
            assert not proc["trap"] and not proc["truncated"]
            data = parse_result(code(loc + "/stdout.log"), proc["exit_code"], names)
            for key in ("exit_code", "total", "passed", "failed", "error", "skipped", "failed_tests", "pytest_seconds"):
                assert data[key] == d[key], (loc,key)
            if "outcomes" in d:
                assert d["outcomes"] == data["outcomes"]
            suites[loc] = data
        # 用三方实际结果重新计算每个见证；源编号由生成器按计划顺序指定。
        def group(run):
            info = read(run+"/result.json")
            ev = run + "/evaluation"
            results = suites[ev]
            suiteplans = read(ev+"/plan.json")
            cases = suiteplans["reference/example.py"]["cases"]
            assert all(v["cases"] == cases for v in suiteplans.values())
            variants = list(suiteplans)
            assert variants == ["reference/example.py"] + [i.replace("-","_")+"/example.py" for i in IDS]
            def passed_or_failed(index, number, case):
                name = f"generated/test_generated.py::test_m{index}_{number:03d}_{case['function']}"
                return results["outcomes"][name]
            defect_tests = {k: [] for k in IDS}
            wrong, witnesses, rows = [], set(), []
            calls = read(run+"/api_calls.json")
            assert info["api_calls"] == len(calls)
            final = info["rounds"][-1]["round"]
            for row in info["rounds"]:
                n = row["round"]
                loc = f"{run}/round-{n:03d}"
                sub = suites[loc]
                assert read(loc+"/plan.json")["example.py"]["cases"] == cases[:sub["total"]]
                assert len(read(loc+"/duplicates.json")) == row["duplicates"]
                assert len(read(loc+"/proposals.json")) == row["new"] + row["duplicates"]
                found = set()
                for j, case in enumerate(cases[:sub["total"]],1):
                    test = f"test_m0_{j:03d}_{case['function']}"
                    reference = passed_or_failed(0,j,case)
                    if n == final and reference == "failed":
                        wrong.append(test)
                    if reference != "passed" or sub["outcomes"]["generated/test_generated.py::"+test] != "failed":
                        continue
                    for idx, defect in enumerate(IDS,1):
                        if passed_or_failed(idx,j,case) == "failed":
                            found.add(defect)
                            if test not in defect_tests[defect]:
                                defect_tests[defect].append(test)
                            witnesses.add(test)
                rows.append({"round":n, "new":row["new"], "duplicates":row["duplicates"], "total":sub["total"],
                             "passed":sub["passed"],"failed":sub["failed"],"found":sorted(found),
                             "pytest_seconds":sub["pytest_seconds"]})
            oracle = read(run+"/defects.json")
            assert set(wrong) == set(oracle["reference_failures"])
            for defect in IDS:
                assert set(defect_tests[defect]) == {e["test"] for e in oracle["evidence"][defect]}
            hits = sum(bool(v) for v in defect_tests.values())
            assert hits == oracle["detected"] and len(IDS) == oracle["total"]
            dup = sum(r["duplicates"] for r in rows)
            nn = len(cases)
            elapsed = info["elapsed_seconds"]
            final_failed = suites[f"{run}/round-{final:03d}"]["failed_tests"]
            false_alarms = [k for k in final_failed if k.rsplit("::",1)[1] in wrong]
            return dict(source=run, cases=nn, valid=nn-len(wrong), wrong=len(wrong), witness_tests=len(witnesses),
                        detected=hits, missed=5-hits, detection_rate=hits/5, miss_rate=(5-hits)/5,
                        duplicates=dup, duplicate_rate=dup/(nn+dup), executed=sum(r["total"] for r in rows),
                        pytest_seconds=round(sum(r["pytest_seconds"] for r in rows),7),
                        scoring_seconds=results["pytest_seconds"], elapsed_seconds=elapsed, api_calls=len(calls),
                        seconds_per_defect=elapsed/hits if hits else None, calls_per_defect=len(calls)/hits if hits else None,
                        money_per_defect=None, human_minutes=None, rounds=rows, evidence=defect_tests,
                        reference_failures=wrong, combined_false_alarms=false_alarms, stop_reason=info["stop_reason"])
        for path in ["round-001/work/source/example.py","evaluation/manifest.json",
                     *["evaluation/work/source/"+k+"/example.py" for k in ["reference",*[d.replace("-","_") for d in IDS]]]]:
            assert z.read(B+"/"+path) == z.read(C+"/"+path), path
        base = code(C+"/evaluation/work/source/reference/example.py")
        assert base == (ROOT/"workspace/demo_project/example.py").read_text("utf8")
        mutations = read(C+"/evaluation/manifest.json")
        assert mutations == json.loads((ROOT/"experiments/demo_defects.json").read_text("utf8"))
        combined = base
        for mutation in mutations:
            anchor = mutation["correct"]
            assert base.count(anchor) == 1
            single = base.replace(anchor, mutation["mutated"])
            assert single == code(C+"/evaluation/work/source/"+mutation["id"].replace("-","_")+"/example.py")
            combined = combined.replace(anchor, mutation["mutated"])
        assert combined == code(C+"/round-001/work/source/example.py")
        for run in (C,B):
            for row in read(run+"/result.json")["rounds"]:
                assert combined == code(f"{run}/round-{row['round']:03d}/work/source/example.py")
        replays = {}
        for run,d in runs.items():
            if d["replay_of"]:
                parent = d["replay_of"]
                if parent in ["round-001","round-003","evaluation"]:
                    parent = C + "/" + parent
                assert suites[run]["outcomes"] == suites[parent]["outcomes"]
                replays[run] = parent
        groups = {"A":{**dict.fromkeys(FIELDS), "source":"用户确认无已记录人工实验"},
                  "B":group(B), "C":group(C)}
        budget = min(groups[g]["cases"] for g in ("B","C"))
        prefix = {g: [k for k,v in groups[g]["evidence"].items() if any(int(n.split("_")[2]) <= budget for n in v)]
                  for g in ("B","C")}
        return {"baseline_commit":"1bd1bd3","known_defects":IDS,"groups":groups,"history":runs,"replays":replays,
                "equal_prefix":{"case_budget":budget,"detected_ids":prefix},"verified_suites":sorted(suites),
                "evidence_files":len(files)}


FIELDS = ["cases","valid","wrong","witness_tests","detected","missed","detection_rate","miss_rate","duplicates",
          "duplicate_rate","executed","pytest_seconds","scoring_seconds","elapsed_seconds","api_calls",
          "seconds_per_defect","calls_per_defect","money_per_defect","human_minutes","source"]


def export(data, folder):
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"summary.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n","utf8")
    with (folder/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["group",*FIELDS])
        for g, values in data["groups"].items():
            writer.writerow([g,*[values.get(k) for k in FIELDS]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export",type=Path)
    args = parser.parse_args()
    data = audit()
    if args.export:
        export(data,args.export)
    else:
        assert data == json.loads((HERE/"summary.json").read_text("utf8"))
    print("已核对",data["evidence_files"],"份文件及",len(data["verified_suites"]),"次套件执行。")
