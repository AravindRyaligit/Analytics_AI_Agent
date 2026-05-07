from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil
from services.dataset import DatasetManager, UPLOAD_DIR

router = APIRouter()

@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        metadata = DatasetManager.load_csv(file_path, file.filename)
        return {"message": "File uploaded successfully", "metadata": metadata}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dataset/{dataset_id}")
async def get_dataset_info(dataset_id: str):
    metadata = DatasetManager.get_metadata(dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return metadata
