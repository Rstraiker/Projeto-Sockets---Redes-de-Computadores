"""Serviço TEXT em UDP. Se registra no Servidor de Nomes (via TCP). Protocolo em README.md.

Um datagrama = uma requisição = uma resposta:
    UPPER <texto>\n  -> <texto em maiúsculas>\n   (ou ERROR <motivo>\n)
    LOWER <texto>\n  -> <texto em minúsculas>\n
"""
import socket
import sys

HOST, PORT = "127.0.0.1", 7000
SERVICE_NAME = "TEXT"
NAMING = ("127.0.0.1", 5000)


def register():
    try:
        with socket.create_connection(NAMING, timeout=2) as s:
            f = s.makefile("rw", encoding="utf-8", newline="\n")
            f.write(f"REGISTER {SERVICE_NAME} {HOST} {PORT}\n")
            f.flush()
            resp = f.readline().strip()
    except OSError as e:
        print(f"[udp] falha ao registrar no naming: {e}")
        sys.exit(1)
    if resp != "OK":
        print(f"[udp] registro recusado: {resp}")
        sys.exit(1)
    print(f"[udp] registrado como {SERVICE_NAME}")


def process(line):
    line = line.strip()
    if not line:
        return "ERROR formato invalido"
    parts = line.split(" ", 1)
    op = parts[0].upper()
    if op not in ("UPPER", "LOWER"):
        return "ERROR operacao desconhecida"
    if len(parts) < 2 or not parts[1].strip():
        return "ERROR texto vazio"
    text = parts[1]
    if op == "UPPER":
        return text.upper()
    return text.lower()


def main():
    register()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as srv:
        srv.bind((HOST, PORT))
        print(f"[udp] {SERVICE_NAME} em {HOST}:{PORT}")
        while True:
            data, addr = srv.recvfrom(1024)
            try:
                line = data.decode("utf-8")
            except UnicodeDecodeError:
                resp = "ERROR encoding invalido\n"
            else:
                resp = process(line) + "\n"
            srv.sendto(resp.encode("utf-8"), addr)


if __name__ == "__main__":
    main()
