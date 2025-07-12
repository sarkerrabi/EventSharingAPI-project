import os
from uuid import uuid4
from fastapi import APIRouter, File, UploadFile, HTTPException
from google.cloud import storage

router = APIRouter(tags=["media"])

# Set environment variable or use GCP default credentials
GCS_BUCKET_NAME = "event-app-files"  # Replace with your GCS bucket
GCS_BASE_URL = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}"

# Make sure you've set GOOGLE_APPLICATION_CREDENTIALS env variable pointing to your service account key

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    filename = f"{uuid4().hex}_{file.filename}"
    try:
        # Read file content
        contents = await file.read()

        # Initialize GCP client
        client = storage.Client()
        bucket = client.bucket(GCS_BUCKET_NAME)
        blob = bucket.blob(filename)

        # Upload file to GCS
        blob.upload_from_string(contents, content_type=file.content_type)

        # Make it public (optional but useful if not using signed URLs)
        blob.make_public()

        return {
            "status": "success",
            "message": "Image uploaded successfully",
            "data": {"url": blob.public_url}
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
