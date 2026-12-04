"""Real Chromium rendering and interaction with deterministic mock HA responses.

The backend is mocked here; real Core WebSocket behavior is tested separately.
"""
import json
import os
from copy import deepcopy
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

PANEL = Path(__file__).resolve().parents[1] / "custom_components/irpat_efficiency/frontend/panel.js"

FIXTURE = {
    "entry_id": "test", "name": "Test installation", "integration_version": "0.1.0-beta.2",
    "topology": {
        "floors": [{"id": "f", "name": "Ground"}],
        "zones": [{"id": "z", "name": "Zone"}],
        "rooms": [{"id": "r", "name": "Bedroom <script>not markup</script>", "floor_id": "f",
                   "heating_target_c": 22, "cooling_target_c": 25}],
        "manifolds": [{"id": "m", "name": "Manifold", "floor_id": "f", "zone_id": "z"}],
        "circuits": [{"id": "c", "name": "Loop", "position": 1, "room_id": "r", "manifold_id": "m"}],
        "sources": [{"id": "s", "name": "Heat pump", "source_type": "heat_pump","zone_ids":["z"]},
                    {"id":"b","name":"Boiler","source_type":"gas","zone_ids":["z"]}],
        "outdoor_entity_id": "sensor.test_outdoor",
        "bindings":[{"id":"tb","name":"Room sensor","room_id":"r","entity_id":"sensor.room"}],
    },
    "room_temperatures": {"r": {
        "readings": [{"name": "Sensor", "temperature_c": 21.5, "age_seconds": 20, "status": "reported"}],
        "heating": {"temperature_c": 21.5, "deviation_c": -0.5, "status": "cold", "valid_count": 1, "configured_count": 1},
        "cooling": {"temperature_c": 21.5, "deviation_c": -3.5, "status": "cold", "valid_count": 1, "configured_count": 1}}},
    "journal": [{"id": "j", "manifold_id": "m", "timestamp": "2026-11-26T12:00:00Z",
                 "phase": "observation", "flows_lmin": {"c": 0}, "manifold_total_lmin": 0,
                 "source_total_m3h": None, "note": "Manual observation"}],
    "profiles": [{"id": "p", "name": "Reference profile", "mode": "heating",
                  "created_at": "2026-11-26T12:00:00Z", "flows_lmin": {"c": 1.2},
                  "references": {"m": {"snapshot_id": "j", "circuit_ids": ["c"]}}}],
    "live_diagnostics": {"sources": {"s": {"delta_t_c": 5, "thermal_measured_w": 3000,
                          "thermal_calculated_w": 2900, "electrical_w": 800,
                          "signed_power_ratio": 3.75, "cop_status": "observed_signed_ratio"}}},
    "energy_history": {"s": {"daily": {"electric_kwh": 8.25, "coverage": .8}}},
    "defrost": {"s": {"recent": [{"start":1795990000,"end":1795990300,"duration_s":300,
                    "electric_kwh":.2,"observed_supply_drop_c":5,"thermal_extracted_kwh":.3,
                    "recovery_status":"recovered","recovery_s":180,"recovery_electric_kwh":.15}],
                    "pending_count": 1, "save_failed": True,
                    "today":{"count":1,"duration_s":300,"duration_s_count":1,"electric_kwh":.2,
                    "electric_kwh_count":1,"thermal_extracted_kwh":.3,"thermal_extracted_kwh_count":1,
                    "recovered_count":1,"recovery_s":180,"recovery_s_count":1,
                    "recovery_electric_kwh":.15,"recovery_electric_kwh_count":1}}},
    "mode_history": {"s": {"recent": [{"observed_at": 1795694400, "previous_mode": "off", "mode": "heating"}],
                           "pending_count": 0, "save_failed": False}},
    "thermal_diagnostics": {}, "history": {}, "building_reports": {},
    "weather_observations": {},
    "balance_advice": {"z": {"name": "Zone", "status": "weather_not_comparable",
        "window_start": 1796193300, "rooms": {},
        "weather_diagnostics": {"reasons": ["daily_weather_change", "block_weather_change"],
            "daily_difference_c": 4.1, "daily_means_c": [-4.8, -0.7], "max_change_c": 2,
            "heating_limit_c": 19, "blocks_complete": True,
            "block_pairs": [{"index": 0, "first_c": -5, "second_c": 0,
                             "difference_c": 5, "exceeds_limit": True}]},
        "relative_observations": {"r": {"status": "persistently_below",
                                         "median_relative_error_c": -1.5}}}},
    "hybrid_pairs":[{"heat_pump_id":"s","fuel_source_id":"b","zone_ids":["z"]}],
    "hybrid_observed":{"s":{"monthly":{"cop":3,"thermal_kwh":30,"electric_kwh":10,"coverage":.1,"cost_per_kwh_heat":.4,"currency":"RON"}}},
    "manual_energy": {"records": [], "revision": "empty"}, "manual_energy_today": "2026-11-30",
}

