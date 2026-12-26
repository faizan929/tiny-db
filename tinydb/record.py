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
