"""Read-only setup prerequisites. Ready means configured/available, not field validation."""
from .room_physics import inventory
from .topology import temperature_conflicts

def supports_hourly(features):
    return isinstance(features,int) and not isinstance(features,bool) and bool(features & 2)

def audit(topology,room_readings,telemetry,weather_entities,*,outdoor_reading=None):
    checks=[]
    def add(code,owner,status,**details):
        checks.append({"code":code,"owner":owner,"status":status,**details})
    rooms=topology.get("rooms",[])
    conflicts=temperature_conflicts(topology)
    for r in rooms:
        rid=r["id"]
        reads=room_readings.get(rid,{}).get("readings",[])
        status="ready" if reads and all(x.get("status")=="reported" for x in reads) and rid not in conflicts else "review"
        add("room_temperature",r["name"],status,readings=[{"entity_id":x.get("entity_id"),"status":x.get("status"),"age_seconds":x.get("age_seconds")} for x in reads],conflict=rid in conflicts)
        inv=inventory(topology,r)
        add("room_construction",r["name"],"ready" if inv and inv["complete_envelope"] and inv["declared_storage_wh_k"] is not None else "review")
        p=r.get("advanced_context",{})
        required=("slab_air_h_w_k","wall_air_h_w_k","slab_capacity_fraction","wall_capacity_fraction","solar_to_slab_fraction")
        add("dynamic_parameters",r["name"],"ready" if all(k in p for k in required) else "optional_missing",missing=[k for k in required if k not in p])
    add("outdoor","","ready" if outdoor_reading and outdoor_reading.get("status")=="reported" else "review",entity_id=topology.get("outdoor_entity_id"),readings=[{"entity_id":outdoor_reading.get("entity_id"),"status":outdoor_reading.get("status"),"age_seconds":outdoor_reading.get("age_seconds")}] if outdoor_reading else [])
    for s in topology.get("sources",[]):
        sid=s["id"];name=s["name"]
        rows={v["role"]:v for v in telemetry if v.get("group")=="sources" and v.get("owner_id")==sid}
        roles=("supply_temperature","return_temperature","flow")
        missing=[r for r in roles if r not in rows or rows[r].get("status")!="reported"]
        add("source_hydraulics",name,"ready" if not missing else "review",missing=missing,readings=[{"role":r,"entity_id":v.get("entity_id"),"status":v.get("status"),"age_seconds":v.get("age_seconds"),"unit":v.get("unit")} for r,v in rows.items()])
        add("source_mode",name,"ready" if s.get("mode_binding") else "review")
        add("fluid",name,"ready" if s.get("density_kg_m3") and s.get("cp_j_kgk") else "review")
        if s.get("source_type")=="heat_pump":
            add("defrost",name,"ready" if rows.get("defrost",{}).get("status")=="reported" else "review")
            add("capacity_grid",name,"ready" if s.get("capacity_reference") else "optional_missing")
        add("power_boundary",name,"ready" if s.get("power_boundary_confirmed") and all(rows.get(r,{}).get("status")=="reported" for r in ("thermal_power","electrical_power")) else "optional_missing")
    sources=topology.get("sources",[])
    if len(sources)>1:
        flows=[v.get("entity_id") for v in telemetry if v.get("group")=="sources" and v.get("role")=="flow"]
        modes=[s.get("mode_binding",{}).get("entity_id") for s in sources]
        good=len(flows)==len(sources) and all(modes) and len(set(flows+modes))==2*len(sources)
        add("hybrid_isolation","","ready" if good else "review")
    eid=topology.get("advanced_context",{}).get("forecast_entity")
    candidates=[x for x in weather_entities if supports_hourly(x.get("supported_features"))]
    valid=any(x.get("entity_id")==eid and x.get("available") for x in candidates)
    add("hourly_forecast","","ready" if valid else "review",entity_id=eid,candidates=candidates)
    return {"checks":checks,"ready":sum(c["status"]=="ready" for c in checks),"review":sum(c["status"]=="review" for c in checks),"optional_missing":sum(c["status"]=="optional_missing" for c in checks),"field_validation":False}
