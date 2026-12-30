import os 

class IngestionError(Exception):
    """A file could not be ingested."""
def file_reader(file_path: str | os.PathLike[str]) -> str:
    if not os.path.exists(file_path):
        raise IngestionError (f"This path does not exist : {file_path}")
    if not os.path.isfile(file_path):
        raise IngestionError(f"This path is not a fileso so : {file_path}")
    ext = os.path.splitext(file_path)[1]
    if ext.lower() !=".csv":
        raise IngestionError(f"Only CSV files supported: {file_path}")
    try:
        with open(file_path, "r", encoding = "utf-8", newline="") as f:
            file_content = f.read()
            return file_content

    except OSError as e:
        raise IngestionError(f"Could not read {file_path}: {e}") from e
    except UnicodeDecodeError as e:
        raise IngestionError(f"File is not valid UTF-8: {file_path}") from e 