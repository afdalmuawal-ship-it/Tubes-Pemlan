from fastapi import FastAPI,HTTPException,status,BackgroundTasks
import asyncio
from fastapi import Request
from fastapi.concurrency import run_in_threadpool
from audit_log import LogEntry,MemoryLogTracker
from ai_evaluator import MockAIEvaluator,EvaluationService
import data_access
from fastapi.responses import HTMLResponse
from uuid import uuid4
import business_logic as logic
from business_logic import BusinessValidationError
from schemas import BookingCreate,BookingUpdate,BookingResponse,FeedbackCreate
from resilience_engine import ResilientAIAdapter
from services import BookingFeedbackService
from data_access import tambah_feedback
import json,os,urllib.request
from presentation.handlers import pasang_handler
from presentation.laporan import router as laporan_router
from fastapi.middleware.cors import CORSMiddleware
app=FastAPI(title="Sistem Booking Lapangan Olahraga",description="REST API dan WebSocket booking lapangan.",version="1.0.0")
pasang_handler(app)
app.include_router(laporan_router)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://127.0.0.1:3000").split(","),allow_methods=["GET"])
@app.on_event("startup")
def startup(): logic.seed_lapangan()
tracker=MemoryLogTracker()
@app.middleware("http")
async def audit(request:Request,call_next):
    kode=500
    try:
        respons=await call_next(request); kode=respons.status_code
        return respons
    finally:
      if not request.url.path.startswith("/internal"):
        entry=LogEntry(request.client.host if request.client else "-",request.url.path,kode)
        tracker.record_log(entry)
        await run_in_threadpool(data_access.tambah_audit,entry._asdict())
@app.get("/audit")
def lihat_audit(): return {**tracker.ringkasan(),"riwayat":data_access.ambil_audit()}
@app.post("/evaluasi")
def evaluasi(payload:FeedbackCreate):
    return EvaluationService(MockAIEvaluator()).nilai(payload.teks_feedback)
def booking_aktif(): return sum(b["status"]!="DIBATALKAN" for b in logic.daftar_booking())
def kirim_notifikasi(pesan):
    req=urllib.request.Request(os.getenv("NODE_URL","http://127.0.0.1:3000")+"/notify",
        data=json.dumps({"pesan":pesan}).encode(),headers={"X-Token":os.getenv("SECRET_TOKEN","")})
    try: urllib.request.urlopen(req,timeout=2)
    except OSError: pass
def kabari(tasks,pesan): tasks.add_task(kirim_notifikasi,pesan)
@app.get("/internal/booking-aktif")
def internal_aktif(): return {"jumlah":booking_aktif()}
@app.get("/lapangan")
def get_lapangan(): return logic.daftar_lapangan()
@app.post("/booking",response_model=BookingResponse,status_code=status.HTTP_201_CREATED)
def post_booking(payload:BookingCreate,tasks:BackgroundTasks):
    try:
        d=payload.model_dump()
        d["tanggal"]=d["tanggal"].isoformat()
        d["jam_mulai"]=d["jam_mulai"].strftime("%H:%M")
        d["jam_selesai"]=d["jam_selesai"].strftime("%H:%M")
        hasil=logic.buat_booking(d)
        kabari(tasks,"Booking baru dibuat")
        return hasil
    except BusinessValidationError as e: raise HTTPException(409,str(e))
@app.get("/booking")
def get_bookings(): return logic.daftar_booking()
@app.get("/booking/{booking_id}",response_model=BookingResponse)
def get_booking(booking_id):
    try: return logic.detail_booking(booking_id)
    except BusinessValidationError as e: raise HTTPException(404,str(e))
@app.put("/booking/{booking_id}",response_model=BookingResponse)
def put_booking(booking_id,payload:BookingUpdate,tasks:BackgroundTasks):
    try:
        d=payload.model_dump()
        d["tanggal"]=d["tanggal"].isoformat()
        d["jam_mulai"]=d["jam_mulai"].strftime("%H:%M")
        d["jam_selesai"]=d["jam_selesai"].strftime("%H:%M")
        hasil=logic.ubah_booking(booking_id,d)
        kabari(tasks,"Booking diubah")
        return hasil
    except BusinessValidationError as e: raise HTTPException(409,str(e))
