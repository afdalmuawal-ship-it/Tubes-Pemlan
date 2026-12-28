import asyncio,websockets,json,time
async def run_client(client_id):
    uri=f"ws://127.0.0.1:3000/ws/{client_id}"
    print(f"[*] Menghubungi endpoint: {uri}")
    async with websockets.connect(uri) as ws:
        print(f"[+] Berhasil terkoneksi sebagai '{client_id}'.")
        async def heartbeat():
            while True:
                await asyncio.sleep(3)
                await ws.send(json.dumps({"action":"PING","time":time.time()}))
        task=asyncio.create_task(heartbeat())
        try:
            while True: print("<- [DITERIMA]",await ws.recv())
        finally: task.cancel()
if __name__=="__main__": asyncio.run(run_client("pengguna_booking_001"))
