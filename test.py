import itertools, uuid, random, time, datetime

from ldap3 import Server, Connection, SAFE_SYNC, SUBTREE
from multiprocessing.dummy import Pool
from controls import VlvControl, SortControl

# 389ds connection
HOST = "172.18.104.17"
PORT = 3389
USER = "cn=Directory Manager"
PASSWORD = "test"
ROOT_DN = "dc=test,dc=net"

# Schema params
DN = "dn"
CN = "cn"

GROUP = "customGroup"
OBJECT = "customObject"
MEMBER = "customMember"
UUID = "customUUID"

# Script params
CONNECTION_COUNT = 25

INIT_OBJECT_COUNT = 100_000
MEMBER_COUNT = 3
ITER_COUNT = 4
PER_ITER_OBJECT_COUNT = 25_000

SEARCH_RANGE = 25

GROUP_PREFIX = "Group"

def main():
    conns = open_connection(CONNECTION_COUNT)

    try:
        log("Starting tests...")
    
        log(f"Creating {INIT_OBJECT_COUNT} objects...")
        groups = gen_attrs(INIT_OBJECT_COUNT, GROUP_PREFIX)
        _time, _group_ids = tc(f"{INIT_OBJECT_COUNT} objects created",
                               insert, conns, GROUP, groups)
        objects_count = INIT_OBJECT_COUNT
        _time, _objects = tc(f"VLV search:",
                             vlv_search, conns[0], rand_offset(objects_count), SEARCH_RANGE, 0, ['customUUID'])
    
        for i in range(1, ITER_COUNT+1):
            log(f"Start iteration {i}. Creating {PER_ITER_OBJECT_COUNT} objects...")
            groups = gen_attrs(PER_ITER_OBJECT_COUNT, f"{GROUP_PREFIX}_{i}")
            _time, _group_ids = tc(f"{PER_ITER_OBJECT_COUNT} objects created",
                                   insert, conns, GROUP, groups)
            objects_count += PER_ITER_OBJECT_COUNT
            _time, _objects = tc(f"VLV search:",
                                 vlv_search, conns[0], rand_offset(objects_count), SEARCH_RANGE, 0, ['customUUID'])

        log("All tests are done!")
    except Exception as e:
        log(f"Error: {e}")
    finally:
        close_connection(conns)

def vlv_search(conn, skip=0, top=SEARCH_RANGE, object_count=0, sort=["cn"]):
    controls = controls=[VlvControl(0, top-1, skip, object_count, True).encode(), SortControl(sort, True).encode()]
    return ldap_search(conn, '(objectClass=*)', controls=controls)

def insert(conns, type, attrs):
    args = zip(itertools.cycle(conns), itertools.repeat(type), attrs)
    return pmap(ldap_add, args)

def ldap_add(conn, object_class, attrs):
    uuid = attrs[UUID]
    dn = build_dn(attrs) 
    return uuid if conn.add(dn, object_class, attrs) else None

def ldap_search(conn, filter, search_scope=SUBTREE, attrs=None, controls=None):
    status, _result, response, _ = conn.search(ROOT_DN, filter, search_scope, attributes=attrs, controls=controls)
    return response if status else False

def build_dn(attrs):
    return f"{attrs[CN]},{ROOT_DN}"

def open_connection(count):
    conns = []

    for _ in range(count):
        server = Server(HOST, port=PORT)
        connection = Connection(server, user=USER, password=PASSWORD, client_strategy=SAFE_SYNC, auto_bind=True)
        conns.append(connection)

    return conns

def close_connection(connections):
    return [conn.unbind() for conn in connections]

def pmap(f, args):
    with Pool(CONNECTION_COUNT) as pool:
        return pool.starmap(f, args)

def gen_attrs(count, name):
    return [{CN: gen_name(name, x), UUID: gen_uuid(), MEMBER: [gen_uuid() for x in range(MEMBER_COUNT)]} for x in range(1, count+1)]

def gen_name(name, iter):
    return f"{CN}={name}-{iter}"

def gen_uuid():
    return str(uuid.uuid4())

def rand_offset(count):
    return random.randrange(count-SEARCH_RANGE)

def tc(msg, f, *args):
    start = time.time()
    result = f(*args)
    end = time.time()

    dt = end - start
    log(f"{msg} in {dt:.4f} sec")

    return dt, result

def log(msg):
    now = datetime.datetime.now()
    print(f"{now}: {msg}")

main()