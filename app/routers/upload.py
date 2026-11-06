from pathlib import Path
from fastapi import Request, UploadFile, File, Form
from fastapi.routing import APIRouter
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from constants import upload_path, allowed_content_types, chunk_size, max_chunks_uploaded_in_memory
from classes.fileRegistry import FileRegistry
from utils.utils import get_object_values
from classes.fsEntry import FsEntry
from os import unlink

router = APIRouter(prefix="/upload", tags=["uploads"])
templates = Jinja2Templates(directory="templates")

chunked_files = {}

@router.get("/view")
def load_upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")

@router.post("/store_data")
async def store_data(
    request: Request,
    fileId: str = Form(...),
    filename: str = Form(...),
    chunkIndex: int = Form(...),
    totalChunks: int = Form(...),
    chunk: UploadFile = File(...)
    ):
    file_path = Path(upload_path).joinpath(str(filename)).resolve()    

    if not FileRegistry.fs_exists(str(file_path), upload_path, False):
        return templates.TemplateResponse(request=request, name="error.html", context={"error":{"name":"401: Bad filename", "message": f"Name: {filename} holds malice intentions and can't be stored."}})

    # TODO: Validate the uploaded chunk's total size before reading/storing it.
    if fileId not in chunked_files.keys():
        chunked_files[fileId] = {
            "total_chunks": totalChunks,
            "filename": file_path.name,
            "loaded": False,
            "chunks": [],
            "loaded_chunks": 0, 
        }

        if chunk.size > chunk_size:
            return {"error": "Chunk size excedes 1MiB", "meesage": "Chunked file's chunk excedes 1MiB. Please fix the issue on the client side" }
        
        chunked_files[fileId]["chunks"].append({"chunk": {"file_chunk": await chunk.read(chunk_size), "size": chunk.size}, "chunkIndex": chunkIndex})

    elif chunkIndex not in map(get_object_values("chunkIndex"), chunked_files[fileId]["chunks"]):
        if chunk.size > chunk_size:
            return {"error": "Chunk size excedes 1MiB", "meesage": "Chunked file's chunk excedes 1MiB. Please fix the issue on the client side" }

        chunked_files[fileId]["chunks"].append({"chunk": {"file_chunk": await chunk.read(chunk_size), "size": chunk.size}, "chunkIndex": chunkIndex})
    
    chunked_file = chunked_files[fileId]

    if len(chunked_file["chunks"]) == chunked_file["total_chunks"] or len(chunked_file["chunks"]) == max_chunks_uploaded_in_memory:
        chunked_file["loaded"] = True

    if chunked_file["loaded"]:
        # Upload Logic
        for chunk in sorted(chunked_file["chunks"], key=lambda chunk: chunk["chunkIndex"]):
            file_chunk = chunk["chunk"]
        
            with open(str(file_path), "ab") as file_write:
                file_write.write(file_chunk["file_chunk"])
                chunked_file["loaded_chunks"] = chunked_file["loaded_chunks"] + 1
                
        chunked_file["loaded"] = False
        chunked_file["chunks"] = []
        
    if chunked_file["loaded_chunks"] == chunked_file["total_chunks"]:
        FileRegistry.registry_add_path(file_path)
        FileRegistry.registry_save_into_file() 

    return RedirectResponse(url="/view", status_code=303)