MOCK = """({entry, language}) => {
    window.requests = [];
    const panel = document.createElement('irpat-efficiency-panel');
    panel.hass = {language, callWS: async request => {
      window.requests.push(request);
      switch(request.type) {
        case 'irpat_efficiency/overview': return [entry];
        case 'history/history_during_period': return {'sensor.room':[{s:'21.2',lu:Date.now()/1000-60,a:{unit_of_measurement:'°C'}},{s:'unavailable',lu:Date.now()/1000-30,a:{unit_of_measurement:'°C'}}]};
        case 'irpat_efficiency/room_chart': return {start:0,end:1200,step_seconds:300,points:[[0,20,2],[300,21,1],[600,null,null],[900,22,0]],target_c:22,room_coverage:.75,outdoor_coverage:.75};
        case 'irpat_efficiency/configuration':
          entry.topology.bindings ||= [];
          return {revision:'one',topology:entry.topology,native_floors:{},native_areas:{},
                  entities:[{entity_id:"sensor.test_outdoor",name:"Outside sensor",temperature_c:5},{entity_id:"sensor.test_other",name:"Other sensor",temperature_c:7}],room_temperatures:entry.room_temperatures};
        case 'irpat_efficiency/configuration_action':
          if(request.action==='add_floor')entry.topology.floors.push({id:'newfloor',name:request.payload.name});
          return {revision:'two',topology:entry.topology,native_floors:{},native_areas:{},
                  entities:[{entity_id:"sensor.test_outdoor",name:"Outside sensor",temperature_c:5},{entity_id:"sensor.test_other",name:"Other sensor",temperature_c:7}],room_temperatures:entry.room_temperatures};
        case 'irpat_efficiency/journal_append':
          entry.journal.push({id:'new',manifold_id:request.manifold_id,
            timestamp:'2026-11-27T12:00:00Z',phase:request.phase,
            flows_lmin:request.readings,note:request.note});
          return entry.journal.at(-1);
        case 'irpat_efficiency/manual_energy':
          if(request.revision!==entry.manual_energy.revision)throw new Error('stale ledger');
          if(request.action==='add')entry.manual_energy.records.push({id:'manual-1',...request.fields,source_name:'Heat pump'});
          if(request.action==='edit')entry.manual_energy.records=entry.manual_energy.records.map(r=>r.id===request.record_id?{id:r.id,...request.fields}:r);
          if(request.action==='delete')entry.manual_energy.records=entry.manual_energy.records.filter(r=>r.id!==request.record_id);
          entry.manual_energy.revision+='-saved';
          return structuredClone(entry.manual_energy);
        case 'irpat_efficiency/intervention_add':
          entry.building_reports.interventions ||= [];
          entry.building_reports.interventions.push({id:'work-1',...request.fields});
          return entry.building_reports.interventions.at(-1);
        case 'irpat_efficiency/intelligence': {
          const s={hours:1,expected_hours:24,manual_events:0,rooms:[{name:'Living',mode:'heating',mean_c:21,within_fraction:.5,coverage:.75}],recommendations:[{room:'Living',direction:'increase',hours:1,last:1700000000}],diagnostic_statuses:{review_conditions:1}};
          return {summary:{'24h':s,'7d':s,'30d':s,all:s},reports:[],flow_history:[{name:'Manifold',current_at:'2026-11-26T12:00:00Z',current:[{position:1,value:1}],comparisons:[],total_previous:0}],next_offset:null};
        }
        case 'irpat_efficiency/weekly_report':
          return {first:'2026-11-23',last:'2026-11-29',timezone:'Europe/Bucharest',mode:request.mode,
                  rooms:{r:{mean_c:21.5,min_c:20,max_c:22,within_observed:.75,coverage:.5}},
                  outdoor:{mean_c:4,coverage:.8},electricity:{s:{week:{electric_kwh:42,coverage:.5,current_tariff_cost:{amount:50.4,currency:'RON'},modes:{heating:{cop:3,coverage:.3}}}}},
                  fuel:{b:{week:{raw_unit:'L',raw_quantity:10}}},manual_records:[],storage_warnings:{}};
        case 'irpat_efficiency/hybrid_cost': return {currency:'RON',hp_per_kwh_heat:.4,fuel_per_kwh_heat:.456,break_even_cop:2.63,lower_cost:'heat_pump'};
        case 'irpat_efficiency/profile_review':
          return {rows:[{position:1,name:'Loop',reference_lmin:1.2,
                         observed_lmin:0,difference_lmin:-1.2}]};
        case 'irpat_efficiency/export_data':
          return {filename:'irpat-export.json',mime:'application/json',
                  content:JSON.stringify({format:'irpat_efficiency.export',version:1}),
                  storage_status:{}};
        default: throw new Error('Unexpected command '+request.type);
      }
    }};
    document.body.append(panel);
}"""