@app.delete("/booking/{booking_id}")
def delete_booking(booking_id,tasks:BackgroundTasks):
    try:
        logic.hapus_booking(booking_id)
        kabari(tasks,"Booking dihapus")
        return {"status":"success","message":"Booking berhasil dihapus."}
    except BusinessValidationError as e: raise HTTPException(404,str(e))
@app.post("/booking/{booking_id}/bayar")
def pay_booking(booking_id,tasks:BackgroundTasks):
    try: logic.detail_booking(booking_id)
    except BusinessValidationError as e: raise HTTPException(404,str(e))
    try: hasil=logic.proses_pembayaran(booking_id)
    except BusinessValidationError as e: raise HTTPException(409,str(e))
    kabari(tasks,"Booking dibayar")
    return hasil
@app.post("/booking/{booking_id}/batalkan")
def cancel_booking(booking_id,tasks:BackgroundTasks):
    try: hasil=logic.batalkan_booking(booking_id)
    except BusinessValidationError as e: raise HTTPException(404,str(e))
    kabari(tasks,"Booking dibatalkan")
    return hasil
@app.post("/feedback/analisis")
def feedback(payload:FeedbackCreate):
    try: logic.detail_booking(payload.booking_id)
    except BusinessValidationError as e: raise HTTPException(404,str(e))
    result=BookingFeedbackService(ResilientAIAdapter()).proses_feedback(payload.booking_id,payload.teks_feedback)
    tambah_feedback({"id":str(uuid4()),"teks_feedback":payload.teks_feedback,**result})
    return result
