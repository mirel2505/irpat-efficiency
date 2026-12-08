import unittest
import json
from custom_components.irpat_efficiency.configuration_backup import export,prepare
from custom_components.irpat_efficiency.topology import add_item,empty_topology

class BackupTests(unittest.TestCase):
    def setUp(self):
        t,f=add_item(empty_topology(),"floors","Ground")
        t,r=add_item(t,"rooms","Room",floor_id=f,area_m2=20,heating_target_c=22)
        t,b=add_item(t,"bindings","Sensor",room_id=r,entity_id="sensor.room")
        self.t=t
        self.content=export(t,"entry",None)
    def prepare(self,t=None,content=None,entry="entry",generation=None,revision="revision"):
        return prepare(self.t if t is None else t,self.content if content is None else content,entry,generation,revision)
    def test_roundtrip(self):
        result,review=self.prepare()
        self.assertEqual(result,self.t)
        self.assertEqual(review["count"],0)
    def test_restore_and_token(self):
        changed=json.loads(self.content)["topology"]
        changed["rooms"][0]["heating_target_c"]=21
        changed["bindings"][0]["offset_c"]=.5
        result,review=self.prepare(changed)
        self.assertEqual(result,self.t)
        self.assertEqual(review["count"],2)
        self.assertNotEqual(review["token"],self.prepare(changed,revision="other")[1]["token"])
        self.assertEqual(changed["rooms"][0]["heating_target_c"],21)
    def test_reject_other_identity_or_generation(self):
        for args in ({"entry":"other"},{"generation":"new"}):
            with self.assertRaises(ValueError):
                self.prepare(**args)
        doc=json.loads(self.content)
        doc["topology"]["bindings"][0]["entity_id"]="sensor.other"
        with self.assertRaises(ValueError):
            self.prepare(content=json.dumps(doc))
    def test_reject_invalid_and_missing(self):
        for key,value in (("heating_target_c",100),("comfort_tolerance_c",True),("condensation_margin_c",1),("area_m2",-1)):
            doc=json.loads(self.content)
            doc["topology"]["rooms"][0][key]=value
            with self.assertRaises(ValueError):
                self.prepare(content=json.dumps(doc))
        with self.assertRaises(ValueError):
            self.prepare(content='{"format":1,"format":2}')

    def test_restore_room_physics(self):
        from custom_components.irpat_efficiency.room_physics import configure_room
        rid=self.t["rooms"][0]["id"]
        t=configure_room(self.t,rid,{"screed_cm":6.2,"heated_floor_m2":20})
        result,review=self.prepare(t)
        self.assertEqual(result,self.t)
        self.assertEqual(review["count"],1)
        result,_=self.prepare(content=export(t,"entry",None))
        self.assertEqual(result,t)
