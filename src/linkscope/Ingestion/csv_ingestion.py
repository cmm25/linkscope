import io 
import csv
import os 
from .get_file_content import IngestionError, file_reader

def inspect_headers(file_path:str|os.PathLike[str])->list[str]:
    reader= csv.reader(io.StringIO(file_reader(file_path)))
    headers = validate_headers(next(reader,None))
    return headers
def validate_headers(headers:list[str]):
    if not headers:
        raise IngestionError("CSV has no headers")
    column_names=set()
    for name in headers:
        if not name.strip():
            raise IngestionError("Empty column name")
        if name != name.strip():
            raise IngestionError(f"Spaces around column name: {name!r}")
        if name not in column_names:
            column_names.add(name)
        else:
            raise IngestionError(f"CSV is invalid due to duplicate column names :{name!r}")
    return headers

def read_csv_records(file_path:str|os.PathLike[str])->list[dict[str,str]]:
    data = file_reader(file_path)
    reader = csv.DictReader(io.StringIO(data, newline=""))
    validate_headers(reader.fieldnames)
    return list(reader)

