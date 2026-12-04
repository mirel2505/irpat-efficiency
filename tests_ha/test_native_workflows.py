"""Native configuration, journal and profile persistence in actual HA Core."""
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component

try:
    from pytest_homeassistant.common import MockConfigEntry
except ModuleNotFoundError as exc:
    if exc.name != "pytest_homeassistant":
        raise
    from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.irpat_efficiency.const import DOMAIN
from custom_components.irpat_efficiency.topology import add_item, empty_topology


async def test_native_options_edit_and_save(hass: HomeAssistant, enable_custom_integrations):
    topology, floor = add_item(empty_topology(), "floors", "Test floor")
    topology, room = add_item(topology, "rooms", "Original", floor_id=floor, heating_target_c=22)
    entry = MockConfigEntry(domain=DOMAIN, title="Test", data={}, options={"topology": topology})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    manager = hass.config_entries.options
    result = await manager.async_init(entry.entry_id)
    result = await manager.async_configure(result["flow_id"], {"next_step_id": "all_actions"})
    flow_id = result["flow_id"]
    assert result["type"] is FlowResultType.MENU
    assert "edit" in result["menu_options"]
    result = await manager.async_configure(flow_id, {"next_step_id": "edit"})
    assert result["step_id"] == "edit"
    result = await manager.async_configure(flow_id, {"collection": "rooms"})
    assert result["step_id"] == "edit_select"
    result = await manager.async_configure(flow_id, {"item_id": room})
    assert result["step_id"] == "edit_item"
    result = await manager.async_configure(flow_id, {"name": "Renamed room", "heating_target_c": 23})
    assert result["type"] is FlowResultType.MENU, result
    # Confirming an edit applies it before closing the menu.
    assert entry.options["topology"]["rooms"][0]["name"] == "Renamed room"
    result = await manager.async_configure(flow_id, {"next_step_id": "save"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    stored = entry.options["topology"]["rooms"][0]
    assert stored["id"] == room
    assert stored["floor_id"] == floor
    assert stored["name"] == "Renamed room"
    assert stored["heating_target_c"] == 23
    assert entry.state is ConfigEntryState.LOADED


async def test_journal_profile_survive_reload(hass: HomeAssistant, hass_ws_client, enable_custom_integrations):
    topology, floor = add_item(empty_topology(), "floors", "Floor")
    topology, zone = add_item(topology, "zones", "Zone")
    topology, room = add_item(topology, "rooms", "Room", floor_id=floor)
    topology, manifold = add_item(topology, "manifolds", "Manifold", floor_id=floor, zone_id=zone)
    topology, circuit = add_item(topology, "circuits", "Circuit", manifold_id=manifold, room_id=room, position=1)
    entry = MockConfigEntry(domain=DOMAIN, title="Test", data={}, options={"topology": topology})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    from custom_components.irpat_efficiency.panel import _installed_version
    await client.send_json({"id": 1, "type": f"{DOMAIN}/overview"})
    version_reply = await client.receive_json()
    assert version_reply["success"], version_reply
    assert version_reply["result"][0]["integration_version"] == await hass.async_add_executor_job(_installed_version)
    sequence = 1

    async def call(command, **fields):
        nonlocal sequence
        sequence += 1
        await client.send_json({"id": sequence, "type": f"{DOMAIN}/{command}",
                                "entry_id": entry.entry_id, **fields})
        response = await client.receive_json()
        assert response["success"], response
        return response["result"]

    initial = await call("journal_append", manifold_id=manifold, readings={circuit: 1.2},
                         phase="observation")
    profile = await call("profile_create", zone_id=zone, name="Reference",
                         mode="heating", snapshot_ids=[initial["id"]])
    later = await call("journal_append", manifold_id=manifold, readings={circuit: 0.9},
                       phase="observation")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    result = await call("profile_review", profile_id=profile["id"], snapshot_id=later["id"])
    assert result["automatic_restore"] is False
    assert result["rows"][0]["circuit_id"] == circuit
    assert result["rows"][0]["reference_lmin"] == 1.2
    assert result["rows"][0]["observed_lmin"] == 0.9
    assert abs(result["rows"][0]["difference_lmin"] + 0.3) < 1e-9


async def test_non_admin_cannot_read_or_modify(hass: HomeAssistant, hass_ws_client,
                                               hass_admin_user, enable_custom_integrations):
    entry = MockConfigEntry(domain=DOMAIN, title="Test", data={}, options={"topology": empty_topology()})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    # Same permission downgrade used by Home Assistant's websocket tests.
    hass_admin_user.groups = []
    assert not hass_admin_user.is_admin
    commands = [
        {"type": f"{DOMAIN}/overview"},
        {"type": f"{DOMAIN}/configuration", "entry_id": entry.entry_id},
        {"type": f"{DOMAIN}/configuration_action", "entry_id": entry.entry_id,
         "revision":"invalid", "action":"add_floor", "payload":{"name":"Forbidden"}},
        {"type": f"{DOMAIN}/export_data", "entry_id": entry.entry_id, "format": "json"},
        {"type": f"{DOMAIN}/journal_append", "entry_id": entry.entry_id,
         "manifold_id": "unknown", "readings": {"unknown": 1}, "phase": "observation"},
    ]
    commands.extend([
        {"type": f"{DOMAIN}/weekly_report", "entry_id":entry.entry_id, "mode":"heating"},
        {"type": f"{DOMAIN}/intelligence", "entry_id":entry.entry_id},
        {"type": f"{DOMAIN}/configuration_backup", "entry_id": entry.entry_id, "revision":"invalid", "action":"export"},
        {"type": f"{DOMAIN}/intervention_add", "entry_id": entry.entry_id, "fields":{}},
        {"type": f"{DOMAIN}/local_alerts", "entry_id": entry.entry_id, "revision":"invalid", "previous":False, "enabled":True},
        {"type": f"{DOMAIN}/hybrid_cost", "entry_id": entry.entry_id, "revision": "invalid",
         "heat_pump_id":"x", "fuel_source_id":"y", "fields":{}},
        {"type": f"{DOMAIN}/room_chart", "entry_id": entry.entry_id, "revision":"invalid",
         "room_id":"x", "hours":24,"mode":"heating"},
        {"type": f"{DOMAIN}/manual_energy", "entry_id": entry.entry_id,
         "action": "add", "revision": "invalid", "fields": {}},
        {"type": f"{DOMAIN}/adjustment_review", "entry_id": entry.entry_id,
         "zone_id": "z", "snapshot_id": "s", "revision": "invalid", "token": "a"*64,
         "decision": "keep", "confirmed": True},
        {"type": f"{DOMAIN}/flow_trial", "entry_id": entry.entry_id, "zone_id": "z",
         "room_id": "r", "revision": "invalid", "source_min": 7, "source_max": 15,
         "loop_min": .5, "loop_max": 3, "confirmed": True},
    ])
    for sequence, command in enumerate(commands, 1):
        await client.send_json({"id": sequence, **command})
        result = await client.receive_json()
        assert not result["success"], result
        assert result["error"]["code"] == "unauthorized", result


async def test_beta1_journal_and_history_migrate_without_reset(hass, hass_ws_client, enable_custom_integrations):
    """Seed version-1 HA stores with legacy data, then load/reload Beta 2 code."""
    from datetime import datetime, timezone
    from copy import deepcopy
    from homeassistant.helpers.storage import Store
    from custom_components.irpat_efficiency.storage_identity import storage_key
    from custom_components.irpat_efficiency.journal import make_snapshot
    from custom_components.irpat_efficiency.history_store import RoomHistory

    topology, floor = add_item(empty_topology(), "floors", "Test floor")
    topology, zone = add_item(topology, "zones", "Heating")
    topology, room = add_item(topology, "rooms", "Room", floor_id=floor, heating_target_c=22)
    topology, mid = add_item(topology, "manifolds", "Manifold", floor_id=floor, zone_id=zone)
    topology, cid = add_item(topology, "circuits", "Loop", manifold_id=mid, room_id=room, position=1)
    entry = MockConfigEntry(domain=DOMAIN, title="Beta 1", data={}, options={"topology": topology})
    entry.add_to_hass(hass)
    now = datetime.now(timezone.utc)
    record = make_snapshot(topology, mid, {cid: 1.2}, now=now)
    record["context"] = {"legacy": True}
    journal = Store(hass, 1, storage_key(entry, "journal"))
    history = Store(hass, 1, storage_key(entry, "history"))
    ts = int(now.timestamp())//300*300
    old_history = {"rooms": {room: {str(ts): 21.7}}, "configuration_hash": RoomHistory.fingerprint(topology),
                   "configuration_since": ts}
    await journal.async_save({"entries": [deepcopy(record)]})
    await history.async_save(deepcopy(old_history))
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    runtime = hass.data[DOMAIN]
    assert runtime["journals"][entry.entry_id].entries == [record]
    assert runtime["journals"][entry.entry_id].reviews == []
    assert runtime["histories"][entry.entry_id].data == old_history["rooms"]
    assert entry.options["topology"] == topology
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/journal_append", "entry_id": entry.entry_id,
                            "manifold_id": mid, "readings": {cid: .9}, "phase": "observation"})
    reply = await client.receive_json()
    assert reply["success"], reply
    await client.send_json({"id": 2, "type": f"{DOMAIN}/adjustment_review", "entry_id": entry.entry_id,
        "zone_id": zone, "snapshot_id": "missing", "revision": "invalid", "token": "a"*64,
        "decision": "keep", "confirmed": True})
    reply = await client.receive_json()
    assert not reply["success"] and reply["error"]["code"] == "invalid_review"
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    restored = runtime["journals"][entry.entry_id]
    assert restored.entries[0] == record and len(restored.entries) == 2
    assert restored.reviews == []
    assert runtime["histories"][entry.entry_id].data == old_history["rooms"]
    assert entry.options["topology"] == topology


