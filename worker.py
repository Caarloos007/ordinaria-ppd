# worker.py
# Build/test worker

from kafka import KafkaConsumer, KafkaProducer
import subprocess
import tempfile
import os
import json
import time

consumer = KafkaConsumer(
    "submissions",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda m: json.loads(m.decode()),
    group_id="build-workers"
)

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode()
)

def run_python_tests(code, tests):

    with tempfile.TemporaryDirectory() as tmp:

        main_file = os.path.join(tmp, "solution.py")
        test_file = os.path.join(tmp, "test_solution.py")

        with open(main_file, "w") as f:
            f.write(code)

        with open(test_file, "w") as f:
            f.write(tests)

        start = time.perf_counter()

        result = subprocess.run(
            ["pytest", test_file],
            cwd=tmp,
            capture_output=True,
            text=True,
            timeout=10
        )

        end = time.perf_counter()

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "execution_time": end - start
        }


for message in consumer:

    payload = message.value

    result = run_python_tests(
        payload["code"],
        payload["tests"]
    )

    producer.send(
        "results",
        {
            "submission_id": payload["submission_id"],
            "team_id": payload["team_id"],
            "result": result
        }
    )

    producer.flush()