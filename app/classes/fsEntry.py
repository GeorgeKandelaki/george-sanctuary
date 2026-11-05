import magic
from pathlib import Path
from classes.fileRegistry import FileRegistry

class FsEntry:
    def __init__(self, _id, path, name = " ", description = "No Description."):
        self._id = _id
        self.path = path
        self.name = name
        self.entries = []
        self.description = description
        self.extensions = self.get_entry_extensions()
        self.type = self.get_entry_type()
        self.image_path = "/static/images/dir_image.png"
        self.error = None
        
    # def load_entries(self):
    #     try:
    #         full_path = Path(storage_path).joinpath(self.path)
    #         for entry in os.listdir(full_path):
    #             p = Path(full_path).joinpath(entry)
    #             if p.is_dir():
    #                 self.entries.append(DirEntry(p, entry))
    #             elif p.is_file():
    #                 self.entries.append(FileEntry(p, entry))
                    
    #         return self.entries        
    #     except FileNotFoundError:
    #         self.error = {"name":"404: Resource not found.", "message": f"404: Resource: {self.path} not found on this server."}
    #         return {"error": "404: File Not Found."}    
        
    def load_entries(self):
        for key, value in FileRegistry.registry.items():
            p = Path(value)
            
            if str(p.parent) == self.path:
                entry = FsEntry(key, value, p.name)
                self.entries.append(entry)
            
    def get_entry_extensions(self):
        p = Path(self.path).resolve()
        
        return p.suffixes
    
    def get_entry_type(self):
        try:
            file_metadata = magic.from_file(self.path, mime=True)
        
            print(file_metadata)
            return file_metadata
        except IsADirectoryError:
            return "dir"
            
    
    