async def test_manual_energy_persists_through_reload(hass, hass_ws_client, enable_custom_integrations):
    from homeassistant.util import dt as dt_util
    entry = MockConfigEntry(domain=DOMAIN,title="Manual ledger",data={},options={"topology":empty_topology()})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    store=hass.data[DOMAIN]["report_stores"][entry.entry_id]
    await client.send_json({"id":1,"type":f"{DOMAIN}/manual_energy","entry_id":entry.entry_id,
        "action":"add","revision":store.manual_energy()["revision"],
        "fields":{"date":dt_util.now().date().isoformat(),"fuel":"lpg","kind":"purchase",
                  "quantity":250,"unit":"L","cost":400,"currency":"EUR"}})
    reply=await client.receive_json()
    assert reply["success"], reply
    assert reply["result"]["records"][0]["quantity"]==250
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await client.send_json({"id":2,"type":f"{DOMAIN}/overview"})
    reply=await client.receive_json()
    assert reply["success"], reply
    row=reply["result"][0]["manual_energy"]["records"][0]
    assert row["quantity"]==250 and row["currency"]=="EUR"


async def test_hybrid_cost_scenario_is_read_only(hass, hass_ws_client, enable_custom_integrations):
    from custom_components.irpat_efficiency.dashboard_config import revision
    t,z=add_item(empty_topology(),"zones","Heating")
    t,hp=add_item(t,"sources","Heat pump",source_type="heat_pump",zone_ids=[z])
    t,boiler=add_item(t,"sources","Boiler",source_type="gas",zone_ids=[z])
    entry=MockConfigEntry(domain=DOMAIN,title="Hybrid",data={},options={"topology":t})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    before=revision(entry)
    await client.send_json({"id":1,"type":f"{DOMAIN}/hybrid_cost","entry_id":entry.entry_id,
        "revision":before,"heat_pump_id":hp,"fuel_source_id":boiler,
        "fields":{"electric_tariff":1.2,"currency":"RON","cop":3,"fuel_tariff":3,
                  "fuel_unit":"L","fuel_kwh_per_unit":7.5,"basis":"HHV",
                  "efficiency_percent":90,"auxiliary_kwh_per_heat_kwh":.01}})
    reply=await client.receive_json()
    assert reply["success"], reply
    assert abs(reply["result"]["hp_per_kwh_heat"]-.4)<1e-9
    assert revision(entry)==before


