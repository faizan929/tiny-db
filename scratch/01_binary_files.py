import struct 

# READ THE OLDER FILE FIRST 
with open("data/logs.db", "rb") as f:   
    while True:
        # read the data size first 
        size = f.read(4) 
        if len(size) < 4:
            break
        size = struct.unpack(">I", size)[0]
        print(f"Read the Size = {size}") 
        # read the actual data 
        data = f.read(size) 
        print(f"Read the data = {data}")


# WRITE THE NEW DATA 
with open("data/logs.db", "ab") as f:    
    new_data = ["Hello", "How are you", "Hello again"]

    ## mp = {}  will implement this later
   
    for s in new_data:
        # current file size = offset
        offset = f.tell() 
        
        # current data size = size 
        size = len(s.encode()) 
        
        # write it to in-memory dictionary, wil implement this later
        # mp[s] = (offset, size) 
        
        # first write the size as constant width 4 bytes 
        constantsize = struct.pack(">I", size) 
        f.write(constantsize)
        f.write(s.encode())

