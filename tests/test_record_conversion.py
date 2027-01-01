import unittest
import copy
from datetime import datetime, timezone
from src.linkscope.ingestion.record_processes import convert_record, process_records, IngestionIssue
from src.linkscope.models import EntityType, Measurement

class TestRecordConversion(unittest.TestCase):
    def test_record_conversion(self):
        sample =   {
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "router-99",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": "ms",
        }
        expected = Measurement(
                timestamp=datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc),
                entity_id="router-99",
                entity_type=EntityType.DEVICE,
                metric="latency",
                value=20.5,
                unit="ms",
            )
        actual = convert_record(sample)

        self.assertEqual(actual, expected)
    def test_invalid_timestamp(self):
        sample = {
            "timestamp": "not-a-date",   
            "entity_id": "router-99",
            "entity_type": "DEVICE",
            "metric": "latency",
            "value": "20.5",
            "unit": "ms",
        }

        with self.assertRaises(ValueError):
            convert_record(sample)
    def test_invalid_value(self):
        sample = {
            "timestamp": "2026-12-28T10:00:00Z",   
            "entity_id": "router-99",
            "entity_type": "DEVICE",
            "metric": "latency",
            "value": "twenty",
            "unit": "ms",
        }

        with self.assertRaises(ValueError):
            convert_record(sample)

    def test_invalid_entity_type(self):
        sample = {
            "timestamp": "2026-12-28T10:00:00Z",   
            "entity_id": "router-99",
            "entity_type": "VEHICLE",
            "metric": "latency",
            "value": "20.5",
            "unit": "ms",
        }

        with self.assertRaises(KeyError):
            convert_record(sample)
    def test_empty_entity_id(self):
        sample = {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "",   
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "20.5",
                "unit": "ms",
            }

        with self.assertRaises(ValueError):
            convert_record(sample)

    def test_valid_records(self):
        data = [{
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "router-01",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": "ms",
                    },
                    {
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "router-99",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": "ms",
                    }
                    ]
        expected = ([Measurement(
            timestamp=datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc),
                entity_id="router-01",
                entity_type=EntityType.DEVICE,
                metric="latency",
                value=20.5,
                unit="ms",)
                ,Measurement(
                timestamp=datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc),
                entity_id="router-99",
                entity_type=EntityType.DEVICE,
                metric="latency",
                value=20.5,
                unit="ms",
            )],[])
        values= process_records(data)

        self.assertEqual(values, expected)
    def test_all_invalid_records(self):
        data = [
                {"timestamp": "not-a-date", "entity_id": "router-01", "entity_type": "DEVICE", "metric": "latency", "value": "20.5", "unit": "ms"},
                {"timestamp": "2026-12-28T10:00:00Z", "entity_id": "router-02", "entity_type": "DEVICE", "metric": "latency", "value": "twenty", "unit": "ms"},
                {"timestamp": "2026-12-28T10:00:00Z", "entity_id": "router-03", "entity_type": "VEHICLE", "metric": "latency", "value": "20.5", "unit": "ms"},
                {"timestamp": "2026-12-28T10:00:00Z", "entity_id": "   ", "entity_type": "DEVICE", "metric": "latency", "value": "20.5", "unit": "ms"},
            ]
        expected =([],[
                        IngestionIssue(record_number=1, message="Invalid isoformat string: 'not-a-date'"),
                        IngestionIssue(record_number=2, message="could not convert string to float: 'twenty'"),
                        IngestionIssue(record_number=3, message="'VEHICLE'"),
                        IngestionIssue(record_number=4, message="unit, metric and entity_id must be non-empty strings")
                    ])
        values = process_records(data)
        self.assertEqual(values, expected)
    def test_mixed_valid_and_invalid_records(self):
        data = [
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": " router-01 ",
                "entity_type": "DEVICE",
                "metric": " latency ",
                "value": "20.5",
                "unit": " ms ",
            },
            {
                "timestamp": "bad-timestamp",
                "entity_id": "router-02",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "15.0",
                "unit": "ms",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "link-01",
                "entity_type": "LINK",
                "metric": "packet_loss",
                "value": "0",
                "unit": "%",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-04",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "NaN",
                "unit": "ms",
            },
        ]
        measurements, issues = process_records(data)

        expected_measurements = [
            Measurement(
                timestamp=datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc),
                entity_type=EntityType.DEVICE,
                entity_id="router-01",
                metric="latency",
                value=20.5,
                unit="ms",
            ),
            Measurement(
                timestamp=datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc),
                entity_type=EntityType.LINK,
                entity_id="link-01",
                metric="packet_loss",
                value=0.0,
                unit="%",
            ),
        ]
        self.assertEqual(measurements, expected_measurements)
        self.assertEqual([issue.record_number for issue in issues], [2, 4])

    def test_multiple_invalid_records_with_record_numbers(self):
        data = [
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-01",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "10",
                "unit": "ms",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "11",
                "unit": "ms",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-03",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "inf",
                "unit": "ms",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-04",
                "entity_type": "LINK",
                "metric": "throughput",
                "value": "500",
                "unit": "Mbps",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-05",
                "entity_type": "SWITCH",
                "metric": "throughput",
                "value": "abc",
                "unit": "Mbps",
            },
        ]
        measurements, issues = process_records(data)

        self.assertEqual(len(measurements), 2)
        self.assertEqual([issue.record_number for issue in issues], [2, 3, 5])
        self.assertIn("non-empty", issues[0].message)
        self.assertIn("finite", issues[1].message)
        self.assertIn("SWITCH", issues[2].message)

    def test_processing_continues_after_rejected_record(self):
        data = [
            {
                "timestamp": "not-a-date",
                "entity_id": "router-bad",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "20.5",
                "unit": "ms",
            },
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-after",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "42.0",
                "unit": "ms",
            },
        ]
        measurements, issues = process_records(data)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].record_number, 1)
        self.assertEqual(len(measurements), 1)
        self.assertEqual(measurements[0].entity_id, "router-after")

    def test_process_records_does_not_mutate_input(self):
        data = [
            {
                "timestamp": "2026-12-28T10:00:00Z",
                "entity_id": "router-01",
                "entity_type": "DEVICE",
                "metric": "latency",
                "value": "20.5",
                "unit": "ms",
            }
        ]
        original = copy.deepcopy(data)

        process_records(data)

        self.assertEqual(data, original)