async def test_local_alerts_opt_in_preserves_topology_revision(hass, hass_ws_client, enable_custom_integrations):
    from custom_components.irpat_efficiency.dashboard_config import revision
    t=empty_topology()
    entry=MockConfigEntry(domain=DOMAIN,title="Local alerts",data={},options={"topology":t})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    before=revision(entry)
    assert not entry.options.get("local_alerts")
    await client.send_json({"id":1,"type":f"{DOMAIN}/local_alerts","entry_id":entry.entry_id,
                            "revision":before,"previous":False,"enabled":True})
    reply=await client.receive_json()
    assert reply["success"], reply
    assert reply["result"]["enabled"] is True
    assert revision(entry)==before
    await client.send_json({"id":2,"type":f"{DOMAIN}/local_alerts","entry_id":entry.entry_id,
                            "revision":before,"previous":False,"enabled":False})
    reply=await client.receive_json()
    assert not reply["success"]
    assert entry.options["local_alerts"] is True


async def test_intervention_persists_after_reload(hass, hass_ws_client, enable_custom_integrations):
    entry=MockConfigEntry(domain=DOMAIN,title="Building",data={},options={"topology":empty_topology()})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    fields={"name":"Roof retrofit","kind":"roof","start":1000,"end":2000,"note":"Added insulation"}
    await client.send_json({"id":1,"type":f"{DOMAIN}/intervention_add","entry_id":entry.entry_id,"fields":fields})
    reply=await client.receive_json()
    assert reply["success"],reply
    saved=reply["result"]
    assert saved["kind"]=="roof"
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await client.send_json({"id":2,"type":f"{DOMAIN}/overview"})
    reply=await client.receive_json()
    assert reply["success"],reply
    assert reply["result"][0]["building_reports"]["interventions"]==[saved]


