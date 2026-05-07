import os
import pandas as pd
import uuid

# In-memory storage for datasets (for local-only quick prototyping)
# In a robust app, this could be a SQLite DB tracking file paths or similar.
# For now, we store dataframes and metadata in a dictionary.
DATASETS = {}

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class DatasetManager:
    @staticmethod
    def load_csv(file_path: str, original_filename: str) -> dict:
        """
        Loads a CSV file, extracts metadata, and stores it.
        """
        try:
            df = pd.read_csv(file_path)
            dataset_id = str(uuid.uuid4())
            
            # Extract metadata
            columns = df.columns.tolist()
            dtypes = df.dtypes.astype(str).to_dict()
            shape = df.shape
            
            # Calculate missing values
            missing_values = df.isnull().sum().to_dict()
            
            metadata = {
                "id": dataset_id,
                "filename": original_filename,
                "columns": columns,
                "dtypes": dtypes,
                "rows": shape[0],
                "cols": shape[1],
                "missing_values": missing_values
            }
            
            DATASETS[dataset_id] = {
                "df": df,
                "metadata": metadata,
                "file_path": file_path
            }
            
            return metadata
        except Exception as e:
            raise Exception(f"Failed to load CSV: {str(e)}")

    @staticmethod
    def get_metadata(dataset_id: str) -> dict:
        if dataset_id not in DATASETS:
            return None
        return DATASETS[dataset_id]["metadata"]

    @staticmethod
    def get_dataframe(dataset_id: str) -> pd.DataFrame:
        if dataset_id not in DATASETS:
            return None
        return DATASETS[dataset_id]["df"]
