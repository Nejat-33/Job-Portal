from pydantic_settings import BaseSettings, SettingsConfigDict

class Setting(BaseSettings):
    PROJECT_NAME: str = "NovaCore Job Portal"
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    SMTP_SERVER: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str
    ACCESS_TOKEN_EXPIRE_MINUTES: float
    AWS_ACCESS_KEY: str
    AWS_SECRET_KEY: str
    S3_BUCKET_NAME: str
    STORAGE_MODE: str
    UPLOAD_DIR: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

setting = Setting()