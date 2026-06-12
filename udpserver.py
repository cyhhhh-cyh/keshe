import socket
import random
from common import *

def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind(("0.0.0.0", 12345))
    log_event("UDP Server started on 0.0.0.0:12345")

    client_addr = None
    connected = False

    while True:
        data, addr = server_sock.recvfrom(2048)
        header_info = unpack_header(data)
        if header_info is None:
            continue
        sid, mtype, seq, dlen = header_info

        if mtype == MSG_CONNECT_REQ:
            log_event(f"Received ConnectReq from {addr}, StudentID={sid}")
            if not verify_student_id(sid):
                log_event("StudentID invalid, reject connection")
                continue
            client_addr = addr
            connected = True
            ack_header = pack_header(sid, MSG_CONNECT_ACK, 0, 0)
            server_sock.sendto(ack_header, addr)
            log_event("Send ConnectAck, handshake complete")

        elif mtype == MSG_DATA and connected and addr == client_addr:
            # 模拟随机丢包
            r = random.random()
            if r < LOSS_PROB:
                log_event(f"Simulate loss for data seq {seq}, drop pkt")
                continue
            log_event(f"Received data packet seq {seq}, len={dlen}")
            # 发送确认
            ack_header = pack_header(sid, MSG_DATA_ACK, seq, 0)
            server_sock.sendto(ack_header, addr)
            log_event(f"Send ACK for seq {seq}")

if __name__ == "__main__":
    main()