import os
import shutil
from fastapi import UploadFile
from app.core.config import setting
from app.services.s3 import upload_resume_to_s3 

async def save_file(file: UploadFile, user_id: int):
    if setting.STORAGE_MODE == "s3":
        return await upload_resume_to_s3(file, user_id)
    
    else:
       
        upload_path = os.path.join(setting.UPLOAD_DIR, str(user_id))
        
        os.makedirs(upload_path, exist_ok=True)
        
        file_location = os.path.join(upload_path, file.filename)

        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        return f"/static/uploads/{user_id}/{file.filename}"