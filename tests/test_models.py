import unittest
from src.linkscope.models import EntityType, Measurement
from datetime import datetime, timezone,  timedelta
from dataclasses import FrozenInstanceError

class TestMeasurementModels(unittest.TestCase):
    def test_measurement(self):
        tsval1 = datetime.now(timezone.utc)
        val1 = Measurement(entity_type=EntityType.DEVICE, metric="Ping", entity_id="67",value=34.0, unit="ms", timestamp=tsval1)
        self.assertEqual(val1,
                Measurement(
                timestamp=tsval1,
                entity_type=EntityType.DEVICE,
                metric="Ping",
                value=34.0,
                unit="ms",
                entity_id ="67"
            ),
        )
        tsval2= datetime(2026,12,23,17,11,14, tzinfo = timezone.utc)
        val2= Measurement(entity_type=EntityType.DEVICE, metric="Ping", entity_id="67",value=34.0, unit="ms", timestamp=tsval2)
        
        tsval3=datetime(2026, 12, 23, 11, 53, 34, tzinfo=timezone.utc)
        val3 =Measurement(timestamp=tsval3, entity_type= EntityType.LINK, metric="Uptime",entity_id="90", value=60.8 ,unit="s")

        self.assertEqual(val3,
            Measurement(timestamp=tsval3, entity_type= EntityType.LINK, metric="Uptime", value=60.8, unit="s",entity_id="90"))
        self.assertNotEqual(val1,val2)

    def test_rejects_bad_value(self):
        ts = datetime(2026, 12, 23, 17, 0, 0, tzinfo=timezone.utc)
        with self.assertRaises(TypeError):
            Measurement(
                timestamp=ts,
                entity_type=EntityType.DEVICE,
                entity_id="dev-67",
                metric="Ping",
                value="not-a-float",
                unit="ms",
            )
    
    def test_rejects_frozen_mutation(self):
        ts = datetime(2026, 12, 23, 17, 0, 0, tzinfo=timezone.utc)
        m = Measurement(
            timestamp=ts,
            entity_type=EntityType.DEVICE,
            entity_id="dev-67",
            metric="Ping",
            value=34.0,
            unit="ms",
        )
        with self.assertRaises(FrozenInstanceError):
            m.value = 50.0 
    
    def test_converts_timezone_to_utc(self):
        eat = timezone(timedelta(hours=3))
        local_ts = datetime(2026, 12, 23, 20, 0, 0, tzinfo=eat)
        m = Measurement(timestamp=local_ts, entity_type=EntityType.DEVICE, entity_id="67", metric="Ping", value=34.0, unit="ms")
        self.assertEqual(m.timestamp, datetime(2026, 12, 23, 17, 0, 0, tzinfo=timezone.utc))
    
    def test_rejects_bad_entity_type(self):
        ts = datetime(2026, 12, 23, 17, 0, 0, tzinfo=timezone.utc)
        with self.assertRaises(TypeError):
            Measurement(timestamp=ts, entity_type="device", entity_id="67", metric="Ping", value=34.0, unit="ms")
    
    def test_rejects_naive_timestamp(self):
        naive_ts = datetime(2026, 12, 23, 17, 0, 0)
        with self.assertRaises(ValueError):
            Measurement(timestamp=naive_ts, entity_type=EntityType.DEVICE, entity_id="67", metric="Ping", value=34.0, unit="ms")

    def test_rejects_non_finite_values(self):
        time = datetime(2025,12,11,10,46,8,tzinfo=timezone.utc)
        values = [float("nan"), float("inf"), float("-inf")]
        for bad_val in values:
            with self.subTest(value= bad_val):
                with self.assertRaises(ValueError):
                    Measurement(timestamp=time, entity_type=EntityType.DEVICE, entity_id="67", metric="Ping", value=bad_val, unit="ms")

    def test_rejects_boolean_values(self):
        time = datetime(2025,12,11,10,46,8,tzinfo=timezone.utc)
        values= [True, False]

        for bad_val in values:
            with self.subTest(value = bad_val):
                with self.assertRaises(TypeError):
                    Measurement(timestamp=time, entity_type=EntityType.DEVICE, entity_id="67", metric="Ping", value=bad_val, unit="ms")
                    
    def test_string_normalization(self):
        time = datetime(2025,12,11,10,46,8,tzinfo=timezone.utc)
        val = Measurement(timestamp=time, entity_type=EntityType.DEVICE, entity_id=" 67", metric=" Ping ", value=34, unit=" ms ")

        self.assertEqual(val,
        Measurement(timestamp=time, entity_type=EntityType.DEVICE, entity_id="67", metric="Ping", value=34, unit="ms"))

