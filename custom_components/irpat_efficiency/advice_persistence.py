"""Conservative six-hour evidence checks for two-day heating advice.

Thresholds are provisional. A daily mean alone can hide a reversed or
short-lived error caused by gains, ventilation or changing weather.
"""
from statistics import mean
from .weather_history import valid

SLOT=300
BLOCK=21600
DAY=86400
TOLERANCE=.3
EPS=1e-9

def blocks(rooms, series, start):
    """Eight aligned six-hour blocks; all rooms and outdoors, no interpolation."""
    ids=[r["id"] for r in rooms]
    if not ids or not all(valid(r.get("target_c")) for r in rooms):
        return None
    areas=[r.get("area_m2") for r in rooms]
    weights=areas if all(valid(a) and a>0 for a in areas) else [1]*len(ids)
    outdoor=series.get("__outdoor__",{})
    result=[]
    for begin in range(start,start+2*DAY,BLOCK):
        keys=[str(s) for s in range(begin,begin+BLOCK,SLOT)
              if valid(outdoor.get(str(s))) and all(valid(series.get(i,{}).get(str(s))) for i in ids)]
        coverage=len(keys)/(BLOCK//SLOT)
        if coverage<.9:
            return None
        errors={r["id"]:mean(series[r["id"]][k]-r["target_c"] for k in keys) for r in rooms}
        common=sum(errors[i]*w for i,w in zip(ids,weights))/sum(weights)
        result.append({"coverage":coverage,"outdoor_c":mean(outdoor[k] for k in keys),
                       "errors":errors,"residuals":{i:errors[i]-common for i in ids}})
    return result

def comparable_weather(rows):
    return rows is not None and all(abs(rows[i]["outdoor_c"]-rows[i+4]["outdoor_c"])<=2+EPS for i in range(4))

def directional_evidence(rows,rid,direction):
    """Require 3/4 blocks per day in direction; no strong reversal in any block."""
    if rows is None or direction not in ("increase","decrease"):
        return False,[]
    sign=-1 if direction=="increase" else 1
    counts=[]
    reversal=False
    for start in (0,4):
        day=rows[start:start+4]
        counts.append(sum(sign*b["errors"][rid]>TOLERANCE+EPS and sign*b["residuals"][rid]>TOLERANCE+EPS for b in day))
        reversal |= any(sign*b["errors"][rid]<-TOLERANCE-EPS or sign*b["residuals"][rid]<-TOLERANCE-EPS for b in day)
    return min(counts)>=3 and not reversal,counts

def common_persistent(rows,sign):
    if rows is None or not comparable_weather(rows) or sign not in (-1,1):
        return False
    for start in (0,4):
        day=rows[start:start+4]
        if sum(all(sign*e>TOLERANCE+EPS for e in b["errors"].values()) for b in day)<3:
            return False
        if any(sign*e<-TOLERANCE-EPS for b in day for e in b["errors"].values()):
            return False
    return True
