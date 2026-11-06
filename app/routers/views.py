from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse, Response
from fastapi.templating import Jinja2Templates
from pathlib import Path
from utils.utils import parse_range_header, ranged_chunks
import io

from classes.fsEntry import FsEntry
from classes.fileRegistry import FileRegistry, root

router0 = APIRouter()
router = APIRouter(prefix="/view", tags=["home"])
templates = Jinja2Templates(directory="templates")

FileRegistry.registry_load_from_file("/home/server/web_server/app/registry/registry.json")


@router.get("/", response_class=HTMLResponse)
def load_main(request: Request):
    new_entries = []
    
    # SOLUTION-V1
    # root_entries = os.listdir(str(root))
    # new_entries = []
    
    # for name in root_entries:
    #     [uuid, path] = FileRegistry.registry_get_key(str(root.joinpath(name)))
    #     entry = FileEntry(uuid, path, name)
    #     new_entries.append(entry)
    
    # SOLUTION-V2 <-- BETTER.
    for key, value in FileRegistry.registry.items():
        p = Path(value)
        if p.parent == root:
            entry = FsEntry(key, value, p.name)
            new_entries.append(entry)

    return templates.TemplateResponse(request=request, name="overview.html", context={"entries": new_entries, "back_button": True }) 


@router.get("/{_id}", response_class=HTMLResponse)
def view_entry(request: Request, _id):
    if not FileRegistry.registry_exists(_id):
        return templates.TemplateResponse(request=request, name="error.html", context={"error":{"name": "404: Requested ID not found.", "message": f"ID: {_id} does not exist on this server."}})
    
    [path, uuid] = FileRegistry.registry_get_path(_id)
    entry = FsEntry(uuid, path, Path(path).name) 
    entry.load_entries()
    print(entry.type)
    
    if entry.type == "dir":
        return templates.TemplateResponse(request=request, name="dir_preview.html", context={"dir_obj": entry})
    elif "image" in entry.type:
        return templates.TemplateResponse(request=request, name="file_preview.html", context={"entry": entry})
    elif "video" in entry.type:
        return templates.TemplateResponse(request=request, name="file_preview.html", context={"entry": entry})
    elif "audio" in entry.type:
        return templates.TemplateResponse(request=request, name="file_preview.html", context={"entry": entry})
    elif "pdf" in entry.type:
        return templates.TemplateResponse(request=request, name="file_preview.html", context={"entry": entry})
    elif "text/plain" in entry.type:
        return templates.TemplateResponse(request=request, name="file_preview.html", context={"entry": entry})
    else:
        return templates.TemplateResponse(request=request, name="error.html", context={"error":{ "name":"Can't render this resource.", "message": "Looks like the resource you are trying to access doesn't have a supported rendering."}})
    

@router.get("/file/{_id}")
async def get_file(request: Request, _id):   
    if not FileRegistry.registry_exists(_id):
            return {"error":{"name": "404: Requested ID not found.", "message": f"ID: {_id} does not exist on this server."}}  
        
    [path, uuid] = FileRegistry.registry_get_path(_id)
    file_size = Path(path).stat().st_size
    entry = FsEntry(uuid, path, Path(path).name) 
    entry.load_entries()
    
    
    if "image" in entry.type:
        return FileResponse(entry.path)
    elif "video" in entry.type or "audio" in entry.type:
        range_header = request.headers.get("range")

        if range_header is None:
            headers = {"Accept-Ranges": "bytes", "Content-Length": str(file_size)}
            
            return StreamingResponse(
            ranged_chunks(path, 0, file_size - 1),
            media_type=entry.type,
            headers=headers)
            
        start, end = parse_range_header(range_header, file_size)
        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(end - start + 1),
        }
        
        return StreamingResponse(
            ranged_chunks(path, start, end), 
            status_code=206,
            media_type=entry.type,
            headers=headers)
    elif "pdf" in entry.type:              
        headers = {"Content-Disposition": f'inline; filename="{entry.name}"' }
        
        return StreamingResponse(ranged_chunks(path, 0, file_size - 1), headers=headers, media_type=entry.type)
    elif "text/plain" in entry.type:
        return FileResponse(path=path, media_type=entry.type)
    else:
        return templates.TemplateResponse(request=request, name="error.html", context={"error":{ "name":"Can't render this resource.", "message": "Looks like the resource you are trying to access doesn't have a supported rendering."}})

