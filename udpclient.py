import sys
import socket
import random
import time
import pandas as pd
from common import *

def main():
    if len(sys.argv) != 6:
        print("Usage: python udpclient.py serverIP serverPort file minlen maxlen")
        return
    server_ip = sys.argv[1]
    server_port = int(sys.argv[2])
    file_path = sys.argv[3]
    min_len = int(sys.argv[4])
    max_len = int(sys.argv[5])
    server_addr = (server_ip, server_port)

    client_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_sock.settimeout(TIMEOUT_MS / 1000.0)

    # 1. 握手
    log_event("Start handshake: send ConnectReq")
    conn_hdr = pack_header(STUDENT_ID, MSG_CONNECT_REQ, 0, 0)
    client_sock.sendto(conn_hdr, server_addr)
    try:
        resp, _ = client_sock.recvfrom(2048)
        h = unpack_header(resp)
        if h and h[1] == MSG_CONNECT_ACK:
            log_event("Handshake success, enter data phase")
    except socket.timeout:
        log_event("Handshake timeout, exit")
        return

    # 读取文件并分块
    with open(file_path, "r", encoding="ascii") as f:
        content = f.read().encode("ascii")
    blocks = []
    pos = 0
    while pos < len(content):
        blen = random.randint(min_len, max_len)
        blk = content[pos:pos+blen]
        blocks.append((pos, pos + len(blk), blk))
        pos += len(blk)

    send_records = []
    sent_pkt_count = 0
    seq = 1

    # 简化GBN：逐个发送，等待ACK再下一个
    while seq <= TOTAL_SEND_PKTS:
        if seq - 1 >= len(blocks):
            payload = b"x" * random.randint(min_len, max_len)
            byte_start = 0
            byte_end = len(payload)
        else:
            byte_start, byte_end, payload = blocks[seq - 1]

        hdr = pack_header(STUDENT_ID, MSG_DATA, seq, len(payload))
        pkt = hdr + payload
        send_ts = time.time()
        client_sock.sendto(pkt, server_addr)
        sent_pkt_count += 1
        log_event(f"Send data seq {seq}, byte range {byte_start}~{byte_end}")
        print(f"第 {seq} 个（第 {byte_start}~{byte_end} 字节）client端已经发送")

        ack_ok = False
        while not ack_ok:
            try:
                resp, _ = client_sock.recvfrom(2048)
                h = unpack_header(resp)
                if h and h[1] == MSG_DATA_ACK and h[2] == seq:
                    rtt_ms = (time.time() - send_ts) * 1000
                    send_records.append({"seq": seq, "rtt": rtt_ms})
                    log_event(f"Recv ACK seq {seq}, RTT={rtt_ms:.2f}ms")
                    print(f"第 {seq} 个（第 {byte_start}~{byte_end} 字节）server端已经收到，RTT是 {rtt_ms:.2f} ms")
                    ack_ok = True
            except socket.timeout:
                log_event(f"Timeout for seq {seq}, retransmit")
                print(f"重传第 {seq} 个（第 {byte_start}~{byte_end}）数据包")
                send_ts = time.time()
                client_sock.sendto(pkt, server_addr)
                sent_pkt_count += 1
        seq += 1

    # 汇总统计 pandas
    df = pd.DataFrame(send_records)
    total_need = TOTAL_SEND_PKTS
    loss_rate = (sent_pkt_count - total_need) / sent_pkt_count * 100

    max_rtt = df["rtt"].max()
    min_rtt = df["rtt"].min()
    avg_rtt = df["rtt"].mean()
    std_rtt = df["rtt"].std()

    print("===== 汇总信息 =====")
    print(f"丢包率: {loss_rate:.2f}%")
    print(f"最大RTT: {max_rtt:.2f} ms")
    print(f"最小RTT: {min_rtt:.2f} ms")
    print(f"平均RTT: {avg_rtt:.2f} ms")
    print(f"RTT标准差: {std_rtt:.2f} ms")
    log_event(f"Summary: loss_rate={loss_rate:.2f}%, maxRTT={max_rtt:.2f}, minRTT={min_rtt:.2f}, avgRTT={avg_rtt:.2f}, stdRTT={std_rtt:.2f}")

if __name__ == "__main__":
    main()