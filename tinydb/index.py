


mp = {}

def insert_in_index(key, value):
    mp[key] = value


def get_from_index(key):
    return mp.get(key, None)



def delete_from_index(key):
    mp.pop(key, None)
