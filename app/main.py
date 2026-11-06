import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers import views, upload


app = FastAPI()
app.include_router(views.router)
app.include_router(upload.router)
app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)