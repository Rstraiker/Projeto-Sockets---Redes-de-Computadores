"""Checagem única: sobe naming/tcp/udp, valida os 3 cenários do client, derruba tudo."""
import os
import socket
import subprocess
import sys
import time

DIR = os.path.dirname(os.path.abspath(__file__))
PY = [sys.executable]


def wait_port(host, port, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.1)
    raise AssertionError(f"porta {host}:{port} nao abriu a tempo")


def lookup(name):
    with socket.create_connection(("127.0.0.1", 5000), timeout=2) as s:
        f = s.makefile("rw", encoding="utf-8", newline="\n")
        f.write(f"LOOKUP {name}\n")
        f.flush()
        return f.readline().strip()


def call_tcp(msg):
    with socket.create_connection(("127.0.0.1", 6000), timeout=2) as s:
        f = s.makefile("rw", encoding="utf-8", newline="\n")
        f.write(msg + "\n")
        f.flush()
        return f.readline().strip()


def call_udp(msg):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2)
        s.sendto((msg + "\n").encode(), ("127.0.0.1", 7000))
        data, _ = s.recvfrom(1024)
        return data.decode().strip()


def main():
    procs = []
    try:
        for script in ("naming_server.py", "tcp_server.py", "udp_server.py"):
            p = subprocess.Popen(
                PY + [os.path.join(DIR, script)],
                cwd=DIR,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            procs.append(p)
            time.sleep(0.5)
            if p.poll() is not None:
                err = p.stderr.read().decode(errors="replace")
                raise AssertionError(f"{script} saiu cedo: {err}")

        wait_port("127.0.0.1", 5000)
        wait_port("127.0.0.1", 6000)
        # UDP: só espera um pouco após o processo seguir vivo
        time.sleep(0.3)

        assert lookup("CALC") == "FOUND 127.0.0.1 6000"
        assert lookup("TEXT") == "FOUND 127.0.0.1 7000"
        assert lookup("SERVICO_FANTASMA") == "NOT_FOUND"
        assert call_tcp("ADD 10 20") == "30"
        assert call_udp("UPPER ola mundo") == "OLA MUNDO"
        print("smoke OK")
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                p.kill()


if __name__ == "__main__":
    main()
