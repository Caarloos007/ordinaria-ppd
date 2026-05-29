# benchmark_sync.py
# Architecture A vs B benchmark using perf_counter

import time
from concurrent.futures import ThreadPoolExecutor

SUBMISSIONS = 1000

def sync_processing():

    time.sleep(0.01)

def architecture_sync():

    start = time.perf_counter()

    for _ in range(SUBMISSIONS):
        sync_processing()

    end = time.perf_counter()

    return end - start

def architecture_async():

    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=100) as ex:
        futures = [
            ex.submit(sync_processing)
            for _ in range(SUBMISSIONS)
        ]

        for f in futures:
            f.result()

    end = time.perf_counter()

    return end - start

sync_time = architecture_sync()
async_time = architecture_async()

print(f"SYNC TIME:  {sync_time:.2f}s")
print(f"ASYNC TIME: {async_time:.2f}s")