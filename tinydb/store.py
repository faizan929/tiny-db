import struct 
import zlib 
from record import get_checksum 

# DATA ON DISK: [CRC][FLAG][KEYSIZE][VALUESIZE][KEY][VALUE]


mp = {}
HEADER_FORMAT = ">IBII"
CHECKSUM_SIZE = 4 
TOMBSTONE = 0b00000001
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

# TODO look up how to open a file
# using open now  
# REPLAY: on startup this will build the mp to speed up the reads 
with open("data/logs.db", "rb") as f:
   
    while True:
    # start of the block, will be used for truncation of corrupted data 
        start = f.tell() 
        
   
        # read the header bytes first 
        # and unpack using struct 
        data = f.read(HEADER_SIZE)
        
        # torn write 
        if len(data) < HEADER_SIZE:
            break

        prevchecksum, flag, keysize, valuesize = struct.unpack(HEADER_FORMAT, data) 

        
        filesize = float("inf")

        if keysize > filesize:    # TODO: look up how to compute the filesize, currently infinity.  
            break 

        # read the key and value 
        key = f.read(keysize) 

        # offset : from where the actual data start 
        offset = f.tell()  # TODO : look up what the f.tell returns 
        
        # read the value 
        value = f.read(valuesize) 
        
        # torn write 
        if len(key) < keysize or len(value) < valuesize:
            break 
        
        headerval = struct.pack(">BII", flag, keysize, valuesize)
        checksum = get_checksum(headerval, key, value)

        if checksum == prevchecksum:
            # check if it is tombstone 
            if flag & TOMBSTONE:
                mp.pop(key, None)
            else: 
                mp[key] = (offset, valuesize)   # offset: from where to read the data, valuesize how much data to read 

        else:
            # corrupted data 
            # TODO : save the verified part and truncate the corrupted part 
            # mp can be directly used to build the new file with just verified data 
            handle_corrupted_data(start)       # not implemented yet 
            break 

# WRITE THE NEW DATA 
# THIS IS PUT FUNCTION, THIS IS THE WAY TO STORE THE DATA IN FILE 
def put(key, value):
    with open("data/logs.db", "ab") as f:    
        
        encoded_key, encoded_value = key.encode(), value.encode() 
        # write the data in this format 
        # [keysize][valuesize][keybyte][valuebyte]
        # for now conside the data/value as the key 
        # write the sizes in constant-width so i know how much bytes to read to form one good key or value 
        flag, keysize, valuesize = 0, len(encoded_key), len(encoded_value)
        
        headerval = struct.pack(">BII", flag, keysize, valuesize)
        checksum  = get_checksum(headerval, encoded_key, encoded_value) 
        
        header = struct.pack(HEADER_FORMAT, checksum, flag, keysize, valuesize)
        
        # write the header first 
        f.write(header)
        
        # write the actual key 
        f.write(encoded_key)   # this will act as key 

        # find the offset to store in map 
        offset = f.tell() 

        # write the value now 
        f.write(encoded_value)   # this will act as value 
        mp[encoded_key] = (offset, valuesize)

       

def get(key):
    # get the offset and size from the map and read the data 
    # directly from that position 
    with open("data/logs.db", "rb") as f:
        encoded_key = key.encode() 
        if encoded_key  not in mp:
            return None 
        offset, size = mp[encoded_key]
        f.seek(offset)  # now i am at the position from where i have to read the data 
        value = f.read(size)
        
    return value.decode() 


def delete(key):    
    # to actual delete a byte from the file 
    # we will need to restructure the entire mp 
    # this is expensive 
    # just append it to the file with one extra byte to the header 
    with open("data/logs.db", "ab") as f:
        encoded_key = key.encode() 
        
        flag, keysize, valuesize = 1, len(encoded_key), 0
        
        headerval = struct.pack(">BII", flag, keysize, valuesize)

        # get the checksum 
        checksum = get_checksum(headerval, encoded_key, b"")   # b"" is in empty byte object
        
        header = struct.pack(HEADER_FORMAT, checksum, flag, keysize, valuesize)
        f.write(header)

        # write the key, because this is going to be deleted
        f.write(encoded_key)
        # delete the key from mp 
        if encoded_key in mp:
            del mp[key.encode()]
