PY ?= python

.PHONY: run-naming run-tcp run-udp run-client run-all

run-naming:
	$(PY) naming_server.py

run-tcp:
	$(PY) tcp_server.py

run-udp:
	$(PY) udp_server.py

run-client:
	$(PY) client.py

# Unix/Git Bash/WSL: sobe servidores em background e roda o cliente.
# No PowerShell puro use os alvos acima em terminais separados.
run-all:
	$(PY) naming_server.py &
	sleep 1
	$(PY) tcp_server.py &
	$(PY) udp_server.py &
	sleep 1
	$(PY) client.py
