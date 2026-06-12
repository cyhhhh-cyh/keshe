import struct
import time
from datetime import datetime

# ========== 常量 ==========
STUDENT_LAST4 = 2708
XOR_MASK = 0x5A3C
STUDENT_ID = STUDENT_LAST4 ^ XOR_MASK
TIMEOUT_MS = 300
WINDOW_TOTAL_BYTES = 400
PKT_MIN_BYTES = 40
PKT_MAX_BYTES = 80
TOTAL_SEND_PKTS = 30
LOSS_PROB = 0.3

MSG_CONNECT_REQ = 1
MSG_CONNECT_ACK = 2
MSG_DATA = 3
MSG_DATA_ACK = 4

LOG_FILE = "run_log.txt"

# ========== 日志函数 ==========
def log_event(event_info: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    line = f"[{ts}] {event_info}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    print(f"[LOG] {line.strip()}")

# ========== StudentID 校验 ==========
def verify_student_id(val: int) -> bool:
    raw = val ^ XOR_MASK
    return 0 <= raw <= 9999 and raw == STUDENT_LAST4

# ========== 报文打包解包 ==========
def pack_header(student_id: int, msg_type: int, seq: int, data_len: int) -> bytes:
    return struct.pack("!HBHH", student_id, msg_type, seq, data_len)

def unpack_header(raw: bytes):
    if len(raw) < 7:
        return None
    sid, mtype, seq, dlen = struct.unpack("!HBHH", raw[:7])
    return sid, mtype, seq, dlen