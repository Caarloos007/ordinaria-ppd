# websocket_server.py
# Live ranking broadcast

import asyncio
import json
import websockets
from redis import Redis

redis_client = Redis(host="localhost", port=6379, decode_responses=True)

clients = set()

async def register(ws):
    clients.add(ws)

async def unregister(ws):
    clients.remove(ws)

async def send_updates():

    while True:

        ranking = redis_client.zrevrange(
            "leaderboard",
            0,
            9,
            withscores=True
        )

        payload = json.dumps(ranking)

        dead = []

        for client in clients:
            try:
                await client.send(payload)
            except:
                dead.append(client)

        for d in dead:
            clients.remove(d)

        await asyncio.sleep(1)

async def handler(ws):

    await register(ws)

    try:
        async for _ in ws:
            pass
    finally:
        await unregister(ws)

async def main():

    server = await websockets.serve(
        handler,
        "0.0.0.0",
        8765
    )

    asyncio.create_task(send_updates())

    await server.wait_closed()

asyncio.run(main())