@app.get("/",response_class=HTMLResponse)
def home():
    return """<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Booking Lapangan - WebSocket</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:32px 16px;background:#f8fafc;color:#1e293b;font-family:"Segoe UI",system-ui,sans-serif;font-size:14px}
.card{max-width:520px;margin:0 auto 20px;background:#fff;border-radius:12px;padding:20px;box-shadow:0 4px 14px rgba(15,23,42,.1)}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;border-bottom:1px solid #e2e8f0;padding-bottom:14px}
h1,h2{margin:0;font-size:18px;color:#0f172a}header p{margin:4px 0 0;font-size:13px;color:#475569}
#status{padding:6px 12px;border-radius:99px;background:#dc2626;color:#fff;font-size:12px;font-weight:600;white-space:nowrap}#status.on{background:#16a34a}
.box{margin:14px 0;height:250px;overflow-y:auto;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:10px}
.msg{width:fit-content;max-width:100%;overflow-wrap:anywhere;background:#fff;border:1px solid #cbd5e1;border-radius:8px;padding:8px 10px;margin-bottom:8px}
.row{display:flex;gap:8px}input,select{width:100%;min-width:0;padding:10px;border:1px solid #cbd5e1;border-radius:8px;font:inherit;background:#fff}
button{padding:10px 16px;border:0;border-radius:8px;background:#2563eb;color:#fff;font:inherit;font-weight:600;cursor:pointer}button:disabled{opacity:.5;cursor:default}
#f{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0}#f .full{grid-column:1/-1}
.item{border:1px solid #cbd5e1;border-radius:8px;padding:10px;margin-top:8px}.item button{margin:8px 8px 0 0;padding:6px 12px;font-size:12px}
.note{color:#b91c1c;margin:8px 0 0}nav{text-align:center}a{color:#2563eb}
</style></head><body>
<main class="card"><header><div><h1>Booking Lapangan Real-Time</h1><p>Pengguna Online: <span id="online">0</span></p><p>Ping: <span id="ping">-</span></p></div><span id="status">Terputus</span></header>
<div class="box" id="log" aria-live="polite"></div>
<form class="row" id="chat"><input id="text" placeholder="Ketik pesan ke server..." autocomplete="off" required><button id="send" disabled>Kirim</button></form></main>
<section class="card"><h2>Buat Booking</h2><form id="f"><input class="full" name="nama_pemesan" placeholder="Nama pemesan" required minlength="3">
<select class="full" name="lapangan_id" id="field"></select><input class="full" type="date" name="tanggal" required>
<input type="time" name="jam_mulai" aria-label="Jam mulai" required><input type="time" name="jam_selesai" aria-label="Jam selesai" required><button class="full">Booking</button></form>
<p class="note" id="result" role="alert"></p><h2>Daftar Booking</h2><div id="list"></div></section>
<nav><a href="/dashboard">Dashboard</a> | <a href="/docs">Swagger UI</a> | <a id="csr">CSR</a> | <a id="ssr">SSR</a></nav>
<script>
const $=id=>document.getElementById(id);
const clientId='web_'+Math.random().toString(36).slice(2,8);
let ws;
function el(tag,cls,text){const e=document.createElement(tag);e.className=cls;e.textContent=text;return e}
function log(text){const box=$('log');box.appendChild(el('div','msg','['+new Date().toLocaleTimeString('id-ID')+'] '+text));while(box.children.length>100)box.firstChild.remove();box.scrollTop=box.scrollHeight}
function setOnline(on){$('status').textContent=on?'Terhubung (WS)':'Terputus';$('status').className=on?'on':'';$('send').disabled=!on;if(!on){$('online').textContent='0';$('ping').textContent='-'}}
function connect(){
 ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.hostname+':3000/ws/'+clientId);
 ws.onopen=()=>{setOnline(true);load()};
 ws.onclose=()=>{setOnline(false);setTimeout(connect,3000)};
 ws.onmessage=e=>{const d=JSON.parse(e.data);
  if(d.total!==undefined)$('online').textContent=d.total;
  if(d.action==='PONG')$('ping').textContent=Math.round(Date.now()-d.time)+' ms';
  else if(d.event==='USER_JOINED')log('SERVER: '+d.client_id+' bergabung');
  else if(d.event==='USER_LEFT')log('SERVER: '+d.client_id+' keluar');
  else if(d.event==='CHAT_MESSAGE')log(d.sender+': '+d.text);
  else if(d.event==='MONITORING')log('MONITORING: Booking aktif saat ini '+d.booking_aktif);
  else if(d.event==='BOOKING_UPDATE'){log('BOOKING: '+(d.pesan||'Data booking diperbarui'));load()}
 };
}
setInterval(()=>{if(ws.readyState===WebSocket.OPEN)ws.send(JSON.stringify({action:'PING',time:Date.now()}))},3000);
$('chat').onsubmit=e=>{e.preventDefault();if(ws.readyState!==WebSocket.OPEN)return;ws.send(JSON.stringify({action:'BROADCAST_CHAT',text:$('text').value}));$('text').value=''};
async function send(url,options){
 const r=await fetch(url,options),d=await r.json();
 $('result').textContent=r.ok?'':(typeof d.detail==='string'?d.detail:'Data tidak valid. Periksa isian Anda.');
 load();return r.ok;
}
function action(label,url){const b=el('button','',label);b.onclick=()=>send(url,{method:'POST'});return b}
async function load(){
 const data=await (await fetch('/booking')).json();
 $('list').replaceChildren(...(data.length?data.map(x=>{
  const item=el('div','item',x.nama_pemesan+' | '+x.lapangan_id+' | '+x.tanggal+' '+x.jam_mulai+'-'+x.jam_selesai+' | Rp'+x.total_harga+' | '+x.status);
  if(x.status!=='DIBATALKAN'){const row=el('div','','');if(x.status!=='TERKONFIRMASI')row.append(action('Bayar simulasi','/booking/'+x.id+'/bayar'));row.append(action('Batalkan','/booking/'+x.id+'/batalkan'));item.append(row)}
  return item}):[el('p','','Belum ada booking.')]));
}
async function fields(){const d=await (await fetch('/lapangan')).json();d.forEach(x=>{const o=el('option','',x.nama+' - Rp'+x.harga_per_jam+'/jam');o.value=x.id;$('field').appendChild(o)})}
$('f').onsubmit=async e=>{e.preventDefault();const form=e.target;await send('/booking',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(form)))})};
for(const n of ['csr','ssr'])$(n).href='http://'+location.hostname+':3000/'+n;
fields();load();connect();
</script></body></html>"""
@app.get("/api/lapangan")
def api_lapangan(): return logic.daftar_lapangan()
