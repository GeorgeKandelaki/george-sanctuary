import magic
from constants import storage_path
from pathlib import Path


class FileEntry:
    def __init__(self, _id, path, name, file_extentions = [], file_type = None):
        self._id = _id
        self.path = path
        self.name = name
        self.image_path = "/static/images/file_image.png"
        self.file_extentions = file_extentions
        self.is_file = True
        self.error = None
        self.file_type = file_type
        
    def set_file_extentions(self):
        try:
            full_path = Path(storage_path).joinpath(self.path)
            extentions = full_path.suffixes
            self.file_extentions = extentions
        
            return  self
        except FileNotFoundError:
            self.error = {"name":"404: Resource not found.", "message": f"404: Resource: {self.path} not found on this server."}
            return {"error": "404: File Not Found."}    
        
        
    def set_file_type(self): 
        file_metadata = magic.from_file(Path(storage_path).joinpath(self.path))
        self.file_type = file_metadata
        
        return self
        

        