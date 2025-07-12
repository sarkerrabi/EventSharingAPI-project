from uuid import uuid4
from fastapi import APIRouter, File, UploadFile, HTTPException
from google.cloud import storage

router = APIRouter(tags=["media"])

GCS_BUCKET_NAME = "event-app-files"
GCS_BASE_URL = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}"

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    filename = f"{uuid4().hex}_{file.filename}"
    try:
        contents = await file.read()

        client = storage.Client()
        bucket = client.bucket(GCS_BUCKET_NAME)
        blob = bucket.blob(filename)

        blob.upload_from_string(contents, content_type=file.content_type)

        file_url = f"{GCS_BASE_URL}/{filename}"

        return {
            "status": "success",
            "message": "Image uploaded successfully",
            "data": {"url": file_url}
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
