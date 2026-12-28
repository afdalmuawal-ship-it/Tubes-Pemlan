from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict
import asyncio
import json
router=APIRouter()
class ConnectionManager:
    def __init__(self): self.active_connections: Dict[str,WebSocket]={}
    async def connect(self,client_id,websocket):
        await websocket.accept(); self.active_connections[client_id]=websocket
        await self.broadcast({"event":"USER_JOINED","client_id":client_id,"total":len(self.active_connections)})
    def disconnect(self,client_id): self.active_connections.pop(client_id,None)
    async def send_personal(self,client_id,message):
        if client_id in self.active_connections: await self.active_connections[client_id].send_text(json.dumps(message))
    async def broadcast(self,message):
        stale=[]
        for cid,ws in list(self.active_connections.items()):
            try: await ws.send_text(json.dumps(message))
            except Exception: stale.append(cid)
        for cid in stale: self.disconnect(cid)
manager=ConnectionManager()
async def monitoring(hitung_booking_aktif,jeda=5):
    # Server push berkala tanpa didahului request dari client.
    while True:
        await asyncio.sleep(jeda)
        await manager.broadcast({"event":"MONITORING","booking_aktif":hitung_booking_aktif()})
@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket:WebSocket,client_id:str):
    await manager.connect(client_id,websocket)
    try:
        while True:
            data=json.loads(await websocket.receive_text())
            if data.get("action")=="PING":
                await manager.send_personal(client_id,{"action":"PONG","time":data.get("time")})
            elif data.get("action")=="BROADCAST_CHAT":
                await manager.broadcast({"event":"CHAT_MESSAGE","sender":client_id,"text":data.get("text")})
            elif data.get("action")=="BOOKING_UPDATE":
                await manager.broadcast({"event":"BOOKING_UPDATE","client_id":client_id,"booking":data.get("booking")})
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        await manager.broadcast({"event":"USER_LEFT","client_id":client_id,"total":len(manager.active_connections)})
