"""Serviço CALC em TCP. Se registra no Servidor de Nomes. Protocolo em README.md.

Uma conexão = uma requisição: recebe uma linha, responde uma linha, fecha.
    ADD <a> <b>\n  -> <resultado>\n   (ou ERROR <motivo>\n)
Operações: ADD, SUB, MUL, DIV.
"""
import socket
import sys
import threading

HOST, PORT = "127.0.0.1", 6000
SERVICE_NAME = "CALC"
NAMING = ("127.0.0.1", 5000)

OPS = {
    "ADD": lambda a, b: a + b,
    "SUB": lambda a, b: a - b,
    "MUL": lambda a, b: a * b,
    "DIV": lambda a, b: a / b,
}


def register():
    try:
        with socket.create_connection(NAMING, timeout=2) as s:
            f = s.makefile("rw", encoding="utf-8", newline="\n")
            f.write(f"REGISTER {SERVICE_NAME} {HOST} {PORT}\n")
            f.flush()
            resp = f.readline().strip()
    except OSError as e:
        print(f"[tcp] falha ao registrar no naming: {e}")
        sys.exit(1)
    if resp != "OK":
        print(f"[tcp] registro recusado: {resp}")
        sys.exit(1)
    print(f"[tcp] registrado como {SERVICE_NAME}")


def handle(conn, addr):
    with conn:
        try:
            f = conn.makefile("rw", encoding="utf-8", newline="\n")
            line = f.readline()
            if not line:
                return
            parts = line.strip().split()
            if len(parts) != 3:
                f.write("ERROR formato invalido\n")
                f.flush()
                return
            op, a_s, b_s = parts[0].upper(), parts[1], parts[2]
            if op not in OPS:
                f.write("ERROR operacao desconhecida\n")
                f.flush()
                return
            try:
                a, b = float(a_s), float(b_s)
            except ValueError:
                f.write("ERROR operando nao numerico\n")
                f.flush()
                return
            if op == "DIV" and b == 0:
                f.write("ERROR divisao por zero\n")
                f.flush()
                return
            result = OPS[op](a, b)
            if result == int(result):
                result = int(result)
            f.write(f"{result}\n")
            f.flush()
        except OSError:
            pass


def main():
    register()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen()
        print(f"[tcp] {SERVICE_NAME} em {HOST}:{PORT}")
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
