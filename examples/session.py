from contextlib import contextmanager
from threading import Thread

from loom.transport import Server

from .client import Client


@contextmanager
def temporary_service():
    with Server(("127.0.0.1", 0)) as service:
        thread = Thread(target=service.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        try:
            yield Client("http://127.0.0.1:" + str(service.server_port))
        finally:
            service.shutdown()
            thread.join()
