from importlib.util import spec_from_file_location,module_from_spec
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'knowledge-broadening'
spec=spec_from_file_location("score_baseline",root/'scripts/score_baseline.py')
mod=module_from_spec(spec);spec.loader.exec_module(mod)
bank=json.loads((root/'assets/diagnostic-bank-v2.json').read_text())
assert len(bank["domains"])==9 and set(d["domain_id"] for d in bank["domains"])==set(mod.DOMAINS)
assert len({i["item_id"] for d in bank["domains"] for i in d["items"]})==36
assert all({i["level"] for i in d["items"]}==set(mod.LEVELS) for d in bank["domains"])
assert all(len(i["criteria_zh"])==3 and len(set(i["criteria_zh"]))==3 and len(i["prompt_zh"])>10 for d in bank["domains"] for i in d["items"])
itemdict={(d["domain_id"],i["level"]):i for d in bank["domains"] for i in d["items"]}
def mk(d,l,n,confidence="unknown",**extra):
 i=itemdict[d,l]
 row={"item_id":i["item_id"],"domain_id":d,"level":l,"comparable":True,
      "attempt_status":"scored","response_format":"open","assistance":"independent",
      "criteria":i["criteria_zh"],"criteria_met":[p<n for p in range(3)],"score":n,
      "explicit_dont_know":False,"confidence":confidence}
 row.update(extra);return row
def run(items):
 return mod.summarize({"bank_id":bank["bank_id"],"assessment_id":"fictional-test","items":items})
r=run([mk("GEO","L1",2),mk("GEO","L2",3)])
assert r["baseline_coverage"]=="2/27" and r["overall_percent"] is None
geo=r["domain_results"][0];assert geo["coverage"]=="2/3" and geo["domain_percent"] is None
assert geo["possible_score_bounds_percent"]==[51.7,91.7]
r=run([mk("GEO","L1",2),mk("GEO","L2",3),mk("GEO","L3",1),mk("GEO","L4",3)])
assert r["domain_results"][0]["domain_percent"]==65.0 and r["baseline_coverage"]=="3/27"
assert r["overall_percent"] is None and r["domain_results"][0]["L4_challenges"][0]["raw_score"]==3
all_rows=[mk(d,l,2) for d in mod.DOMAINS for l in mod.WEIGHTS]
assert run(all_rows)["overall_percent"]==66.7
r=run([mk("GEO","L1",0,explicit_dont_know=True),mk("GEO","L2",0,attempt_status="unassessed",response_format="skip",assistance="unknown",score=None,criteria_met=None)])
assert r["baseline_coverage"]=="1/27" and r["domain_results"][0]["possible_score_bounds_percent"]==[0.0,75.0]
r=run([mk("GEO","L1",3,comparable=False,replacement_reason="exposed during teaching")])
assert r["baseline_coverage"]=="0/27" and r["overall_percent"] is None
r=run([mk("GEO","L1",0,"high",explicit_dont_know=True),mk("GEO","L2",3,"low")])
assert len(r["calibration_observations"]["high_confidence_zero_point_items"])==1
assert len(r["calibration_observations"]["low_confidence_full_point_items"])==1
for invalid in ([mk("GEO","L1",3,response_format="choice")],[mk("GEO","L1",3,assistance="hinted")],
                [mk("GEO","L1",2,criteria_met=[True,True,True])],
                [mk("GEO","L1",3,explicit_dont_know=True)],
                [mk("GEO","L1",2),mk("GEO","L1",3,item_id="replacement")]):
 try: run(invalid)
 except ValueError: pass
 else: raise AssertionError("expected invalid input rejection")
blank=json.loads((root/'assets/checkpoint-v2.json').read_text())
assert mod.summarize(blank)["baseline_coverage"]=="0/27"
print("PASS: bank 36 unique prompts/108 distinct evidence criteria; partial bounds; 65% complete domain; L4 excluded; 27/27 aggregate; explicit unsure vs time skip; non-comparable exclusion; confidence separate; invalid/assisted/duplicate rejection; blank checkpoint.")

# v2.1 additive modules and independent/assisted distinctions; legacy fixtures unchanged.
eb=json.loads((root/'assets/extension-bank-v2.1.json').read_text())
assert len(eb["modules"])==4 and {m["module_id"] for m in eb["modules"]}==set(mod.EXT_MODULES)
assert all({i["level"] for i in m["items"]}==set(mod.WEIGHTS) for m in eb["modules"])
exdict={(m["module_id"],i["level"]):i for m in eb["modules"] for i in m["items"]}
assert len(exdict)==12 and len({i["item_id"] for i in exdict.values()})==12
assert all(len(i["criteria_zh"])==3 for i in exdict.values())

def extmk(mid,l,n,**extra):
    i=exdict[mid,l]
    row={"item_id":i["item_id"],"domain_id":mid,"level":l,"comparable":True,
         "attempt_status":"scored","response_format":"open","assistance":"independent",
         "criteria":i["criteria_zh"],"criteria_met":[p<n for p in range(3)],
         "score":n,"explicit_dont_know":False}
    row.update(extra); return row

def extended(rows,extension_items):
    return mod.summarize({"bank_id":bank["bank_id"],"items":rows,
        "extensions":[{"module_id":"ECON","bank_id":eb["bank_id"],"items":extension_items}]})
old=run(all_rows)
new=extended(all_rows,[extmk("ECON","L1",3),extmk("ECON","L2",1)])
assert new["baseline_coverage"]=="27/27" and new["overall_percent"]==old["overall_percent"]
assert new["domain_results"]==old["domain_results"]
e=new["extension_results"][0]
assert e["coverage"]=="2/3" and e["module_percent"] is None
assert e["possible_score_bounds_percent"]==[36.7,76.7]
e=extended([mk("GEO","L1",2)], [extmk("ECON","L1",3,neutral_clarification=True),extmk("ECON","L2",2),extmk("ECON","L3",1)])["extension_results"][0]
assert e["module_percent"]==61.7 and e["levels"]["L1"]["neutral_clarification"] is True
assert extended([], [extmk("ECON","L1",3),extmk("ECON","L2",0,explicit_dont_know=True),
    extmk("ECON","L3",0,attempt_status="unassessed",response_format="skip",assistance="unknown",score=None,criteria_met=None,unassessed_reason="time_skip")])["extension_results"][0]["coverage"]=="2/3"
for item in [extmk("ECON","L1",3,response_format="choice"),
             extmk("ECON","L1",3,assistance="hinted"),
             extmk("ECON","L1",3,neutral_clarification="yes")]:
    try: extended([], [item])
    except ValueError: pass
    else: raise AssertionError("extension must reject assistance/recognition score or invalid neutral flag")
assert run([mk("GEO","L1",2,neutral_clarification=True)])["domain_results"][0]["levels"]["L1"]["neutral_clarification"] is True
blank2=json.loads((root/'assets/checkpoint-v2.json').read_text())
assert mod.summarize(blank2)["extension_results"]==[]
blank2["assessment"].pop("extensions")
assert "extension_results" not in mod.summarize(blank2)
assert mod.summarize(blank2)["baseline_coverage"]=="0/27"
print("PASS: v2.1 12 independent extension items/36 criteria; complete and partial extension scores; legacy core rows/overall unchanged; neutral clarification flag; assisted/recognition invalid; skip vs explicit zero; optional schema compatibility.")
