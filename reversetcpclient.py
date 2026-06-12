import sys
import random
import socket
from common import *

def main():
    # 参数：serverIP serverPort filePath Lmin Lmax [seed]
    if len(sys.argv) not in (6,7):
        print("用法：python reversetcpclient.py <IP> <端口> <文件> <Lmin> <Lmax> [随机种子]")
        return
    arg_ip = sys.argv[1]
    arg_port = int(sys.argv[2])
    arg_file = sys.argv[3]
    Lmin = int(sys.argv[4])
    Lmax = int(sys.argv[5])
    seed = None
    if len(sys.argv) ==7:
        seed = int(sys.argv[6])
        random.seed(seed)
    server_addr = (arg_ip, arg_port)

    # 1. 读取完整文件
    with open(arg_file, "r", encoding="ascii") as f:
        full_text = f.read()
    full_bytes = full_text.encode("ascii")
    total_len = len(full_bytes)

    # 2. 预先生成所有分块长度（题目要求先算N再发Init）
    chunks_info = []
    pos = 0
    while pos < total_len:
        remain = total_len - pos
        if remain <= Lmax:
            chunk_len = remain
        else:
            chunk_len = random.randint(Lmin, Lmax)
        chunk_data = full_bytes[pos:pos+chunk_len]
        chunks_info.append( (pos, pos+chunk_len, chunk_data) )
        pos += chunk_len
    N = len(chunks_info)
    log_event(f"预分块完成，总分块 N={N}")

    # 3. 建立TCP连接
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(server_addr)
    log_event(f"连接服务端 {server_addr}")

    # 4. 发送初始化报文
    init_pkt = pack_init(N)
    sock.send(init_pkt)
    log_event(f"发送Initialization报文，N={N}")
    # 接收Agree
    agree_pkt = recv_packet(sock)
    if agree_pkt[0] != TYPE_AGREE:
        log_event("未收到合法Agree，退出")
        sock.close()
        return
    log_event("收到服务端Agree应答，开始传输数据块")

    # 5. 循环发送每个块，收集反转数据
    all_reversed_parts = []
    for idx, (start, end, data) in enumerate(chunks_info, start=1):
        req_pkt = pack_req(data)
        sock.send(req_pkt)
        log_event(f"发送第{idx}块Request，字节区间 {start}~{end}")
        # 接收Answer
        ans_pkt = recv_packet(sock)
        if ans_pkt[0] == TYPE_ANS:
            rev_bytes = ans_pkt[1]
            rev_text = rev_bytes.decode("ascii")
            all_reversed_parts.append(rev_text)
            print(f"第 {idx} 块：反转的文本 {rev_text}")
            log_event(f"收到第{idx}块Answer，反转文本：{rev_text}")

    # 6. 【修复后】原始全文整体反转写入文件，full_text在本函数已定义
    full_reversed_text = full_text[::-1]
    with open("reversed_total.txt", "w", encoding="ascii") as f:
        f.write(full_reversed_text)
    log_event("全部块传输完成，完整原始文件全局反转文件 reversed_total.txt 已生成")
    sock.close()

if __name__ == "__main__":
    main()