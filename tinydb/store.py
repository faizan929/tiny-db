import struct 
import zlib 
import os 
from record import get_checksum, pack_header, unpack_header, HEADER_FORMAT, CRC_SIZE, HEADER_SIZE
from index import insert_in_index, get_from_index, delete_from_index

# DATA ON DISK: [CRC][FLAG][KEYSIZE][VALUESIZE][KEY][VALUE]

input_file = "data/logs.db"

TOMBSTONE = 0b00000001

# TODO look up how to open a file
# using open now  
# rb => read in binary
# r+b => read and write in binary, since truncate is write operation
with open(input_file, "r+b") as f:
   
    while True:
    # start of the block, will be used for truncation of corrupted data 
        start = f.tell() 
        
   
        # read the header bytes first 
        data = f.read(HEADER_SIZE)
        
        # torn write 
        if len(data) < HEADER_SIZE:
            f.truncate(start) 
            break

        prevchecksum, flag, keysize, valuesize = unpack_header(data) 
        
        filesize = os.path.getsize(input_file) 
        if keysize > filesize or valuesize > filesize:
            f.truncate(start)
            break

        # read the key and value 
        encoded_key = f.read(keysize) 

        # offset : from where the actual data start 
        offset = f.tell()  # TODO : look up what the f.tell returns 
        
        # read the value 
        encoded_value = f.read(valuesize) 
        
        # torn write 
        if len(encoded_key) < keysize or len(encoded_value) < valuesize:
            f.truncate(start)  
            break
        
        headerval = data[CRC_SIZE : ]    # flag, keysize, valuse 

        checksum = get_checksum(headerval, encoded_key, encoded_value)

        if checksum == prevchecksum:
            # check if it is tombstone 
            if flag & TOMBSTONE:
                delete_from_index(encoded_key)
            else: 
                value = (offset, valuesize)
                insert_in_index(encoded_key, value)

        else:
            # corrupted data 
            # truncating the file after one corrupted data because cannot trust the data from now 
            f.truncate(start)  
            break

# WRITE THE NEW DATA 
# THIS IS PUT FUNCTION, THIS IS THE WAY TO STORE THE DATA IN FILE 
def put(key, value):
    with open(input_file, "ab") as f:    
        
        encoded_key, encoded_value = key.encode(), value.encode() 

        # Data Format: [keysize][valuesize][keybyte][valuebyte]
        # for now conside the data/value as the key 
        # write the sizes in constant-width so i know how much bytes to read to form one good key or value 
        flag, keysize, valuesize = 0, len(encoded_key), len(encoded_value)
        
        header = pack_header(flag, keysize, valuesize, encoded_key, encoded_value)
        
        # write the header first 
        f.write(header)
        
        # write the actual key 
        f.write(encoded_key)   # this will act as key 

        # find the offset to store in map 
        offset = f.tell() 

        # write the value now 
        f.write(encoded_value)   # this will act as value 

        value = (offset, valuesize)
        insert_in_index(encoded_key, value)

       

def get(key):
    # get the offset and size from the map and read the data 
    # directly from that position 
    with open(input_file, "rb") as f:
        encoded_key = key.encode() 
        value  = get_from_index(encoded_key)
        if value is None:
            return None 
        offset, size = value 
        f.seek(offset)  # now i am at the position from where i have to read the data 
        value = f.read(size)
        
    return value.decode() 


def delete(key):    
    # to actual delete a byte from the file 
    # we will need to restructure the entire mp 
    # this is expensive 
    # just append it to the file with one extra byte to the header 
    with open(input_file, "ab") as f:
        encoded_key = key.encode() 
        encoded_value = b""
        
        flag, keysize, valuesize = 1, len(encoded_key), 0
        
        # check if the value is present in index then we will write the tombstone 
        value = get_from_index(encoded_key)
        if value is None:
            return 
        
        # write the tombstone and delete the key 
        header = pack_header(flag, keysize, valuesize, encoded_key, encoded_value)  

        f.write(header)

        # write the key, because this is going to be deleted
        f.write(encoded_key)
        
        delete_from_index(encoded_key)
