"""Servidor de Nomes (TCP + threads). Protocolo em README.md.

Uma conexão TCP por requisição; cada requisição é uma linha terminada em LF:
    REGISTER <SERVICO> <IP> <PORTA>  -> OK | ERROR <motivo>
    LOOKUP <SERVICO>                 -> FOUND <IP> <PORTA> | NOT_FOUND
"""
import socket
import threading

HOST, PORT = "127.0.0.1", 5000

registry = {}  # SERVICO -> (IP, PORTA)
lock = threading.Lock()


def handle(conn, addr):
    with conn:
        try:
            f = conn.makefile("rw", encoding="utf-8", newline="\n")
            line = f.readline()
            if not line:
                return
            parts = line.strip().split()
            if not parts:
                f.write("ERROR formato invalido\n")
                f.flush()
                return

            cmd = parts[0].upper()
            if cmd == "REGISTER":
                if len(parts) != 4:
                    f.write("ERROR formato invalido\n")
                    f.flush()
                    return
                servico, ip, porta_s = parts[1], parts[2], parts[3]
                try:
                    porta = int(porta_s)
                except ValueError:
                    f.write("ERROR porta invalida\n")
                    f.flush()
                    return
                with lock:
                    if servico in registry:
                        f.write("ERROR servico ja registrado\n")
                    else:
                        registry[servico] = (ip, porta)
                        f.write("OK\n")
                f.flush()
            elif cmd == "LOOKUP":
                if len(parts) != 2:
                    f.write("ERROR formato invalido\n")
                    f.flush()
                    return
                servico = parts[1]
                with lock:
                    entry = registry.get(servico)
                if entry is None:
                    f.write("NOT_FOUND\n")
                else:
                    f.write(f"FOUND {entry[0]} {entry[1]}\n")
                f.flush()
            else:
                f.write("ERROR formato invalido\n")
                f.flush()
        except OSError:
            pass


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen()
        print(f"[naming] ouvindo em {HOST}:{PORT}")
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
