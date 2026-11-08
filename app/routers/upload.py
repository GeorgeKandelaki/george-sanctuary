from pathlib import Path
from typing import List
from fastapi import Request, UploadFile, File, Form
from fastapi.routing import APIRouter
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from constants import upload_path, allowed_content_types, chunk_size
from classes.fileRegistry import FileRegistry
from utils.utils import get_object_values

router = APIRouter(prefix="/upload", tags=["uploads"])
templates = Jinja2Templates(directory="templates")

chunked_files = {}

@router.get("/view")
def load_upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")

@router.post("/store_data")
async def store_data(fileId: str = Form(...), filename: str = Form(...), chunkIndex: int = Form(...), totalChunks: int = Form(...), chunk: UploadFile = File(...)):    
    if fileId not in chunked_files.keys():
        chunked_files[fileId] = {"totalChunks": totalChunks, "filename": filename,  "loaded": False, "chunks": [{"chunk": chunk, "chunkIndex": chunkIndex}] }
    elif chunkIndex not in map(get_object_values("chunkIndex"), chunked_files[fileId]["chunks"]):
        chunked_files[fileId]["chunks"].append({"chunk": chunk, "chunkIndex": chunkIndex})

    chunked_file = chunked_files[fileId]

    if len(chunked_file["chunks"]) == chunked_file["totalChunks"]:
        chunked_file["loaded"] = True
        # TODO: Upload Logic

    print(chunked_files)

    return RedirectResponse(url="/view", status_code=303)
