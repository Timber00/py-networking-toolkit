import socket
import argparse
import logging as l
import threading

l.basicConfig(
    level=l.INFO,
    format="[+%(levelname)s] %(message)s"
)

parser = argparse.ArgumentParser(description="simple TCP relay")
parser.add_argument("lport", type=int, help="port to be opened")
parser.add_argument("rhost", help="Host to be forwarded to")
parser.add_argument("rport", type=int, help="port to be opened")

args = parser.parse_args()

source_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)



def start_listener():
        with source_sock as source:
            source.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            l.info("[+] Initialized source Socket")

            try:
                source.bind(("0.0.0.0", args.lport))
            except OSError as e: 
                l.fatal(e)
                return

            
            l.info(f"[+] Bound to 0.0.0.0:{args.lport}")
            source.listen(1)
            while True:
                conn, addr = source.accept()
                dest_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  
                l.info(f"[*] Connection recieved from {addr[0]}")
                with conn, dest_sock:
                    try: 
                        dest_sock.connect((args.rhost, args.rport))
                    except OSError as e:
                        l.fatal(e)
                        return 
                    threads = []
                    t_out = threading.Thread(target=relay_outbound, args=(conn, dest_sock))
                    t_in = threading.Thread(target=relay_inbound, args=(conn, dest_sock))
                    threads.append(t_out)
                    threads.append(t_in)
                    for t in threads:
                        t.start()
                    for t in threads:
                        t.join()

def relay_outbound(conn, dest_sock):
    ## relay traffic client -> server   
    while True:
        try:
            data = conn.recv(1024)
            if not data: break 
            
            dest_sock.sendall(data)
        except OSError as e:
            l.fatal(e)
            return

    l.info("Connection Closed by peer")

def relay_inbound(conn, dest_sock):
    ## relay traffic server -> client
    while True: 
        try:
            data = dest_sock.recv(1024)
            if not data: break
            conn.sendall(data)
        except OSError as e:
            l.fatal(e)
            return
    l.info("Connection Closed by peer")

if __name__ == "__main__":
    start_listener()