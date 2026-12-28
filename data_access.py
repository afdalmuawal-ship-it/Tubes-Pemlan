import json, os, threading
from pathlib import Path
from database import lapangan, booking, feedback

# Booking dan feedback disimpan ke data.json agar tidak hilang saat server dimatikan.
FILE_DATA = Path(__file__).with_name("data.json")
_kunci = threading.Lock()

def muat_data():
    if not FILE_DATA.exists(): return
    data = json.loads(FILE_DATA.read_text(encoding="utf-8"))
    booking.update(data.get("booking", {}))
    feedback.update(data.get("feedback", {}))

def simpan_data():
    with _kunci:
        sementara = FILE_DATA.with_suffix(".tmp")
        isi = {"booking": dict(booking), "feedback": dict(feedback)}
        sementara.write_text(json.dumps(isi, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(sementara, FILE_DATA)

muat_data()
def tambah_lapangan(item): lapangan[item["id"]] = item
def ambil_semua_lapangan(): return list(lapangan.values())
def ambil_lapangan(item_id): return lapangan.get(item_id)
def tambah_booking(item): booking[item["id"]] = item; simpan_data()
def ambil_semua_booking(): return list(booking.values())
def ambil_booking(item_id): return booking.get(item_id)
def perbarui_booking(item_id, item): booking[item_id] = item; simpan_data()
def hapus_booking(item_id):
    ada = booking.pop(item_id, None) is not None
    if ada: simpan_data()
    return ada
def tambah_feedback(item): feedback[item["id"]] = item; simpan_data()
