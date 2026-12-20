# DESCRIPTION : CONTAINS THE HEADER FORMAT 
# FORMAT : [CRC][FLAG][KEYSIZE][VALUESIZE][KEY][VALUE 

import struct 
import zlib 

HEADER_FORMAT = ">IBII"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT) 
CRC_SIZE = 4

def pack_header(flag, keysize, valuesize, encoded_key, encoded_val):
    
    headerval = struct.pack(">BII", flag, keysize, valuesize) 
    checksum = zlib.crc32(headerval)
    checksum = zlib.crc32(encoded_key, checksum)
    checksum = zlib.crc32(encoded_val, checksum) 


    header = struct.pack(HEADER_FORMAT, checksum, flag, encoded_key, encoded_value)
   
    return header 


def unpack_checksum(data, encoded_key, encoded_val):

    
    checksum = zlib.crc32(data[CRC_SIZE : ])
    
    checksum = zlib.crc32(encoded_key)
    checksum = zlib.crc32(encoded_val)
    
    
