"""Benchmark TCP x UDP: repete as chamadas do client.py e calcula estatisticas.

Mede exatamente como o client.py: o tempo de call_tcp / call_udp (para o TCP inclui
handshake e encerramento; a consulta ao Servidor de Nomes NAO entra).

Uso (na pasta do projeto, com client.py ao lado):
    py -3 benchmark.py                 # sobe naming/tcp/udp sozinho, roda e derruba
    py -3 benchmark.py --no-servers    # usa servidores que voce ja deixou rodando
    py -3 benchmark.py -n 500          # numero de repeticoes (padrao 200)
"""
import argparse
import csv
import os
import socket
import statistics
import subprocess
import sys
import time

import client  # reaproveita resolve_service, call_tcp e call_udp

DIR = os.path.dirname(os.path.abspath(__file__))


def wait_port(port, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"porta {port} nao abriu")


def start_servers():
    procs = []
    for script in ("naming_server.py", "tcp_server.py", "udp_server.py"):
        procs.append(subprocess.Popen([sys.executable, os.path.join(DIR, script)],
                                      cwd=DIR, stdout=subprocess.DEVNULL))
        time.sleep(0.5)
    wait_port(5000)
    wait_port(6000)
    time.sleep(0.3)
    return procs


def timed(fn, *args):
    t0 = time.perf_counter()
    resp = fn(*args)
    return time.perf_counter() - t0, resp


def stats(name, xs):
    xs_ms = sorted(x * 1000 for x in xs)
    p95 = xs_ms[int(0.95 * (len(xs_ms) - 1))]
    return (f"{name:<4} n={len(xs_ms):<4} media={statistics.mean(xs_ms):8.3f} ms  "
            f"mediana={statistics.median(xs_ms):8.3f} ms  desvio={statistics.stdev(xs_ms):7.3f} ms  "
            f"min={xs_ms[0]:7.3f}  p95={p95:7.3f}  max={xs_ms[-1]:8.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=200, help="repeticoes (alem da 1a, descartada)")
    ap.add_argument("--no-servers", action="store_true")
    ap.add_argument("--csv", default="benchmark_resultados.csv")
    args = ap.parse_args()

    procs = [] if args.no_servers else start_servers()
    try:
        calc = client.resolve_service("CALC")
        text = client.resolve_service("TEXT")
        if calc is None or text is None:
            sys.exit("CALC/TEXT nao encontrados no naming (ele esta rodando?)")

        rows = []  # (execucao, tcp_s, udp_s)
        for i in range(args.n + 1):  # i == 0 e a 1a execucao (fria)
            t_tcp, r1 = timed(client.call_tcp, *calc, "ADD 10 20")
            t_udp, r2 = timed(client.call_udp, *text, "UPPER ola mundo")
            assert r1 == "30" and r2 == "OLA MUNDO", (r1, r2)
            rows.append((i, t_tcp, t_udp))

        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["execucao", "tcp_s", "udp_s"])
            w.writerows(rows)

        first, rest = rows[0], rows[1:]
        tcp = [r[1] for r in rest]
        udp = [r[2] for r in rest]
        print(f"1a execucao (fria, descartada): TCP={first[1]*1000:.3f} ms  UDP={first[2]*1000:.3f} ms")
        print(f"--- {len(rest)} execucoes seguintes ---")
        print(stats("TCP", tcp))
        print(stats("UDP", udp))
        print(f"razao TCP/UDP (medias): {statistics.mean(tcp)/statistics.mean(udp):.1f}x")
        print(f"amostras salvas em {args.csv}")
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