import socket
import threading


def handle_client(conn, addr):
    try:
        conn.sendall(b'220 localhost Simple SMTP Debug\r\n')
        while True:
            line = b''
            while not line.endswith(b'\r\n'):
                chunk = conn.recv(1)
                if not chunk:
                    conn.close()
                    return
                line += chunk
            cmd = line.decode().strip()
            if cmd.upper().startswith('EHLO') or cmd.upper().startswith('HELO'):
                conn.sendall(b'250-localhost Hello\r\n250 OK\r\n')
            elif cmd.upper().startswith('STARTTLS'):
                conn.sendall(b'454 TLS not available\r\n')
            elif cmd.upper().startswith('MAIL FROM'):
                conn.sendall(b'250 OK\r\n')
            elif cmd.upper().startswith('RCPT TO'):
                conn.sendall(b'250 OK\r\n')
            elif cmd.upper().startswith('DATA'):
                conn.sendall(b'354 End data with <CR><LF>.<CR><LF>\r\n')
                data_lines = []
                while True:
                    line2 = b''
                    while not line2.endswith(b'\r\n'):
                        chunk = conn.recv(1)
                        if not chunk:
                            conn.close()
                            return
                        line2 += chunk
                    if line2 == b'.\r\n':
                        break
                    data_lines.append(line2.decode(errors='replace'))
                print('\n=== Received message from', addr)
                print(''.join(data_lines))
                conn.sendall(b'250 OK: queued\r\n')
            elif cmd.upper().startswith('QUIT'):
                conn.sendall(b'221 Bye\r\n')
                conn.close()
                return
            else:
                conn.sendall(b'250 OK\r\n')
    except Exception as e:
        try:
            conn.close()
        except Exception:
            pass


def server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', 1025))
    s.listen(5)
    print('Debug SMTP server listening on 127.0.0.1:1025')
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == '__main__':
    server()
