// Run actual panel class with a minimal DOM stub. Not a browser rendering test.
import { readFileSync } from "node:fs";
function runPanelTests(source) {
  const registry=new Map();
  class Element { attachShadow(){} }
  const panel=new Function("HTMLElement","customElements",source+"\nreturn IrpatEfficiencyPanel;")(Element,{get:k=>registry.get(k),define:(k,v)=>registry.set(k,v)});
  const instance=new panel();
  const equal=(actual,expected,label)=>{if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error(label+": "+JSON.stringify(actual));return label;};
  const mid={id:"m"},cid={id:"c"},old="2026-11-26T12:00:00Z",latest="2026-11-27T12:00:00Z";
  const entry={journal:[{manifold_id:"m",timestamp:latest,flows_lmin:{c:0}},
      {manifold_id:"m",timestamp:old,flows_lmin:{c:1.4}},
      {manifold_id:"other",timestamp:"2026-11-27T13:00:00Z",flows_lmin:{c:8}}]};
  const checks=[
    equal(instance.viewMode,"simple","default simple interface"),
    equal(instance.dashboardPage,"home","default home dashboard section"),
    equal(instance.recordedFlow(entry,mid,cid),{value:0,timestamp:latest},"zero flow is valid; sort and isolate manifold"),
    equal(instance.recordedFlow(entry,mid,{id:"unknown"}),{value:null,timestamp:latest},"missing flow is not zero"),
    equal(instance.recordedFlow({journal:[]},mid,cid),{value:null,timestamp:null},"empty journal"),
  ];
  entry.journal[0].flows_lmin={};
  checks.push(equal(instance.recordedFlow(entry,mid,cid),{value:null,timestamp:latest},"no mixing between observations"));
  entry.journal[0].flows_lmin={c:-1};
  checks.push(equal(instance.recordedFlow(entry,mid,cid),{value:null,timestamp:latest},"negative value excluded"));
  entry.journal[0].timestamp="invalid";
  checks.push(equal(instance.recordedFlow(entry,mid,cid),{value:1.4,timestamp:old},"invalid timestamp excluded"));
  const circuits=[{id:"a"},{id:"b"}];
  checks.push(equal(instance.flowSummary(circuits,{a:"1.2",b:"0"}),{count:2,total:1.2,complete:true},"complete sum includes closed loop"));
  checks.push(equal(instance.flowSummary(circuits,{a:"1.2",b:""}),{count:1,total:1.2,complete:false},"partial sum is not total"));
  checks.push(equal(instance.journalFlowValue({state:"25",attributes:{unit_of_measurement:"L/min"}}),1.5,"source flow conversion"));
  checks.push(equal(instance.journalFlowValue({state:"unavailable",attributes:{unit_of_measurement:"m³/h"}}),null,"unavailable flow is not zero"));
  const days=instance.dailyEnergyRows([
    {date:"2026-11-28",electric_kwh:0,coverage:1,status:"complete"},
    {date:"2026-11-29",electric_kwh:null,coverage:0,status:"insufficient_data"},
    {date:"2026-11-30",electric_kwh:9.5,coverage:.6,status:"partial"},
    {date:"2026-11-27",electric_kwh:20,coverage:1,status:"shared_meter"},
    {date:"bad",electric_kwh:1,coverage:1}
  ]);
  checks.push(equal(days.map(d=>d.value),[0,null,9.5,null],"daily chart distinguishes zero, missing, partial and shared"));
  checks.push(equal(days.map(d=>d.complete),[true,false,false,false],"daily chart retains coverage status"));
  const records=instance.recorderPoints([{s:"71.6",lu:10,a:{unit_of_measurement:"°F"}},{s:"unknown",lu:20,a:{unit_of_measurement:"°C"}},{s:"22",lu:30,a:{}},{s:"20",lu:5,a:{unit_of_measurement:"°C"}}],"sensor.room",10,40);
  checks.push(equal(records.length,1,"Recorder excludes invalid, out-of-range and unknown-unit states"));
  checks.push(equal(Math.round(records[0][1]*10)/10,22,"Recorder uses historical unit conversion"));
  checks.push(equal(instance.recorderPoints([{s:"heat",lu:12,a:{current_temperature:21,temperature_unit:"°C"}}],"climate.room",10,40),[[12,21]],"Recorder thermostat actual temperature"));
  const diagnosticTexts=[];
  instance.node=(tag,text)=>({tag,text});
  instance.panelLanguage="ro";
  instance.qualityAndAdaptiveDetails({append:v=>diagnosticTexts.push(v.text)},
    {sensor_quality:{r:{flags:["isolated_spike"]}},advice_basis:"adaptive_relative",weather_diagnostics:{daily_difference_c:4.1}},
    new Map([["r","Living"]]));
  checks.push(equal(diagnosticTexts.some(v=>v.includes("Living")&&v.includes("3°C")),true,"quality diagnostic visible"));
  checks.push(equal(diagnosticTexts.some(v=>v.includes("Fără calcul de debit")),true,"adaptive advice is not quantitative"));
  const responseTexts=[];
  instance.thermalResponseDetails({append:v=>responseTexts.push(v.text)},
    {sources:[],room_responses:[{room:"Living",regime:"observed_heating",median_rate_c_h:.15,windows:2,status:"collecting"}],sensor_cadence:[]});
  checks.push(equal(responseTexts.some(v=>v.includes("Living")&&v.includes("0.15 °C/h")&&v.includes("Date în colectare")),true,"observed response is explicitly collecting"));
  return checks;
}
const source=readFileSync(new URL("../custom_components/irpat_efficiency/frontend/panel.js",import.meta.url),"utf8");
for(const result of runPanelTests(source))console.log("PASS: "+result);
