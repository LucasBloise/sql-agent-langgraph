import pathlib
from typing import Optional
import requests
from langchain_community.utilities import SQLDatabase

from agent.configuration import DB_URL, DB_LOCAL_PATH, DB_URI


def download_database(
    url: str = DB_URL,
    local_path: str = DB_LOCAL_PATH,
    force_download: bool = False,
) -> pathlib.Path:
    """Download the database file if it doesn't exist.
    
    Args:
        url: URL to download the database from
        local_path: Local path to save the database
        force_download: If True, download even if file exists
        
    Returns:
        Path object pointing to the downloaded file
    """
    path = pathlib.Path(local_path)
    
    if path.exists() and not force_download:
        print(f"{path} already exists, skipping download.")
        return path
    
    print(f"Downloading database from {url}...")
    response = requests.get(url)
    
    if response.status_code == 200:
        path.write_bytes(response.content)
        print(f"File downloaded and saved as {path}")
        return path
    else:
        raise RuntimeError(
            f"Failed to download the file. Status code: {response.status_code}"
        )


def initialize_database(uri: str = DB_URI) -> SQLDatabase:
    """Initialize the SQL database connection.
    
    Args:
        uri: Database URI
        
    Returns:
        Initialized SQLDatabase instance
    """
    db = SQLDatabase.from_uri(uri)
    return db


def setup_database() -> SQLDatabase:
    """Download database if needed and initialize connection.
    
    Returns:
        Initialized SQLDatabase instance
    """
    download_database()
    db = initialize_database()
    
    # Print database info
    print(f"Dialect: {db.dialect}")
    print(f"Available tables: {db.get_usable_table_names()}")
    print(f'Sample output: {db.run("SELECT * FROM Artist LIMIT 5;")}')
    
    return db
