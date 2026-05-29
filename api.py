# api.py
# FastAPI ingestion service

from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from kafka import KafkaProducer
import json
import uuid
import time

app = FastAPI()

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode()
)

class Submission(BaseModel):
    team_id: str
    language: str
    code: str
    tests: str


@app.post("/submit")
async def submit(payload: Submission):

    submission_id = str(uuid.uuid4())

    event = {
        "submission_id": submission_id,
        "team_id": payload.team_id,
        "language": payload.language,
        "code": payload.code,
        "tests": payload.tests,
        "timestamp": time.time()
    }

    producer.send("submissions", event)
    producer.flush()

    return {
        "status": "queued",
        "submission_id": submission_id
    }