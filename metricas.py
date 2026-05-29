# metrics_example.py
# Throughput metrics

import time
import statistics

times = []

for _ in range(1000):

    start = time.perf_counter()

    time.sleep(0.002)

    end = time.perf_counter()

    times.append(end - start)

avg = statistics.mean(times)
p95 = sorted(times)[int(len(times) * 0.95)]

print(f"AVG LATENCY: {avg*1000:.2f} ms")
print(f"P95 LATENCY: {p95*1000:.2f} ms")