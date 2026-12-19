import struct 
import zlib 


# GLOBAL MAP TO INCREASE THE READ SPEED
mp = {}   # key : value 
HEADER_FORMAT = ">IBII"
TOMBSTONE = 0b00000001
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) 
CRC_SIZE = 4

# READ THE OLDER FILE FIRST 
def replay(): 
    with open("data/logs.db", "rb") as f:   
        mp.clear() 
        while True:
            
            data = f.read(HEADER_SIZE)
            # [keysize][valuesize][key bytes][value bytes]
            if len(data) < HEADER_SIZE:
                break 
            
            prevchecksum, flag, keysize, valuesize = struct.unpack(HEADER_FORMAT, data)
             
            headerval = data[CRC_SIZE:] 
            checksum = zlib.crc32(headerval)

            
            key = f.read(keysize)
            print(f"read the actual key bytes = {key}")
            checksum = zlib.crc32(key, checksum)

            offset = f.tell()


            value = f.read(valuesize)
            print(f"read the actual value bytes = {value}") 
            checksum = zlib.crc32(value, checksum) 

            if checksum == prevchecksum:
                if flag & TOMBSTONE:
                    mp.pop(key, None)
                else:
                    mp[key] = (offset, valuesize) 
            
            else:
                # the data till now is verified, and the rest cannot be trusted   
                break  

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
        keysize = len(encoded_key)
        valuesize = len(encoded_value)

        #compute the checksum for HEADER first 
        headerval = struct.pack(">BII", 0, keysize, valuesize) 
        checksum = zlib.crc32(headerval)

        #compute the checksum for actual data by chaining 
        checksum = zlib.crc32(encoded_key, checksum)
        checksum = zlib.crc32(encoded_value, checksum) 

        constantwidth = struct.pack(HEADER_FORMAT, checksum, 0, keysize, valuesize)  
       
        f.write(constantwidth)
        
        # write the actual key 
        f.write(encoded_key)   # this will act as key 

        # find the offset to store in map 
        offset = f.tell() 

        f.write(encoded_value)   # this will act as value 
        mp[encoded_key] = (offset, valuesize)
        # write the value now 
       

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
        encoded_key = key.encode() 
        
        headerval = struct.pack(">BII", 1, keysize, 0)
        checksum = zlib.crc32(headerval)

        checksum = zlib.crc32(encoded_key, checksum)

        constantwidth = struct.pack(HEADER_FORMAT, checksum, 1, keysize, 0)

        f.write(constantwidth)
        
        # write the key, because this is going to be deleted
        f.write(encoded_key)
        # delete the key from mp 
        if key.encode() in mp:
            del mp[key.encode()]
