# leaderboard.py
# Redis leaderboard updater

from kafka import KafkaConsumer
from redis import Redis
import json

redis_client = Redis(host="localhost", port=6379, decode_responses=True)

consumer = KafkaConsumer(
    "results",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda m: json.loads(m.decode()),
    group_id="leaderboard-workers"
)

for message in consumer:

    payload = message.value

    team_id = payload["team_id"]

    if payload["result"]["success"]:
        redis_client.zincrby(
            "leaderboard",
            100,
            team_id
        )

    ranking = redis_client.zrevrange(
        "leaderboard",
        0,
        9,
        withscores=True
    )

    print("\nTOP 10\n")
    for idx, row in enumerate(ranking, start=1):
        print(idx, row)