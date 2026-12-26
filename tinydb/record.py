# DESCRIPTION : CONTAINS THE HEADER FORMAT 
# FORMAT : [CRC][FLAG][KEYSIZE][VALUESIZE][KEY][VALUE 

import struct 
import zlib 

HEADER_FORMAT = ">IBII"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) 
CRC_SIZE = 4

def get_checksum(headerval, encoded_key, encoded_val):
    
    checksum = zlib.crc32(headerval)
    checksum = zlib.crc32(encoded_key, checksum)
    checksum = zlib.crc32(encoded_val, checksum) 
    
    return checksum   


def pack_header(flag, keysize, valuesize, encoded_key, encoded_value):
    
    headerval = struct.pack(">BII", flag, keysize, valuesize)

    checksum = get_checksum(headerval, encoded_key, encoded_value)

   
    header = struct.pack(HEADER_FORMAT, checksum, flag, keysize, valuesize)

    return header 


def unpack_header(data):
    header = struct.unpack(HEADER_FORMAT, data)  # this header includes checksum, flag, keysize, valuesize 
    return header 
