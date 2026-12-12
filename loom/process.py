import os
import resource
import sys
import threading
import time
from pathlib import Path


def resources():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    facts = dict(
        pid=os.getpid(),
        cpu_ms=round(time.process_time() * 1000, 2),
        peak_kib=int(usage.ru_maxrss / (1024 if sys.platform == "darwin" else 1)),
        threads=threading.active_count(),
    )
    try:
        fields = Path("/proc/self/io").read_text().splitlines()
        io = {key: int(value) for key, value in (field.split(":") for field in fields)}
        facts.update(
            read_calls=io.get("syscr"),
            disk_bytes=io.get("read_bytes"),
            read_chars=io.get("rchar"),
        )
        facts["resident_kib"] = (
            int(Path("/proc/self/statm").read_text().split()[1])
            * os.sysconf("SC_PAGE_SIZE")
            // 1024
        )
    except (OSError, ValueError, IndexError):
        pass
    return facts
