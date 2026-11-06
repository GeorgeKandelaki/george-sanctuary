import json
from constants import storage_path
from pathlib import Path
from uuid import uuid4

root = Path(storage_path).resolve()
class FileRegistry:
    registry = {}
    
    @staticmethod
    def fs_exists(path, relative_path = storage_path, strict = True):
        try:     
            p = Path(path).resolve(strict=strict)
            p.relative_to(Path(relative_path).resolve())                
        except (FileNotFoundError, ValueError): 
            return False
        
        return True
    
    @staticmethod
    def registry_exists(uuid):
        try:
            FileRegistry.registry[uuid]
        except KeyError:
            return False
        
        return True
        
    
    @staticmethod
    def registry_add_path(path):
        uuid = str(uuid4())
        FileRegistry.registry[uuid] = str(path)

        return uuid
    
    @staticmethod
    def registry_get_path(uuid):
        try:
            val = FileRegistry.registry[uuid]
            return [val, uuid]
        except KeyError:
            raise FileNotFoundError("404: File not found.")
        
    @staticmethod
    def registry_get_key(path):
        p = str(Path(path).resolve()) 
        
        for key, value in FileRegistry.registry.items():
            if p == value: 
                return [key, value]
        
        return False
        
    @staticmethod    
    def registry_delete_id(uuid):
        try:
            del FileRegistry.registry[uuid]
        except KeyError:
            raise FileNotFoundError("404: File not found.")

    @staticmethod        
    def registry_prune():
        curr_paths = FileRegistry.registry.copy().items()
        glob_list = [str(path.resolve()) for path in root.rglob("*")]

        for key, value in curr_paths:
            if value not in glob_list:
                FileRegistry.registry_delete_id(key)
                FileRegistry.registry_delete_from_file("/home/server/web_server/app/registry/registry.json", key)
        
        return glob_list
        
    
    @staticmethod
    def registry_append_root():
        FileRegistry.registry = {}
        glob_list = [str(path.resolve()) for path in root.rglob("*")]
        
        for path in glob_list:
            FileRegistry.registry_add_path(path)
            
        return glob_list
    
    @staticmethod
    def registry_save_into_file(path = "/home/server/web_server/app/registry/registry.json"):
        with open(path, "w") as file:
            file.write(json.dumps(FileRegistry.registry))
            
    @staticmethod
    def registry_load_from_file(path):
        try:
            with open(path, "r") as file:
                FileRegistry.registry = json.load(file)
        except FileNotFoundError:
             raise FileNotFoundError("404: Registry database file couldn't be located")
        
        return FileRegistry.registry
    
    @staticmethod
    def registry_check_validity(path):
        pass
    
    @staticmethod
    def registry_delete_from_file(path, uuid):
        data = {}
    
        try:
            with open(path, "r") as file_read:
                data = json.load(file_read)
            
                if not data:
                    raise ValueError("FileRegistry.registry_delete_from_file() - the requested file is empty or doesn't exist.")
                 
                if data == FileRegistry.registry: return None
                
                del data[uuid]
            with open(path, "w") as file_write:
                file_write.write(json.dumps(data))
                
        except FileNotFoundError:
            raise FileNotFoundError("FileRegistry.registry_delete_from_file() - Registry database file coudln't be located")
        except KeyError:
            raise KeyError("FileRegistry.registry_delete_from_file() - No such UUID found in the registry.")
        except ValueError:
            raise ValueError("FileRegistry.registry_delete_from_file() - the requested file is empty or doesn't exist.")
                
# registry = FileRegistry.registry_append_root()
# print(registry)
# FileRegistry.registry_save_into_file()