import struct 
import zlib 


# GLOBAL MAP TO INCREASE THE READ SPEED
mp = {}   # key : value 
HEADER_FORMAT = ">BII"
TOMBSTONE = 0b00000001
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) 

# READ THE OLDER FILE FIRST 
def replay(): 
    with open("data/logs.db", "rb") as f:   
        mp.clear() 
        while True:
            
            data = f.read(HEADER_SIZE)
            # [keysize][valuesize][key bytes][value bytes]
            if len(data) < HEADER_SIZE:
                break 
            
            flag, keysize, valuesize = struct.unpack(HEADER_FORMAT, data)
           
        
            key = f.read(keysize)
            print(f"read the actual key bytes = {key}")
            offset = f.tell() 
            if flag & TOMBSTONE:
                mp.pop(key, None)      
                # tombstone does not have value bytest, but it shoud have key bytes to delete the key
                continue 
                
            mp[key] = (offset, valuesize)      
            value = f.read(valuesize)
            print(f"read the actual value bytes = {value}")

        print(f"build the in-memory hashmap = {mp}")


# WRITE THE NEW DATA 
# THIS IS PUT FUNCTION, THIS IS THE WAY TO STORE THE DATA IN FILE 
def put(key, value):
    with open("data/logs.db", "ab") as f:    
        #data = ["Hello", "How are you", "Hello again"] # initial data for testing
        
        encoded_key, encoded_value = key.encode(), value.encode() 
        # write the data in this format 
        # [keysize][valuesize][keybyte][valuebyte]
        # for now conside the data/value as the key 
        # write the sizes in constant-width so i know how much bytes to read to form one good key or value 
        keysize = len(key.encode())
        valuesize = len(value.encode())
        constantwidth = struct.pack(HEADER_FORMAT, 0, keysize, valuesize)  
       
        c = zlib.crc32(constantwidth) 
        nxt = zlib.crc32(encoded_key, c)
        checksum = zlib.crc32(encoded_data, nxt) 
       
        f.write(checksum) 
        f.write(constantwidth)
        
        # write the actual key 
        f.write(encoded_key)   # this will act as key 

        # find the offset to store in map 
        offset = f.tell() 
        mp[encoded_key] = (offset, valuesize)
        # write the value now 
        f.write(encoded_value)   # this will act as value 
        

def get(key):
    # get the offset and size from the map and read the data 
    # directly from that position 
    with open("data/logs.db", "rb") as f:
        if key.encode() not in mp:
            return None 
        offset, size = mp[(key.encode())]
        f.seek(offset)  # now i am at the position from where i have to read the data 
        value = f.read(size)
        print(f"Read the actual data = {value.decode()}")
        

    return value.decode() 


def delete(key):    
    # to actual delete a byte from the file 
    # we will need to restructure the entire mp 
    # this is expensive 
    # just append it to the file with one extra byte to the header 
    with open("data/logs.db", "ab") as f:
        keysize = len(key.encode())
        
        constantwidth = struct.pack(HEADER_FORMAT, 1, keysize, 0)
        f.write(constantwidth)
        
        # write the key, because this is going to be deleted
        f.write(key.encode())
        # delete the key from mp 
        if key.encode() in mp:
            del mp[key.encode()]
