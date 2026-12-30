import unittest
import os 
import tempfile

from src.linkscope.ingestion.get_file_content import IngestionError
from src.linkscope.ingestion.csv_ingestion import inspect_headers, read_csv_records


class TestCSVIngestion(unittest.TestCase):
    def test_valid_headers_returned(self):
        headers = inspect_headers("./tests/fixtures/valid.CSV")
        expected = ["timestamp","entity_id","entity_type","metric","value","unit"]
        self.assertEqual(headers, expected)

    def test_different_headers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "custom.csv")
            expected = ["TIME","AREA","DEVICE","SUPPLIER"]
            with open(path,"w", encoding="utf-8") as f:
                f.write("TIME,AREA,DEVICE,SUPPLIER\n")
            headers= inspect_headers(path)
            self.assertEqual(headers,expected)
    def test_reordered_headers_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.csv")
            with open(path,"w", encoding = "utf-8") as f:
                f.write("entity_id,timestamp,metric\n")
            expected = ["entity_id","timestamp","metric"]
            headers = inspect_headers(path)
            self.assertEqual(headers, expected)

    def test_duplicate_headers_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder,"duplicate.csv")
            duplicate = "metric"
            with open(path, "w", encoding="utf-8") as f:
                f.write("metric,value,entity_id,timestamp,metric\n")
            with self.assertRaises(IngestionError) as caught:
                inspect_headers(path)
            self.assertEqual(str(caught.exception), f"CSV is invalid due to duplicate column names :{duplicate!r}")

    def test_whitespace_only_header_rejected(self):
        """
        This tests works for both empty and whitespaced headers like below
        """
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "empty.csv")
            with open(path, "w", encoding ="utf-8") as f:
                f.write("metric, ,value,entity_id\n")
            
            with self.assertRaises(IngestionError) as caught:
                inspect_headers(path)
            
            self.assertEqual(str(caught.exception),"Empty column name")
    
    def test_trailing_whitespace_header(self):
        """
        This test works for both leading and trailing spaces.
        Below is trailing
        """
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder,"spaced.csv")
            name = "metric "

            with open(path, "w", encoding="utf-8") as f:
                f.write("value,entity_id,timestamp,metric \n")
            with self.assertRaises(IngestionError) as caught:
                inspect_headers(path)
            self.assertEqual(str(caught.exception),f"Spaces around column name: {name!r}")

    def test_empty_csv(self):
        # no headers means csv is empty in this case.
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "empty.csv")
            with open(path,"w",encoding="utf-8"):
                pass
            with self.assertRaises(IngestionError) as caught:
                inspect_headers(path)
            
            self.assertEqual(str(caught.exception), "CSV has no headers")

    def test_leading_space_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder,"test.csv")
            leading = " metric"
            with open(path, "w", encoding="utf-8") as f:
                f.write(" metric,value,entity_id,timestamp,metric\n")
            with self.assertRaises(IngestionError) as caught:
                    inspect_headers(path)
            self.assertEqual(str(caught.exception),f"Spaces around column name: {leading!r}")

    def test_only_commas_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "empty.csv")
            with open(path, "w", encoding ="utf-8") as f:
                f.write(",,,\n")
            
            with self.assertRaises(IngestionError) as caught:
                inspect_headers(path)
            self.assertEqual(str(caught.exception),"Empty column name")

    def test_extra_columns_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "extra.csv")
            expected = ["timestamp","entity_id","entity_type","metric","value","unit","location","damage"]
            with open(path, "w",encoding="utf-8") as f:
                f.write("timestamp,entity_id,entity_type,metric,value,unit,location,damage\n")
            headers = inspect_headers(path)
        self.assertEqual(headers, expected)
    
    def test_only_csv_headers_returned(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.csv")
            expected=[]
            with open (path, "w", encoding="utf-8") as f:
                f.write("timestamp,entity_id,entity_type,metric\n")
            data = read_csv_records(path)
            self.assertEqual(data, expected)
    def test_valid_csv_records_returned(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.csv")
            data = (
                    "timestamp,entity_id,entity_type,metric,value,unit\n"
                    "2026-12-28T10:00:00Z,router-01,DEVICE,latency,20.5,ms\n"
            )
            expected = [
                    {
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "router-01",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": "ms",
                    }
                ]
            with open (path, "w", encoding = "utf-8") as f:
                f.write(data)
            content = read_csv_records(path)

            self.assertEqual(content,expected)

    def test_csv_records_missing_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.csv")
            data = (
                    "timestamp,entity_id,entity_type,metric,value,unit\n"
                    "2026-12-28T10:00:00Z,,DEVICE,latency,20.5\n"
                )
            expected = [
                    {
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": None,
                    }
                ]
            with open(path, "w", encoding="utf-8") as f:
                    f.write(data)

            content = read_csv_records(path)

            self.assertEqual(content, expected)

    def test_csv_extra_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.csv")
            data = (
                    "timestamp,entity_id,entity_type,metric,value,unit\n"
                    "2026-12-28T10:00:00Z,router-99,DEVICE,latency,20.5,ms,Nairobi,Damaged\n"
                )
            expected = [
                    {
                        "timestamp": "2026-12-28T10:00:00Z",
                        "entity_id": "router-99",
                        "entity_type": "DEVICE",
                        "metric": "latency",
                        "value": "20.5",
                        "unit": "ms",
                        None:["Nairobi","Damaged"]
                    }
                ]
            with open(path, "w", encoding="utf-8") as f:
                    f.write(data)
            content = read_csv_records(path)

            self.assertEqual(content, expected)
