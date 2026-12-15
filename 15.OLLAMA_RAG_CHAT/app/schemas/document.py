from pydantic import BaseModel

class UploadResponse(BaseModel):
    filename : str
    chunks : int

class DocumentInfo(BaseModel):
    filename : str
    chunks : int