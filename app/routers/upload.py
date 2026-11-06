from pathlib import Path
from typing import List
from fastapi import Request, UploadFile, File
from fastapi.routing import APIRouter
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from constants import upload_path, allowed_content_types, chunk_size
from classes.fileRegistry import FileRegistry

router = APIRouter(prefix="/upload", tags=["uploads"])
templates = Jinja2Templates(directory="templates")

@router.get("/view")
def load_upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")

@router.post("/store_data")
async def store_data(request: Request, files: List[UploadFile] = File(...)):
    for file in files:
        file_path = Path(upload_path).joinpath(str(file.filename)).resolve()
        
        if not FileRegistry.fs_exists(str(file_path), upload_path, False):
            return templates.TemplateResponse(request=request, name="error.html", context={"error":{"name":"401: Bad filename", "message": f"Name: {file.filename} holds malice intentions and can't be stored."}})
        
        if file.content_type not in allowed_content_types:
            # return templates.TemplateResponse(name="error.html", context={"error":{"name": "401: Disallowed file type", "message": f"filet type: {file.content_type} is not permitted to be uploaded on this server"}})
            continue
        
        start, end = [0, file.size - 1]
        remaining = end
        
        with open(file_path, "ab") as file_write:
            while remaining > start:
                print(remaining)
                chunk = await file.read(min(chunk_size, remaining))
                remaining -= chunk_size 
                
                if not chunk:
                    break

                file_write.write(chunk)
            
    FileRegistry.registry_append_root()   
    FileRegistry.registry_save_into_file()
    
    return RedirectResponse(url="/view", status_code=303)
    