async def test_configuration_restore_preserves_entry_and_requires_review(hass,hass_ws_client,enable_custom_integrations):
    from custom_components.irpat_efficiency.dashboard_config import revision
    from custom_components.irpat_efficiency.storage_identity import storage_key
    t,f=add_item(empty_topology(),"floors","Ground")
    t,r=add_item(t,"rooms","Room",floor_id=f,heating_target_c=22)
    entry=MockConfigEntry(domain=DOMAIN,title="Backup",data={},options={"topology":t})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    key=storage_key(entry,"history")
    base={"type":f"{DOMAIN}/configuration_backup","entry_id":entry.entry_id}
    await client.send_json({"id":1,**base,"action":"export","revision":revision(entry)})
    reply=await client.receive_json()
    assert reply["success"],reply
    content=reply["result"]["content"]
    changed={**t,"rooms":[{**t["rooms"][0],"heating_target_c":21}]}
    hass.config_entries.async_update_entry(entry,options={**entry.options,"topology":changed})
    await client.send_json({"id":2,**base,"action":"preview","revision":revision(entry),"content":content})
    reply=await client.receive_json()
    assert reply["success"],reply
    token=reply["result"]["token"]
    assert entry.options["topology"]["rooms"][0]["heating_target_c"]==21
    await client.send_json({"id":3,**base,"action":"restore","revision":revision(entry),"content":content,"token":token})
    assert not (await client.receive_json())["success"]
    await client.send_json({"id":4,**base,"action":"restore","revision":revision(entry),"content":content,"token":token,"confirmed":True})
    reply=await client.receive_json()
    assert reply["success"],reply
    assert entry.options["topology"]==t
    assert storage_key(entry,"history")==key


async def test_weekly_report_no_data_is_not_zero(hass,hass_ws_client,enable_custom_integrations):
    t,f=add_item(empty_topology(),"floors","Ground")
    t,r=add_item(t,"rooms","Room",floor_id=f,heating_target_c=22)
    entry=MockConfigEntry(domain=DOMAIN,title="Weekly",data={},options={"topology":t})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    await client.send_json({"id":1,"type":f"{DOMAIN}/weekly_report","entry_id":entry.entry_id,"mode":"heating"})
    reply=await client.receive_json()
    assert reply["success"],reply
    result=reply["result"]
    assert result["rooms"][r]["mean_c"] is None
    assert result["rooms"][r]["coverage"]==0
    assert result["rooms"][r]["within_observed"] is None
    assert result["electricity"]=={}
    assert result["manual_records"]==[]


