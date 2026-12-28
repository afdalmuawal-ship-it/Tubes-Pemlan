from collections import Counter
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
import business_logic as logic

router = APIRouter()

@router.get("/api/laporan")
def laporan():
    data = logic.daftar_booking()
    lunas = [b for b in data if b["status"] == "TERKONFIRMASI"]
    nama = {x["id"]: x["nama"] for x in logic.daftar_lapangan()}
    return {"total_booking": len(data), "per_status": Counter(b["status"] for b in data),
            "pendapatan": sum(b["total_harga"] for b in lunas),
            "per_lapangan": Counter(nama[b["lapangan_id"]] for b in data if b["status"] != "DIBATALKAN")}

@router.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dashboard dan Laporan</title>
<style>body{margin:0;padding:32px 16px;background:#f8fafc;color:#1e293b;font-family:"Segoe UI",system-ui,sans-serif}main{max-width:520px;margin:auto;background:#fff;border-radius:12px;padding:20px;box-shadow:0 4px 14px rgba(15,23,42,.1)}h1,h2{font-size:18px}td{border:1px solid #cbd5e1;padding:8px}table{width:100%;border-collapse:collapse}a{color:#2563eb}</style></head><body><main>
<h1>Dashboard dan Laporan</h1><div id="isi">Memuat...</div><p><a href="/">Kembali</a></p></main><script>
const el=(t,x)=>{const e=document.createElement(t);e.textContent=x;return e};
function tabel(judul,obj){const t=el('table','');for(const [k,v] of Object.entries(obj)){const r=t.insertRow();r.insertCell().textContent=k;r.insertCell().textContent=v}isi.append(el('h2',judul),t)}
fetch('/api/laporan').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{isi.textContent='';tabel('Ringkasan',{'Total booking':d.total_booking,'Pendapatan':'Rp'+d.pendapatan.toLocaleString('id-ID')});tabel('Per status',d.per_status);tabel('Booking aktif per lapangan',d.per_lapangan)}).catch(()=>{isi.textContent='Gagal memuat laporan.'});
</script></body></html>"""
