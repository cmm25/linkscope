import unittest
import os
import tempfile
from src.linkscope.ingestion.get_file_content import file_reader, IngestionError

class TestGetFileContent(unittest.TestCase):
    def test_file_content_valid(self):
        file_content = file_reader("./tests/fixtures/samples.csv")
        expected = (
                    "timestamp,entity_id,entity_type,metric,value,unit\n"
                    "2026-12-28T10:00:00Z,router-01,DEVICE,latency,20.5,ms\n"
                    "2026-12-28T10:01:00Z,router-01,DEVICE,latency,22.1,ms\n"
                    "2026-12-28T10:02:00Z,link-01,LINK,packet_loss,0.5,percent\n"
                    "2026-12-28T10:03:00Z,router-02,DEVICE,latency,18.7,ms\n"
                    "2026-12-28T10:04:00Z,link-01,LINK,bandwidth,950.0,Mbps"
                )
        self.assertEqual(file_content.splitlines(), expected.splitlines())

    def test_non_existent_file(self):
        link = "./tests/fixtures/samplez.csv"
        with self.assertRaises(IngestionError):
            file_reader(link)
    def test_directory_error(self):
        link = "./tests"

        with self.assertRaises(IngestionError):
            file_reader(link)

    def test_non_csv(self):
        file_path = "./tests/fixtures/test.txt"
        with self.assertRaises(IngestionError) as caught:
            file_reader(file_path)
        self.assertEqual(str(caught.exception), f"Only CSV files supported: {file_path}")

    def test_invalid_encoding(self):
        file_path = "./tests/fixtures/invalid.csv"
        with self.assertRaises(IngestionError) as caught:
            file_reader(file_path)
        
        self.assertEqual(str(caught.exception), f"File is not valid UTF-8: {file_path}")

    def test_caps_csv(self):
        file_content = file_reader("./tests/fixtures/valid.CSV")
        expected = (
                            "timestamp,entity_id,entity_type,metric,value,unit\n"
                            "2026-12-28T11:00:00Z,router-03,DEVICE,latency,15.2,ms\n"
                            "2026-12-28T11:01:00Z,link-02,LINK,packet_loss,0.1,percent\n"
                            "2026-12-28T11:02:00Z,link-02,LINK,bandwidth,870.5,Mbps"
                        )
        self.assertEqual(file_content.splitlines(), expected.splitlines())

    