import asyncio
import sys
import time

import aiohttp

BASE = f"http://127.0.0.1:{sys.argv[1]}/api/v2"
START = time.monotonic()


def say(*words):
    print("OUT", f"{time.monotonic() - START:6.2f}", *words, flush=True)


async def main():
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(20)) as http:

        async def call(method, path, **json):
            async with http.request(method, BASE + path, json=json or None) as reply:
                body = await reply.json() if reply.content_type == "application/json" else await reply.text()
                if reply.status >= 400:
                    say(method, path, reply.status, str(body)[:600])
                return body

        for _ in range(120):
            try:
                devices = await call("GET", "/audio/devices")
                break
            except aiohttp.ClientError:
                await asyncio.sleep(0.5)
        say("inputs", [d["name"] for d in devices["items"]], "chosen", devices["chosen_id"], "state", devices["state"])
        if not (await call("GET", "/virtuals")):
            await call("POST", "/devices", type="dummy", config={"name": "Trial", "pixel_count": 64})
        [virtual] = [v["id"] for v in (await call("GET", "/virtuals"))][:1]
        await call("PUT", f"/virtuals/{virtual}/effect", type="energy", config={})
        for _ in range(int(sys.argv[2])):
            await asyncio.sleep(2)
            devices = await call("GET", "/audio/devices")
            active = [d["name"] for d in devices["items"] if d["id"] == devices["active_id"]]
            levels = []
            async with http.ws_connect(BASE + "/websocket") as ws:
                await ws.send_json({"id": 1, "type": "subscribe_audio_level"})
                end = time.monotonic() + 1.5
                while (left := end - time.monotonic()) > 0:
                    try:
                        message = await ws.receive_json(timeout=left)
                    except (asyncio.TimeoutError, TypeError):
                        break
                    if "level" in message:
                        levels.append(message["level"])
            say("active", active, "state", devices["state"], "reason", devices["reason"], "levels", levels[-6:])


asyncio.run(main())
