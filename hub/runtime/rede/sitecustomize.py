"""Bloqueio de rede dos testes no Python. Entra pelo PYTHONPATH da execução. Ver rede.cjs."""
import json
import os
import re
import sys

_LOCAL = re.compile(r"^(?:::ffff:)?127\.\d+\.\d+\.\d+$|^(?:localhost|::1|)$")


class RedeBloqueada(OSError):
    pass


def _refuse(kind, host):
    run = os.environ.get("FORJA_RUN")
    if run:
        try:
            with open(os.path.join(run, "logs", "rede.log"), "a", encoding="utf-8") as log:
                log.write(json.dumps({"processo": "python", "tipo": kind, "destino": str(host)}) + "\n")
        except OSError:
            pass
    raise RedeBloqueada(f"REDE_BLOQUEADA: rede externa bloqueada nos testes: {kind} {host}")


def _check(kind, host):
    if isinstance(host, (bytes, bytearray)):
        host = bytes(host).decode("ascii", "replace")
    if host is not None and not _LOCAL.match(str(host).lower()):
        _refuse(kind, host)


def _audit(event, args):
    if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
        address = args[1]
        if isinstance(address, tuple) and address:
            _check("tcp" if event == "socket.connect" else "udp", address[0])
    elif event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        # socket.gethostname() local passa: servidores HTTP perguntam o próprio nome.
        _check("dns", args[0])
    elif event == "socket.getnameinfo":
        _check("dns", args[0][0])


sys.addaudithook(_audit)


# No Windows o asyncio conecta por ConnectEx, sem evento de auditoria.
class _Asyncio:
    @staticmethod
    def find_spec(name, path=None, target=None):
        if name != "asyncio.windows_events":
            return None
        sys.meta_path.remove(_Asyncio)
        import importlib.util
        spec = importlib.util.find_spec(name)
        run = spec.loader.exec_module

        def exec_module(module):
            run(module)
            for method, kind in (("connect", "tcp"), ("sendto", "udp")):
                original = getattr(module.IocpProactor, method)

                def guarded(self, conn, *args, _original=original, _kind=kind, **kw):
                    address = args[-1] if args else None
                    if isinstance(address, tuple) and address:
                        _check(_kind, address[0])
                    return _original(self, conn, *args, **kw)
                setattr(module.IocpProactor, method, guarded)
        spec.loader.exec_module = exec_module
        return spec


if sys.platform == "win32":
    sys.meta_path.insert(0, _Asyncio)
