import struct
from datetime import datetime

# 报文类型定义
TYPE_INIT = 1
TYPE_AGREE = 2
TYPE_REQ = 3
TYPE_ANS = 4
LOG_FILE = "run_log.txt"

def log_event(info: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    line = f"[{ts}] {info}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    print(f"[LOG] {line.strip()}")

# 1. Initialization Type=1: 2B Type + 4B N
def pack_init(N: int) -> bytes:
    return struct.pack("!HI", TYPE_INIT, N)

def unpack_init(raw: bytes):
    if len(raw) < 6:
        return None
    t, N = struct.unpack("!HI", raw[:6])
    return (t, N)

# 2. Agree Type=2: 2B Type
def pack_agree() -> bytes:
    return struct.pack("!H", TYPE_AGREE)

def unpack_agree(raw: bytes):
    if len(raw) < 2:
        return None
    t = struct.unpack("!H", raw[:2])[0]
    return t

# 3. reverseRequest Type=3: 2B Type +4B Len + Data
def pack_req(data: bytes) -> bytes:
    L = len(data)
    return struct.pack("!HI", TYPE_REQ, L) + data

def unpack_req_header(raw: bytes):
    if len(raw) < 6:
        return None
    t, L = struct.unpack("!HI", raw[:6])
    return (t, L)

# 4. reverseAnswer Type=4: 2B Type +4B Len + revData
def pack_ans(rev_data: bytes) -> bytes:
    L = len(rev_data)
    return struct.pack("!HI", TYPE_ANS, L) + rev_data

def unpack_ans_header(raw: bytes):
    if len(raw) < 6:
        return None
    t, L = struct.unpack("!HI", raw[:6])
    return (t, L)

# TCP 完整读取指定长度字节（解决粘包）
def read_exact(sock, length: int) -> bytes:
    buf = b""
    while len(buf) < length:
        chunk = sock.recv(length - len(buf))
        if not chunk:
            raise ConnectionError("连接断开")
        buf += chunk
    return buf

# 通用报文解析入口
def recv_packet(sock):
    # 先读2字节Type
    type_raw = read_exact(sock, 2)
    t = struct.unpack("!H", type_raw)[0]
    if t == TYPE_INIT:
        rest = read_exact(sock, 4)
        return unpack_init(type_raw + rest)
    elif t == TYPE_AGREE:
        return (TYPE_AGREE, None)
    elif t == TYPE_REQ:
        len_raw = read_exact(sock, 4)
        L = struct.unpack("!I", len_raw)[0]
        data = read_exact(sock, L)
        return (TYPE_REQ, data)
    elif t == TYPE_ANS:
        len_raw = read_exact(sock, 4)
        L = struct.unpack("!I", len_raw)[0]
        rev_data = read_exact(sock, L)
        return (TYPE_ANS, rev_data)
    else:
        return None