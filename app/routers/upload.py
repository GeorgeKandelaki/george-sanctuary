from fastapi import Request
from fastapi.routing import APIRouter
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/upload", tags=["uploads"])
templates = Jinja2Templates(directory="templates")

@router.post("/view")
def load_upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")

@router.post("/store")
def store_data(request: Request):
    pass
    