async def test_beta3_temperature_store_archives_completed_days_without_reset(hass,hass_ws_client,enable_custom_integrations):
    from homeassistant.helpers.storage import Store
    from homeassistant.util import dt as dt_util
    from custom_components.irpat_efficiency.storage_identity import storage_key
    from custom_components.irpat_efficiency.history_store import RoomHistory
    from custom_components.irpat_efficiency.dashboard_config import revision
    t,f=add_item(empty_topology(),"floors","Ground")
    t,r=add_item(t,"rooms","Room",floor_id=f,heating_target_c=22)
    entry=MockConfigEntry(domain=DOMAIN,title="Beta 3 history",data={},options={"topology":t})
    entry.add_to_hass(hass)
    now=dt_util.utcnow()
    day=int(now.timestamp())//86400*86400-86400
    original={r:{str(day):21.0,str(day+300):22.0}}
    store=Store(hass,1,storage_key(entry,"history"))
    await store.async_save({"rooms":original,"configuration_hash":RoomHistory.fingerprint(t),"configuration_since":day})
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    runtime=hass.data[DOMAIN]
    h=runtime["histories"][entry.entry_id]
    assert h.data==original
    assert h.daily_archive=={}
    await h.async_sample(now)
    assert h.daily_archive[r][str(day)]["mean_c"]==21.5
    assert h.daily_archive[r][str(day)]["count"]==2
    assert h.data==original
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    restored=runtime["histories"][entry.entry_id]
    assert restored.data==original
    assert restored.daily_archive[r][str(day)]["count"]==2
    assert entry.options["topology"]==t
    client=await hass_ws_client(hass)
    await client.send_json({"id":1,"type":f"{DOMAIN}/room_chart","entry_id":entry.entry_id,
                            "revision":revision(entry),"room_id":r,"hours":720,"mode":"heating"})
    reply=await client.receive_json()
    assert reply["success"],reply
    assert reply["result"]["points"][-1]==[day,21.5,None]


async def test_native_diagnostics_excludes_private_configuration(hass, enable_custom_integrations):
    import json
    from custom_components.irpat_efficiency.diagnostics import async_get_config_entry_diagnostics
    t,f=add_item(empty_topology(),"floors","Secret floor")
    t,r=add_item(t,"rooms","Private room",floor_id=f,heating_target_c=22)
    t,_=add_item(t,"bindings","Private sensor",room_id=r,entity_id="sensor.private_room")
    entry=MockConfigEntry(domain=DOMAIN,title="Private home",data={},options={"topology":t})
    entry.add_to_hass(hass)
    hass.states.async_set("sensor.private_room", "21.234", {"unit_of_measurement":"°C"})
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    result=await async_get_config_entry_diagnostics(hass,entry)
    assert result["active"]
    assert all(result["components_loaded"].values())
    assert result["configuration_counts"]["rooms"]==1
    assert result["room_sensor_status"]["reported"]==1
    encoded=json.dumps(result).lower()
    for value in ("private","secret",entry.entry_id.lower(),r.lower(),"21.234"):
        assert value not in encoded


async def test_hourly_journal_partial_hour_and_completed_report_survive_reload(hass,hass_ws_client,enable_custom_integrations):
    from homeassistant.util import dt as dt_util
    from custom_components.irpat_efficiency.history_store import RoomHistory
    t,f=add_item(empty_topology(),"floors","Floor")
    t,r=add_item(t,"rooms","Room",floor_id=f,heating_target_c=22)
    entry=MockConfigEntry(domain=DOMAIN,title="Hourly",data={},options={"topology":t})
    entry.add_to_hass(hass)
    assert await async_setup_component(hass,DOMAIN,{})
    await hass.async_block_till_done()
    runtime=hass.data[DOMAIN]
    now=int(dt_util.utcnow().timestamp())//3600*3600
    epoch=RoomHistory.fingerprint(t)
    async def observe(stamp,temp):
        m=runtime["intelligence_monitors"][entry.entry_id]
        await m.async_observe(t,epoch,stamp,{r:temp},{},runtime["histories"][entry.entry_id],runtime["journals"][entry.entry_id])
    await observe(now-3600,21.7)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert len(runtime["intelligence_monitors"][entry.entry_id].pending)==1
    await observe(now-3300,22.4)
    await observe(now,22.0)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    client=await hass_ws_client(hass)
    await client.send_json({"id":1,"type":f"{DOMAIN}/intelligence","entry_id":entry.entry_id})
    result=await client.receive_json()
    assert result["success"],result
    data=result["result"]
    assert data["total"]==1
    assert data["reports"][0]["sample_count"]==2
    assert data["reports"][0]["rooms"][r]["heating"]["within"]==1
    assert data["summary"]["24h"]["hours"]==1
    assert len(runtime["intelligence_monitors"][entry.entry_id].pending)==1
