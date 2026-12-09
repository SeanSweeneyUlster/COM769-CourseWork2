from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.database.connection import SessionLocal
from backend.app.database.models import Video
import os
import uuid
from dotenv import load_dotenv
from fastapi import UploadFile, File, Form, HTTPException
from azure.storage.blob import BlobServiceClient, ContentSettings
from backend.app.database.models import Video
from backend.app.database.connection import SessionLocal
from datetime import datetime, timedelta, timezone
from azure.storage.blob import generate_blob_sas, BlobSasPermissions

app = FastAPI(
    title="Video Sharing Platform",
    description="A scalable cloud-native video sharing application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Welcome to the Video Sharing Platform!"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/videos")
def get_videos():
    db = SessionLocal()

    try:
        videos = db.query(Video).order_by(
            Video.upload_date.desc()
        ).all()

        return [
            {
                "video_id": video.video_id,
                "user_id": video.user_id,
                "caption": video.caption,
                "blob_name": video.blob_name,
                "upload_date": video.upload_date
            }
            for video in videos
        ]

    finally:
        db.close()

load_dotenv()

@app.post("/videos/upload")
def upload_video(
    file: UploadFile = File(...),
    user_id: int = Form(...),
    caption: str = Form(None)
):
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a video file."
        )

    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    container_name = os.getenv("AZURE_STORAGE_CONTAINER")

    if not connection_string or not container_name:
        raise HTTPException(
            status_code=500,
            detail="Storage configuration is missing."
        )

    # Generate a unique filename
    extension = os.path.splitext(file.filename or "")[1]
    blob_name = f"{uuid.uuid4()}{extension}"

    # Upload video to Azure Blob Storage
    blob_service = BlobServiceClient.from_connection_string(
        connection_string
    )

    blob_client = blob_service.get_blob_client(
        container=container_name,
        blob=blob_name
    )

    blob_client.upload_blob(
        file.file,
        content_settings=ContentSettings(
            content_type=file.content_type
        )
    )

    # Save video metadata in SQL Server
    db = SessionLocal()

    try:
        video = Video(
            user_id=user_id,
            caption=caption,
            blob_name=blob_name
        )

        db.add(video)
        db.commit()
        db.refresh(video)

        return {
            "message": "Video uploaded successfully",
            "video_id": video.video_id,
            "blob_name": video.blob_name,
            "caption": video.caption
        }

    except Exception as e:
        db.rollback()
        print("DATABASE ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Could not save video metadata."
    )

    finally:
        db.close()
        file.file.close()

@app.get("/videos/{video_id}/play")
def play_video(video_id: int):
    db = SessionLocal()

    try:
        video = db.query(Video).filter(
            Video.video_id == video_id
        ).first()

        if not video:
            raise HTTPException(
                status_code=404,
                detail="Video not found."
            )

        connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        container_name = os.getenv("AZURE_STORAGE_CONTAINER")

        blob_service = BlobServiceClient.from_connection_string(
            connection_string
        )

        account_name = blob_service.account_name
        account_key = next(
            part.split("=", 1)[1]
            for part in connection_string.split(";")
            if part.startswith("AccountKey=")
        )

        sas_token = generate_blob_sas(
            account_name=account_name,
            container_name=container_name,
            blob_name=video.blob_name,
            account_key=account_key,
            permission=BlobSasPermissions(read=True),
            expiry=datetime.now(timezone.utc) + timedelta(hours=1)
        )

        blob_url = (
            f"https://{account_name}.blob.core.windows.net/"
            f"{container_name}/{video.blob_name}?{sas_token}"
        )

        return {"video_url": blob_url}

    finally:
        db.close()