"""A small client of the Agent Client Protocol, which starts an adapter as Jupyter AI does."""

import asyncio
import json
import sys


class Client:
    def __init__(self, process):
        self.process = process
        self.updates = []
        self.requests = 0

    @classmethod
    async def start(cls, command, env, cwd):
        process = await asyncio.create_subprocess_exec(
            command,
            stdin=-1,
            stdout=-1,
            stderr=sys.stderr.fileno(),
            env=env,
            cwd=cwd,
            limit=50 * 1024 * 1024,
        )
        return cls(process)

    async def send(self, message):
        self.process.stdin.write(
            (json.dumps({"jsonrpc": "2.0", **message}) + "\n").encode()
        )
        await self.process.stdin.drain()

    async def call(self, method, params):
        self.requests += 1
        number = self.requests
        await self.send({"id": number, "method": method, "params": params})
        while line := await asyncio.wait_for(self.process.stdout.readline(), 120):
            message = json.loads(line)
            if message.get("method") == "session/update":
                self.updates.append(message["params"]["update"])
            elif message.get("method") == "session/request_permission":
                option = message["params"]["options"][0]["optionId"]
                await self.send(
                    {
                        "id": message["id"],
                        "result": {
                            "outcome": {"outcome": "selected", "optionId": option}
                        },
                    }
                )
            elif message.get("id") == number:
                return message
        raise RuntimeError(f"The adapter exited with code {await self.process.wait()}")

    async def initialize(self):
        files = {"readTextFile": True, "writeTextFile": True}
        return await self.call(
            "initialize", {"protocolVersion": 1, "clientCapabilities": {"fs": files}}
        )

    async def stop(self):
        self.process.stdin.close()
        try:
            await asyncio.wait_for(self.process.wait(), 10)
        except TimeoutError:
            self.process.kill()
            await self.process.wait()
