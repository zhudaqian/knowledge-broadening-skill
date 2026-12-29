#!/usr/bin/env python3
"""Summarize a human/agent-graded criterion-referenced diagnostic. No NLP grading."""
import argparse, json
from fractions import Fraction
from pathlib import Path
from typing import Any

DOMAINS=("GEO","HIS","IND","ENE","LIF","POP","GOV","PSY","ART")
WEIGHTS={"L1":Fraction(25,100),"L2":Fraction(35,100),"L3":Fraction(40,100)}
LEVELS=(*WEIGHTS,"L4")
EXT_MODULES=("ECON","HGEO","DATA","TECH")

def round_pct(n):
    # one decimal, deterministic, half up for non-negative percentages
    return (int(n * 10 + Fraction(1,2))) / 10

def require(condition,message):
    if not condition:
        raise ValueError(message)

def evidence_score(row):
    label=row.get("item_id","<unknown>")
    status=row.get("attempt_status")
    if "neutral_clarification" in row:
        require(type(row["neutral_clarification"]) is bool,f"{label}: neutral_clarification must be boolean")
    require(status in ("scored","unassessed"),f"{label}: invalid attempt_status")
    if status=="unassessed":
        require(row.get("score") is None,f"{label}: unassessed score must be null")
        require(row.get("explicit_dont_know",False) is False,
                f"{label}: explicit don't-know unaided response must be scored 0, not unassessed")
        return None
    require(row.get("response_format")=="open" and row.get("assistance")=="independent",
            f"{label}: only independent open response may be scored")
    criteria=row.get("criteria")
    require(isinstance(criteria,list) and len(criteria)==3 and
            all(isinstance(c,str) and c.strip() for c in criteria),
            f"{label}: three frozen evidence criteria required")
    met=row.get("criteria_met")
    require(isinstance(met,list) and len(met)==3 and all(type(x) is bool for x in met),
            f"{label}: criteria_met must be exactly three booleans")
    raw=row.get("score")
    require(type(raw) is int and 0<=raw<=3 and raw==sum(met),
            f"{label}: score must equal demonstrated criteria count in 0..3")
    if row.get("explicit_dont_know",False):
        require(raw==0,f"{label}: explicit don't-know must be scored 0")
    return raw

def summarize(document: dict[str,Any]):
    if "assessment" in document:
        require(document.get("schema_version")==2,"checkpoint schema_version 2 required")
        assessment=document["assessment"]
    else:
        assessment=document
    require(isinstance(assessment,dict),"assessment must be an object")
    require(isinstance(assessment.get("bank_id"),str) and assessment["bank_id"].strip(),
            "assessment bank_id required")
    require(isinstance(assessment.get("items"),list),"assessment.items must be an array")
    baseline={}; challenge={d:[] for d in DOMAINS}; seen=set()
    for row in assessment["items"]:
        require(isinstance(row,dict),"item must be an object")
        domain,level,item_id=(row.get(k) for k in ("domain_id","level","item_id"))
        require(domain in DOMAINS and level in LEVELS,"unknown domain or level")
        require(isinstance(item_id,str) and item_id and item_id not in seen,
                "missing or duplicate item_id")
        seen.add(item_id)
        require(type(row.get("comparable")) is bool,f"{item_id}: mark comparable explicitly")
        require(row.get("confidence","unknown") in ("high","medium","low","unsure","unknown"),
                f"{item_id}: invalid confidence category")
        raw=evidence_score(row)
        result={"item_id":item_id,"level":level,"raw_score":raw,"out_of":3,
                "comparable":row["comparable"],"confidence":row.get("confidence","unknown")}
        for key in ("neutral_clarification","unassessed_reason","explicit_dont_know"):
            if key in row: result[key]=row[key]
        if not row["comparable"]:
            result["excluded_reason"]=row.get("replacement_reason") or "non-comparable or contaminated"
        elif row.get("replacement_reason"):
            result["replacement_reason"]=row["replacement_reason"]
        if level=="L4":
            challenge[domain].append(result)
            continue
        require((domain,level) not in baseline,f"{domain}/{level}: duplicate active anchor slot")
        baseline[domain,level]=result

    rows=[]
    exact_complete=[]
    observed_total=0
    substitutions=[]
    high_errors=[]
    low_success=[]
    for d in DOMAINS:
        levels={}
        K=Fraction(0); U=Fraction(0); coverage=0
        for level,w in WEIGHTS.items():
            row=baseline.get((d,level),{"level":level,"raw_score":None,"out_of":3,
                                       "comparable":None,"confidence":"unknown"})
            levels[level]=row
            raw=row["raw_score"] if row["comparable"] else None
            if raw is None:
                U+=w*100
            else:
                coverage+=1
                K+=w*Fraction(raw,3)*100
                if row.get("replacement_reason"):
                    substitutions.append({"domain_id":d,"level":level,"item_id":row["item_id"],
                                          "reason":row["replacement_reason"]})
                # Simple item-level observations, not a calibration index.
                if row["confidence"]=="high" and raw==0:
                    high_errors.append(row["item_id"])
                if row["confidence"]=="low" and raw==3:
                    low_success.append(row["item_id"])
        observed_total+=coverage
        if coverage==3: exact_complete.append(K)
        rows.append({"domain_id":d,"coverage":f"{coverage}/3","levels":levels,
                     "status":"complete" if coverage==3 else ("partial" if coverage else "unassessed"),
                     "domain_percent":round_pct(K) if coverage==3 else None,
                     "observed_weighted_contribution":round_pct(K),
                     "possible_score_bounds_percent":[round_pct(K),round_pct(K+U)] if coverage else [0.0,100.0],
                     "L4_challenges":challenge[d]})
    overall=round_pct(sum(exact_complete,Fraction(0))/len(DOMAINS)) if observed_total==27 else None
    output={"bank_id":assessment["bank_id"],"baseline_coverage":f"{observed_total}/27",
            "domain_results":rows,"overall_percent":overall,
            "aggregate_rule":"Nine domains equally weighted, all 27 comparable independent open anchors required; L4 excluded.",
            "bounds_rule":"Bounds are mathematical minimum/maximum for unobserved scores, not a statistical confidence interval.",
            "substitutions":substitutions,
            "calibration_observations":{"high_confidence_zero_point_items":high_errors,
                                          "low_confidence_full_point_items":low_success,
                                          "note":"Confidence is self-reported, separate from score; no normative index."},
            "limitations":"Criterion-referenced sample only; assistant/educator must grade against frozen evidence and review exposure and independence. No IQ or normative percentile."}

    if "extensions" in assessment:
        output["extension_results"]=summarize_extensions(assessment["extensions"])
        output["extension_rule"]="Each optional module separately scored; excluded from baseline and overall_percent."
    return output

