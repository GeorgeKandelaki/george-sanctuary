def reverse_obj(obj):
    new_obj = {}
    
    for key, value in obj.items(): 
        new_obj[value] = key
        
    return new_obj