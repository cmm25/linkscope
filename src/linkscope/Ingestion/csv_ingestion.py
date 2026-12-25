import io 
import csv
import os 
from get_file_content import IngestionError, file_reader

def inspect_headers(file_path:str|os.PathLike[str])->list[str]:
    content= csv.reader(io.StringIO(file_reader(file_path)))
    headers = next(content,None)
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
    

