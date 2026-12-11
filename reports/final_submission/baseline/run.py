"""从固定设计表生成断言。首次直接运行；复验可传入新的空输出目录。"""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from agent.test_planner import Plan, Case
from agent.test_generator import generate
from agent.pipeline import save
from experiments.evaluator import mutate, catalog, score
from tools.test_runner import execute

run = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"observed"
run.mkdir(parents=True, exist_ok=False)
raw = (HERE/"design.json").read_bytes()
design = json.loads(raw)
cases = [Case(function=f,goal=goal,category="boundary",args=[x],kwargs={},
              expected={"kind":k,"value":y}) for f,goal,x,k,y in design["cases"]]
plan = Plan(cases=cases)
archive=ROOT/"reports/final_evaluation/evidence.zip"
with ZipFile(archive) as z:
    start="auto-20261208T093653Z-a06c5073"
    reference=z.read(start+"/evaluation/work/source/reference/example.py").decode("utf8").replace("\r\n","\n")
    combined=z.read(start+"/round-001/work/source/example.py")
    analysis=json.loads(z.read(start+"/round-001/analysis.json"))["example.py"]
assert combined.decode("utf8").replace("\r\n","\n")==mutate(reference,catalog())
work=run/"work"
(work/"source").mkdir(parents=True)
(work/"source/example.py").write_bytes(combined)
names=generate({"example.py":plan}, work/"generated/test_generated.py")
save(run/"plan.json",plan.model_dump())
result=execute(work,run,names)
save(run/"result.json",result)
if result["status"]=="error": raise RuntimeError("组合执行错误")
scored=score(run,reference,catalog(),plan,analysis,[{"round":1,"failed_tests":result["failed_tests"]}])
save(run/"score.json",dict(design_sha256=hashlib.sha256(raw).hexdigest(),**scored))
print(result["total"],result["passed"],result["failed"],scored["detected"],scored["reference_failures"])