def run_case(browser, language, width, dark):
    context = browser.new_context(viewport={"width": width, "height": 900},
                                  color_scheme="dark" if dark else "light",
                                  accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    ro = language == "ro"
    word = lambda a, b: a if ro else b
    page.route("http://irpat.test/**", lambda route: route.fulfill(
        content_type="text/html", body="<html><body style='margin:0'></body></html>"))
    page.goto("http://irpat.test/")
    if not ro:
        page.evaluate("()=>localStorage.setItem('thermelyvo.language','en')")
    page.add_style_tag(content=":root{--primary-text-color:" + ("#eee" if dark else "#222") +
                       ";--primary-background-color:" + ("#171717" if dark else "#fafafa") +
                       ";--card-background-color:" + ("#252525" if dark else "#fff") +
                       ";--secondary-text-color:" + ("#ccc" if dark else "#555") +
                       ";--secondary-background-color:#8882;--divider-color:#8886;--primary-color:#176f9e;--text-primary-color:#fff}")
    page.add_script_tag(path=str(PANEL))
    page.evaluate(MOCK, {"entry": FIXTURE, "language": "en"})
    panel = page.locator("irpat-efficiency-panel")
    expect(panel.get_by_role("heading", name="Test installation", exact=True)).to_be_visible()
    before_demo=page.evaluate("window.requests.length")
    panel.get_by_role("button",name=word("Explorează demo","Explore demo"),exact=True).click()
    expect(panel.get_by_role("heading",name=word("MOD DEMONSTRATIV","DEMO MODE"),exact=True)).to_be_visible()
    expect(panel.get_by_role("heading",name="Test installation",exact=True)).to_have_count(0)
    panel.locator(".room-tile").first.locator("summary").click()
    panel.locator(".room-tile").first.get_by_label(word("Țintă demo (°C)","Demo target (°C)"),exact=True).fill("23")
    panel.locator(".room-tile").first.get_by_role("button",name=word("Aplică în demo","Apply in demo"),exact=True).click()
    expect(panel.locator(".room-tile").first).to_have_attribute("data-status","cold")
    panel.locator("button[data-demo-page=flows]").click()
    panel.get_by_label(word("Living (l/min)","Living room (l/min)"),exact=True).fill("1.5")
    panel.get_by_role("button",name=word("Înregistrează observația demo","Record demo observation"),exact=True).click()
    expect(panel.get_by_text("4.30 l/min",exact=True)).to_be_visible()
    panel.locator("button[data-demo-page=energy]").click()
    panel.get_by_label(word("Tarif demo (lei/kWh)","Demo tariff (RON/kWh)"),exact=True).fill("2")
    expect(panel.get_by_text(word("Estimare pentru 14 kWh: 28.00 RON","Estimate for 14 kWh: 28.00 RON"),exact=True)).to_be_visible()
    panel.locator("button[data-demo-page=analysis]").click()
    expect(panel.get_by_text("34 °C",exact=True)).to_be_visible()
    assert page.evaluate("window.requests.length")==before_demo, "Demo must not call HA"
    panel.get_by_role("button",name=word("Ieși din demo","Exit demo"),exact=True).click()
    expect(panel.get_by_role("heading",name="Test installation",exact=True)).to_be_visible()
    expect(panel.get_by_text("21.5 °C", exact=True)).to_be_visible()
    expect(panel.get_by_text("0.1.0-beta.2", exact=True)).to_be_visible()
    expect(panel.locator(".room-tile")).to_have_attribute("data-status", "cold")
    assert panel.locator(".room-tile").bounding_box()["height"] <= 88, "Closed room tile too tall"
    assert panel.locator(".comfort-grid").evaluate("(e) => getComputedStyle(e).gridTemplateColumns.split(\' \').length") == 3
    assert panel.locator(".room-tile .room-detail").evaluate("(e) => !e.open")
    panel.locator(".room-tile .room-detail > summary").click()
    expect(panel.get_by_role("button", name=word("Aplică ținta","Apply target"), exact=True)).to_be_visible()
    chart=panel.locator(".temperature-chart")
    chart.locator("summary").click()
    expect(chart.locator("svg")).to_have_count(2)
    assert chart.locator("polyline").count()==2
    assert chart.locator("circle").count()==2
    chart.get_by_label(word("Perioadă grafic","Chart period")).select_option("168")
    page.wait_for_function("window.requests.some(r=>r.type==='irpat_efficiency/room_chart'&&r.hours===168)")
    recorder=panel.locator(".recorder-history")
    recorder.locator("summary").click()
    recorder.get_by_role("button",name=word("Citește istoricul HA","Read HA history")).click()
    expect(recorder.locator("svg circle")).to_have_count(1)
    assert page.evaluate("window.requests.find(r=>r.type==='history/history_during_period').entity_ids[0]")=="sensor.room"
    panel.locator(".room-tile .room-detail > summary").click()
    expect(panel.get_by_role("heading", name=word("Echilibrul casei","Home comfort"), exact=True)).to_be_visible()
    expect(panel.get_by_role("heading", name=word("Următorul pas","Next step"), exact=True)).to_be_visible()
    expect(panel.get_by_text(word("Diferența mediilor de 24 h: 4.10 °C · limită 2.00 °C",
                                  "Difference between 24 h means: 4.10 °C · limit 2.00 °C"), exact=True)).to_be_visible()
    expect(panel.get_by_role("heading", name=word("Dezechilibru relativ observat (fără recomandare de reglaj)",
        "Observed relative imbalance (no adjustment advice)"), exact=True)).to_be_visible()
    expect(panel.get_by_role("button", name=word("Verifică recomandările","Review suggestions"), exact=True)).to_have_count(0)
    expect(panel.get_by_text(word("Setează ținta pentru toate camerele","Set a target for all rooms"), exact=True)).to_be_visible()
    expect(panel.locator(".loop")).to_have_count(0)
    expect(panel.get_by_text("Bedroom <script>not markup</script>", exact=True).first).to_be_visible()
    assert panel.locator("script").count() == 0
    expect(panel.get_by_role("button", name=word("Simplu","Simple"), exact=True)).to_have_attribute("aria-pressed","true")
    expect(panel.locator(".dashboard-nav button[aria-current=page]")).to_have_text(word("Acasă","Home"))
    panel.locator("button[data-page=help]").click()
    expect(panel.get_by_role("heading",name=word("Ajutor și tutoriale","Help and tutorials"))).to_be_visible()
    panel.get_by_role("searchbox",name=word("Caută în ghid","Search the guide")).fill("zzzz-invalid")
    expect(panel.get_by_text(word("Niciun rezultat.","No results."),exact=True)).to_be_visible()
    panel.get_by_role("searchbox",name=word("Caută în ghid","Search the guide")).fill("COP")
    expect(panel.get_by_text(word("COP, putere și energie","COP, power and energy"),exact=True)).to_be_visible()
    panel.locator("button[data-page=home]").click()
    expect(panel.get_by_role("heading",name=word("Consum și cheltuieli manuale","Manual consumption and expenses"))).to_have_count(0)
    panel.locator("button[data-page=energy]").click()
    expect(panel.locator(".room-tile")).to_have_count(0)
    report=panel.locator("details.journal").filter(has=page.get_by_text(word("Raport săptămânal","Weekly report"),exact=True))
    report.locator("summary").click()
    expect(report.get_by_text("2026-11-23 — 2026-11-29 · Europe/Bucharest",exact=True)).to_be_visible()
    expect(report.get_by_text(word("În toleranță din citirile valide: 75.0% · Acoperire: 50.0%","Within tolerance of valid samples: 75.0% · Coverage: 50.0%"),exact=True)).to_be_visible()
    expect(report.get_by_text(word("Nu este consum exact al săptămânii.","Not exact weekly consumption."),exact=False)).to_be_visible()
    assert page.evaluate("window.requests.find(r=>r.type==='irpat_efficiency/weekly_report').mode")=="heating"
    report.locator("summary").click()
    hybrid=panel.locator("section.card").filter(has=page.get_by_role("heading",name=word("Costuri sistem hibrid","Hybrid system costs"),exact=True))
    hybrid.get_by_text(word("Calculator cost PDC / centrală","Heat pump / boiler cost calculator"),exact=True).click()
    hybrid.get_by_label(word("Monedă comună","Common currency"),exact=True).select_option("RON")
    hybrid.get_by_label(word("Preț electricitate / kWh","Electricity price / kWh"),exact=True).fill("1.2")
    hybrid.get_by_label(word("COP estimat PDC","Assumed heat pump COP"),exact=True).fill("3")
    hybrid.get_by_label(word("Preț combustibil / unitate","Fuel price / unit"),exact=True).fill("3")
    hybrid.get_by_label(word("Unitate combustibil","Fuel unit"),exact=True).select_option("L")
    hybrid.get_by_label(word("Energie combustibil (kWh/unitate)","Fuel energy (kWh/unit)"),exact=True).fill("7.5")
    hybrid.get_by_label(word("Baza energiei și randamentului","Energy and efficiency basis"),exact=True).select_option("HHV")
    hybrid.get_by_label(word("Randament centrală (%)","Boiler efficiency (%)"),exact=True).fill("90")
    hybrid.get_by_label(word("Electricitate auxiliară (kWh electric/kWh termic)","Auxiliary electricity (electric kWh/thermal kWh)"),exact=True).fill("0.01")
    hybrid.get_by_role("button",name=word("Compară costurile","Compare costs"),exact=True).click()
    expect(hybrid.get_by_text("0.400 RON/kWh",exact=True).last).to_be_visible()
    assert page.evaluate("window.requests.find(r=>r.type==='irpat_efficiency/hybrid_cost').fields.fuel_kwh_per_unit")==7.5
    hybrid.get_by_text(word("Calculator cost PDC / centrală","Heat pump / boiler cost calculator"),exact=True).click()
    manual = panel.locator("section.card").filter(has=page.get_by_role("heading",name=word("Consum și cheltuieli manuale","Manual consumption and expenses"),exact=True))
    manual.get_by_text(word("Adaugă o înregistrare","Add record"),exact=True).click()
    manual.get_by_label(word("Sursă de căldură","Heat source"),exact=True).select_option("s")
    manual.get_by_label(word("Tip energie","Energy type"),exact=True).select_option("lpg")
    manual.get_by_label(word("Tip înregistrare","Record type"),exact=True).select_option("purchase")
    manual.get_by_label(word("Cantitate (opțional)","Quantity (optional)"),exact=True).fill("250")
    page.once("dialog",lambda dialog:dialog.dismiss())
    panel.locator("button[data-page=home]").click()
    expect(panel.locator("button[data-page=energy]")).to_have_attribute("aria-current","page")
    expect(manual.get_by_label(word("Cantitate (opțional)","Quantity (optional)"),exact=True)).to_have_value("250")
    page.once("dialog",lambda dialog:dialog.dismiss())
    panel.get_by_role("button",name=word("Actualizează","Refresh"),exact=True).click()
    expect(manual.get_by_label(word("Cantitate (opțional)","Quantity (optional)"),exact=True)).to_have_value("250")
    manual.get_by_label(word("Unitate","Unit"),exact=True).select_option("L")
    manual.get_by_label(word("Cost total (opțional)","Total cost (optional)"),exact=True).fill("400")
    manual.get_by_label(word("Monedă","Currency"),exact=True).select_option("EUR")
    manual.get_by_role("button",name=word("Salvează","Save"),exact=True).click()
    expect(manual.get_by_text("250 L · 400 EUR",exact=True)).to_be_visible()
    manual.get_by_role("button",name=word("Editează","Edit"),exact=True).click()
    manual.get_by_label(word("Cost total (opțional)","Total cost (optional)"),exact=True).fill("410")
    manual.get_by_role("button",name=word("Salvează modificările","Save changes"),exact=True).click()
    expect(manual.get_by_text("250 L · 410 EUR",exact=True)).to_be_visible()
    page.once("dialog",lambda dialog:dialog.accept())
    manual.get_by_role("button",name=word("Șterge","Delete"),exact=True).click()
    expect(manual.get_by_text(word("Nicio înregistrare.","No records."),exact=True)).to_be_visible()
    panel.locator("button[data-page=flows]").click()
    expect(panel.locator(".loop").get_by_text("0.00 l/min", exact=True)).to_be_visible()
    expect(panel.locator(".room-tile")).to_have_count(0)
    # Record a zero in the actual native form; preserve its type in the payload.
    journal = panel.locator("details.journal").filter(has=page.get_by_text(
        word("Înregistrează debitele manual","Record manual flow readings"), exact=True))
    journal.locator("summary").click()
    journal.locator(".flow-fields input").first.fill("0")
    journal.get_by_role("button", name=word("Salvează observația","Save observation"), exact=True).click()
    page.wait_for_function("window.requests.some(r => r.type === 'irpat_efficiency/journal_append')")
    assert page.evaluate("window.requests.find(r=>r.type==='irpat_efficiency/journal_append').readings.c") == 0
    expect(panel.locator(".loop").get_by_text("0.00 l/min", exact=True)).to_be_visible()
    panel.get_by_role("button", name="Expert", exact=True).click()
    panel.locator("button[data-page=analysis]").click()
    smart=panel.locator("details.journal").filter(has=page.get_by_text(word("Jurnal inteligent · rapoarte orare","Intelligence journal · hourly reports"),exact=True))
    smart.locator("summary").first.click()
    expect(smart.get_by_text(word("Crește debitul","Increase flow"),exact=False)).to_be_visible()
    expect(smart.get_by_role("heading",name=word("Sinteză hidraulică și surse","Hydraulics and sources"))).to_be_visible()
    smart.locator("summary").first.click()
    expect(panel.get_by_role("heading", name=word("Istoric degivrări","Defrost history"))).to_be_visible()
    expect(panel.get_by_text(word("Căldură extrasă: 0.300 kWh","Heat extracted: 0.300 kWh"),exact=True)).to_be_visible()
    expect(panel.get_by_text(word("Recuperare tur: 3.0 min","Supply recovery: 3.0 min"),exact=True)).to_be_visible()
    expect(panel.get_by_role("heading", name=word("Istoric regimuri raportate","Reported mode history"))).to_be_visible()
    works=panel.locator("details.journal").filter(has=page.locator("summary").filter(has_text=word("Jurnal intervenții clădire","Building intervention journal")))
    works.locator("summary").click()
    works.get_by_label(word("Denumire lucrare","Work name"),exact=True).fill("Roof retrofit")
    works.get_by_label(word("Tip intervenție","Intervention type"),exact=True).select_option("roof")
    works.get_by_label(word("Începere lucrare","Work started"),exact=True).fill("2026-11-28T08:00")
    works.get_by_label(word("Finalizare lucrare","Work completed"),exact=True).fill("2026-11-28T16:00")
    works.get_by_role("button",name=word("Înregistrează intervenția","Record intervention"),exact=True).click()
    expect(works.locator("summary")).to_contain_text("· 1")
    works.locator("summary").click()
    expect(works.get_by_text("Roof retrofit",exact=True)).to_be_visible()
    assert page.evaluate("window.requests.find(r=>r.type==='irpat_efficiency/intervention_add').fields.kind")=="roof"
    panel.locator("button[data-page=flows]").click()
    profile = panel.locator("details.journal").filter(has=page.locator("summary").filter(has_text="Reference profile"))
    profile.locator("summary").click()
    profile.get_by_role("button", name=word("Compară debitele","Compare flows")).click()
    expect(profile.get_by_text("Δ -1.20 l/min", exact=False)).to_be_visible()
    panel.locator("button[data-page=analysis]").click()
    export = panel.locator("details.journal").filter(has=page.get_by_text(word("Export date","Export data"), exact=True))
    export.locator("summary").click()
    export.get_by_role("button", name=word("Pregătește exportul","Prepare export")).click()
    with page.expect_download() as event:
        export.get_by_role("link", name=word("Descarcă fișierul","Download file")).click()
    downloaded = event.value
    assert downloaded.suggested_filename == "irpat-export.json"
    assert json.loads(Path(downloaded.path()).read_text())["version"] == 1
    panel.get_by_role("button", name=word("Configurează casa","Set up home"), exact=False).click()
    expect(panel.locator(".setup")).to_be_visible()
    panel.get_by_label(word("Nume etaj nou","New floor name")).fill("New floor")
    panel.get_by_role("button", name=word("Adaugă etaj","Add floor"), exact=True).click()
    expect(panel.get_by_text("✓ "+word("Modificare salvată","Change saved"), exact=True)).to_be_visible()
    panel.get_by_role("button", name=word("Continuă →","Continue →"), exact=True).click()
    expect(panel.locator(".setup").get_by_role("heading", name=word("Camere","Rooms"), exact=True)).to_be_visible()
    panel.locator(".setup-nav button").nth(2).click()
    label = word("Temperatură exterioară (opțional)", "Outdoor temperature (optional)")
    picker = panel.locator(".entity-picker").filter(has=page.get_by_role("button", name=word("Caută ID: ", "Search ID: ")+label, exact=True))
    picker.locator(".entity-search-toggle").click()
    search = picker.get_by_role("searchbox")
    search.fill("TEST_OTHER")
    suggestion = picker.locator(".entity-result[data-entity-id=\'sensor.test_other\']")
    expect(suggestion).to_be_visible()
    expect(suggestion.get_by_text("sensor.test_other", exact=True)).to_be_visible()
    expect(picker.locator(".entity-result")).to_have_count(1)
    select = picker.locator("select")
    assert select.locator("option[value=\'sensor.test_other\']").count() == 1
    expect(select).to_have_value("sensor.test_outdoor")
    search.fill("does_not_exist")
    expect(picker.get_by_text(word("Niciun rezultat compatibil", "No compatible matches"), exact=True)).to_be_visible()
    expect(select).to_have_value("sensor.test_outdoor")
    expect(picker.locator(".entity-result")).to_have_count(0)
    search.fill("Other sensor")
    suggestion.click()
    expect(select).to_have_value("sensor.test_other")
    expect(search).not_to_be_visible()
    picker.locator(".entity-search-toggle").click()
    search.fill("sensor.test_other")
    expect(suggestion).to_have_attribute("aria-pressed", "true")
    search.press("Escape")
    expect(select).to_have_value("sensor.test_other")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Setup horizontal overflow"
    panel.get_by_role("button", name=word("Înapoi la dashboard","Back to dashboard"), exact=True).click()
    expect(panel.get_by_role("heading", name="Test installation", exact=True)).to_be_visible()
    # The manifold itself may scroll horizontally, the document must not.
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Page has horizontal overflow"
    assert not errors, errors
    assert set(page.evaluate("window.requests.map(r=>r.type)")) <= {"irpat_efficiency/intervention_add","irpat_efficiency/weekly_report","irpat_efficiency/intelligence",
        "irpat_efficiency/overview", "irpat_efficiency/journal_append", "irpat_efficiency/manual_energy", "irpat_efficiency/room_chart", "irpat_efficiency/hybrid_cost",
        "irpat_efficiency/profile_review", "irpat_efficiency/export_data",
        "irpat_efficiency/configuration", "irpat_efficiency/configuration_action", "history/history_during_period"}
    context.close()
    print(f"PASS: Chromium {language}, {width}px, {'dark' if dark else 'light'}; journal, expert, profile, download")


def capture_documentation(browser):
    """Capture the real panel with fictional measurements (never production data)."""
    entry = deepcopy(FIXTURE)
    entry["name"] = "Demo home"
    entry["topology"]["floors"][0]["name"] = "Ground floor"
    entry["topology"]["zones"][0]["name"] = "Underfloor heating"
    entry["topology"]["manifolds"][0]["name"] = "Main manifold"
    entry["topology"]["rooms"] = []
    entry["topology"]["circuits"] = []
    entry["room_temperatures"] = {}
    entry["topology"]["bindings"] = []
    entry["journal"][0]["flows_lmin"] = {}
    for i, (name, target, temp, flow) in enumerate([
        ("Living room", 22, 22.0, 1.15), ("Bedroom", 21, 20.4, .85),
        ("Bathroom", 23, 23.5, 1.05), ("Kitchen", 22, 22.1, 1.0)
    ], 1):
        rid, cid = f"room{i}", f"loop{i}"
        entry["topology"]["rooms"].append(dict(id=rid, name=name, floor_id="f",
                                               heating_target_c=target, cooling_target_c=25))
        entry["topology"]["circuits"].append(dict(id=cid, name=name, position=i,
                                                  room_id=rid, manifold_id="m"))
        entry["topology"]["bindings"].append(dict(id=f"binding{i}", room_id=rid,
                                                  entity_id=f"sensor.demo_room{i}"))
        status = "within" if abs(temp-target) <= .3 else ("warm" if temp > target else "cold")
        entry["room_temperatures"][rid] = dict(
            readings=[dict(name=f"{name} sensor", temperature_c=temp, age_seconds=20, status="reported")],
            heating=dict(temperature_c=temp, deviation_c=temp-target, status=status,
                         valid_count=1, configured_count=1),
            cooling=dict(temperature_c=temp, deviation_c=temp-25, status="cold",
                         valid_count=1, configured_count=1))
        entry["journal"][0]["flows_lmin"][cid] = flow
    entry["journal"][0]["manifold_total_lmin"] = sum(entry["journal"][0]["flows_lmin"].values())
    entry["profiles"] = []
    context = browser.new_context(viewport={"width": 1100, "height": 800}, color_scheme="dark")
    page = context.new_page()
    page.route("http://irpat.test/**", lambda route: route.fulfill(content_type="text/html",
        body="<html><body style='margin:0;background:#171d26'></body></html>"))
    page.goto("http://irpat.test/")
    page.evaluate("()=>localStorage.setItem('thermelyvo.language','en')")
    page.add_style_tag(content=":root{--primary-text-color:#e8eef5;--primary-background-color:#171d26;--card-background-color:#222b37;--secondary-text-color:#aebdce;--secondary-background-color:#8882;--divider-color:#8886;--primary-color:#299dc6;--text-primary-color:#fff;font-family:Arial,sans-serif}")
    page.add_script_tag(path=str(PANEL))
    page.evaluate(MOCK, {"entry": entry, "language": "en"})
    panel = page.locator("irpat-efficiency-panel")
    expect(panel.get_by_role("heading", name="Demo home", exact=True)).to_be_visible()
    def save(name):
        destination = Path(__file__).resolve().parents[1] / "docs/images"
        destination.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(destination / f"{name}.jpg"), type="jpeg",
                        quality=78, animations="disabled")
    save("dashboard")
    panel.locator("button[data-page=flows]").click()
    save("circuits")
    panel.locator("button[data-page=energy]").click()
    save("energy")
    panel.get_by_role("button", name="Expert", exact=True).click()
    panel.locator("button[data-page=analysis]").click()
    save("expert")
    panel.get_by_role("button", name="Set up home", exact=False).click()
    expect(panel.locator(".setup")).to_be_visible()
    save("setup")
    context.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for args in [("ro", 390, True), ("en", 1440, False)]:
            run_case(browser, *args)
        if os.environ.get("THERMELYVO_CAPTURE") == "1":
            capture_documentation(browser)
        browser.close()
