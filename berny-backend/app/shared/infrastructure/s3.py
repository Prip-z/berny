# app/shared/infrastructure/s3.py
import uuid
from pathlib import Path
import aioboto3 #type: ignore
from fastapi import UploadFile
from app.shared.config import settings

class S3StorageService:
    def __init__(self):
        self.session = aioboto3.Session()
        self.endpoint_url = settings.S3_ENDPOINT_URL
        self.access_key = settings.S3_ACCESS_KEY
        self.secret_key = settings.S3_SECRET_KEY
        self.bucket = settings.S3_BUCKET_NAME
        self.region = settings.S3_REGION_NAME

    def _get_client(self):
        return self.session.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region,
        )

    async def upload_file(self, file: UploadFile, folder: str = "attachments") -> str:
        extension = Path(file.filename).suffix[1:] if file.filename else "bin"
        file_key = f"{folder}/{uuid.uuid4()}.{extension}"

        async with self._get_client() as s3: #type: ignore
            await s3.upload_fileobj(
                Fileobj=file.file,
                Bucket=self.bucket,
                Key=file_key,
                ExtraArgs={"ContentType": file.content_type},
            )

        return f"{self.endpoint_url}/{self.bucket}/{file_key}"

    async def get_file_stream(self, file_key: str):
        client = self._get_client()
        s3 = await client.__aenter__()
        response = await s3.get_object(Bucket=self.bucket, Key=file_key)
        return response["Body"], client, s3

    async def delete_file_by_url(self, file_url: str) -> None:
        prefix = f"{self.endpoint_url}/{self.bucket}/"
        if file_url.startswith(prefix):
            file_key = file_url[len(prefix):]
            async with self._get_client() as s3: #type: ignore
                await s3.delete_object(Bucket=self.bucket, Key=file_key)