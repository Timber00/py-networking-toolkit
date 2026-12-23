import socket
import argparse
import logging as l

l.basicConfig(
    level=l.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

parser = argparse.ArgumentParser(description="simple TCP relay")
parser.add_argument("lport", type=int, default=1337, help="port to be opened")
parser.add_argument("rhost", default="127.0.0.1", help="Host to be forwarded to")
parser.add_argument("rport", type=int, help="port to be opened")

args = parser.parse_args()

def start_listener():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            l.info("[+] Initialized Socket")
            s.bind(("0.0.0.0", args.lport))
            l.info(f"[+] Bound to {"0.0.0.0"}:{args.lport}")
            while True:
                s.listen(1)
                conn, addr = s.accept()
                with conn:
                    handle_conn(conn, addr)

def handle_conn(conn, addr):
    l.info(f"[*] Connection recieved from {addr[0]}")
    while True:
        data = conn.recv(1024)
        if not data: break
        l.info(f"{addr[0]}: {data.decode("utf-8")}")
    conn.close()
    l.fatal(f"Connection Closed with {addr[0]}")

def relay_traffic():
    

def main():
       start_listener()

        

if __name__ == "__main__":
    main()