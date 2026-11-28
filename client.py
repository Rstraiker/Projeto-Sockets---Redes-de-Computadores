"""Cliente: consulta o Servidor de Nomes e usa CALC (TCP), TEXT (UDP) e um serviço inexistente.

Protocolo em README.md.
"""
import socket
import time

NAMING = ("127.0.0.1", 5000)


def resolve_service(service_name):
    """Retorna (ip, porta) ou None se o serviço não existir / naming indisponível."""
    try:
        with socket.create_connection(NAMING, timeout=2) as s:
            f = s.makefile("rw", encoding="utf-8", newline="\n")
            f.write(f"LOOKUP {service_name}\n")
            f.flush()
            resp = f.readline().strip()
    except OSError as e:
        print(f"erro ao consultar naming: {e}")
        return None

    if resp == "NOT_FOUND" or resp.startswith("ERROR"):
        return None
    parts = resp.split()
    if len(parts) != 3 or parts[0] != "FOUND":
        print(f"resposta inesperada do naming: {resp}")
        return None
    try:
        return parts[1], int(parts[2])
    except ValueError:
        print(f"porta invalida na resposta: {resp}")
        return None


def call_tcp(ip, porta, msg):
    with socket.create_connection((ip, porta), timeout=2) as s:
        f = s.makefile("rw", encoding="utf-8", newline="\n")
        f.write(msg + "\n")
        f.flush()
        return f.readline().strip()


def call_udp(ip, porta, msg):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2)
        s.sendto((msg + "\n").encode("utf-8"), (ip, porta))
        data, _ = s.recvfrom(1024)
        return data.decode("utf-8").strip()


def main():
    # Cenário TCP
    print("--- CALC (TCP) ---")
    dest = resolve_service("CALC")
    if dest is None:
        print("serviço CALC não encontrado")
    else:
        t0 = time.perf_counter()
        try:
            resp = call_tcp(*dest, "ADD 10 20")
        except OSError as e:
            print(f"erro TCP: {e}")
        else:
            t1 = time.perf_counter()
            print(f"resposta: {resp}")
            print(f"tempo: {t1 - t0:.6f}s")

    # Cenário UDP
    print("--- TEXT (UDP) ---")
    dest = resolve_service("TEXT")
    if dest is None:
        print("serviço TEXT não encontrado")
    else:
        t0 = time.perf_counter()
        try:
            resp = call_udp(*dest, "UPPER ola mundo")
        except OSError as e:
            print(f"erro UDP: {e}")
        else:
            t1 = time.perf_counter()
            print(f"resposta: {resp}")
            print(f"tempo: {t1 - t0:.6f}s")

    # Cenário serviço inexistente
    print("--- SERVICO_FANTASMA ---")
    dest = resolve_service("SERVICO_FANTASMA")
    if dest is None:
        print("serviço SERVICO_FANTASMA não encontrado")
    else:
        print(f"inesperado: {dest}")


if __name__ == "__main__":
    main()
