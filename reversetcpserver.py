import socket
import threading
from common import *

LISTEN_PORT = 12345

def handle_client(conn: socket.socket, addr):
    log_event(f"新客户端连接 {addr}")
    try:
        # 等待初始化报文
        pkt = recv_packet(conn)
        if pkt and pkt[0] == TYPE_INIT:
            N = pkt[1]
            log_event(f"收到客户端{addr}初始化报文，总分块 N={N}")
            # 回复Agree
            conn.send(pack_agree())
            log_event(f"向{addr}发送Agree应答")
            # 循环处理N个请求
            for _ in range(N):
                req_pkt = recv_packet(conn)
                if req_pkt[0] == TYPE_REQ:
                    data_bytes = req_pkt[1]
                    # 反转字节对应文本
                    text = data_bytes.decode("ascii")
                    rev_text = text[::-1]
                    rev_bytes = rev_text.encode("ascii")
                    ans_pkt = pack_ans(rev_bytes)
                    conn.send(ans_pkt)
                    log_event(f"处理{addr}数据分片，已反转并发送Answer")
    except Exception as e:
        log_event(f"客户端 {addr} 异常: {e}")
    finally:
        conn.close()
        log_event(f"客户端 {addr} 连接关闭")

def main():
    srv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv_sock.bind(("0.0.0.0", LISTEN_PORT))
    srv_sock.listen(128)
    log_event(f"TCP服务端启动，监听端口 {LISTEN_PORT}，支持多客户端并发")
    while True:
        conn, addr = srv_sock.accept()
        # 新建线程处理单个客户端
        t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        t.start()

if __name__ == "__main__":
    main()