def summarize_extensions(modules):
    require(isinstance(modules,list),"assessment.extensions must be an array")
    out=[]; seen_modules=set(); seen_ids=set()
    for module in modules:
        require(isinstance(module,dict),"extension module must be an object")
        mid=module.get("module_id")
        require(mid in EXT_MODULES and mid not in seen_modules,"unknown or duplicate extension module")
        seen_modules.add(mid)
        require(isinstance(module.get("bank_id"),str) and module["bank_id"].strip(),
                f"{mid}: bank_id required")
        require(isinstance(module.get("items"),list),f"{mid}: items must be an array")
        levels={}
        for row in module["items"]:
            require(isinstance(row,dict),f"{mid}: extension item must be an object")
            level=row.get("level"); iid=row.get("item_id")
            require(row.get("domain_id")==mid and level in WEIGHTS,f"{mid}: wrong module or level")
            require(level not in levels,f"{mid}/{level}: duplicate active anchor slot")
            require(isinstance(iid,str) and iid and iid not in seen_ids,f"{mid}: duplicate/missing item_id")
            seen_ids.add(iid)
            require(type(row.get("comparable")) is bool,f"{iid}: mark comparable explicitly")
            require(row.get("confidence","unknown") in ("high","medium","low","unsure","unknown"),
                    f"{iid}: invalid confidence category")
            raw=evidence_score(row)
            item={"item_id":iid,"raw_score":raw,"out_of":3,"comparable":row["comparable"],
                  "confidence":row.get("confidence","unknown")}
            for key in ("neutral_clarification","unassessed_reason","explicit_dont_know","replacement_reason"):
                if key in row: item[key]=row[key]
            levels[level]=item
        K=Fraction(0); U=Fraction(0); coverage=0
        for level,w in WEIGHTS.items():
            item=levels.setdefault(level,{"raw_score":None,"out_of":3,
                                          "comparable":None,"confidence":"unknown"})
            raw=item["raw_score"] if item["comparable"] else None
            if raw is None: U+=w*100
            else: coverage+=1; K+=w*Fraction(raw,3)*100
        out.append({"module_id":mid,"bank_id":module["bank_id"],"coverage":f"{coverage}/3",
                    "status":"complete" if coverage==3 else ("partial" if coverage else "unassessed"),
                    "levels":levels,"module_percent":round_pct(K) if coverage==3 else None,
                    "observed_weighted_contribution":round_pct(K),
                    "possible_score_bounds_percent":[round_pct(K),round_pct(K+U)]})
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assessment_json",type=Path,help="Authorized assessment JSON or version 2 checkpoint")
    args=parser.parse_args()
    try:
        doc=json.loads(args.assessment_json.read_text(encoding="utf-8"))
        print(json.dumps(summarize(doc),ensure_ascii=False,indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))

if __name__=="__main__": main()
