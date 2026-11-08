def reverse_obj(obj):
    new_obj = {}
    
    for key, value in obj.items(): 
        new_obj[value] = key
        
    return new_obj

def parse_range_header(header, file_size):
    units, _ , rng = header.partition("=")
    start, end = [None, None]
    
    if units.strip() != "bytes":
        raise ValueError("Only byte ranges are supported.")
    
    start_s, _, end_s = rng.strip().partition("-")
    
    if start_s == "":
        # suffix range last n bytes
        length = int(end_s)
        start = max(file_size - length, 0)
        end = file_size - 1
    else:
        start = int(start_s)
        end = int(end_s) if end_s else file_size - 1
        
    end = min(end, file_size - 1)
    if start > end:
        raise ValueError("unsatisfiable range")
    
    return start, end
    
    
def ranged_chunks(path, start, end, chunk_size=1024 * 1024):
    remaining = end - start + 1
        
    with open(path, "rb") as f:
        f.seek(start)
            
        # while remaining > 0 and (chunk := f.read(min(chunk_size, remaining))):
        while remaining > 0:
            chunk = f.read(min(chunk_size, remaining))
                
            if not chunk:
                break
                
            remaining -= len(chunk)
            yield chunk

def get_object_values(key):
    def get_value(obj):
        return obj[key]
    return get_value