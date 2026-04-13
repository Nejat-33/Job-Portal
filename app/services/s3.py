from fastapi import UploadFile
import aioboto3
from app.core.config import setting



async def upload_resume_to_s3(file: UploadFile, user_id: int):
    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=setting.AWS_ACCESS_KEY,
        aws_secret_access_key=setting.AWS_SECRET_KEY
    ) as s3:
        file_path = f"resume/{user_id}/{file.filename}"
        await s3.upload_fileobj(file.file, setting.S3_BUCKET_NAME, file_path)
        return f"https://{setting.S3_BUCKET_NAME}.s3.amazonaws.com/{file_path}"
