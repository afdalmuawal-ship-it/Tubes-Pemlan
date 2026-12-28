from collections import defaultdict, Counter
from datetime import date
from uuid import uuid4
from domain import Lapangan
from discounts import NoDiscount
from payment_system import CheckoutService, SimulatedPaymentGateway
import data_access
from contracts import ILapanganManager

class BusinessValidationError(Exception): pass

class MemoryLapanganManager(ILapanganManager):
    def __init__(self):
        self._items = []
        self._ids = set()
        self._index = defaultdict(list)
        self._stats = Counter()
    def tambah_lapangan(self, item):
        if item.id in self._ids: raise BusinessValidationError("ID lapangan duplikat.")
        self._items.append(item); self._ids.add(item.id)
        self._index[item.jenis_olahraga].append(item)
        self._stats[item.jenis_olahraga] += 1
        data_access.tambah_lapangan(item._asdict())
    def ambil_semua_lapangan(self): return self._items
    def rekap_jenis_olahraga(self): return dict(self._index)
    def hitung_frekuensi_olahraga(self): return self._stats

def seed_lapangan():
    if data_access.ambil_semua_lapangan(): return
    m = MemoryLapanganManager()
    for x in [Lapangan("LPG-001","Lapangan Futsal A","Futsal",100000),
              Lapangan("LPG-002","Lapangan Badminton A","Badminton",50000),
              Lapangan("LPG-003","Lapangan Basket A","Basket",120000)]:
        m.tambah_lapangan(x)

def daftar_lapangan():
    seed_lapangan()
    return data_access.ambil_semua_lapangan()

def buat_booking(p):
    seed_lapangan()
    field = data_access.ambil_lapangan(p["lapangan_id"])
    if not field: raise BusinessValidationError("Lapangan tidak ditemukan.")
    d = date.fromisoformat(p["tanggal"])
    if d < date.today(): raise BusinessValidationError("Tanggal tidak boleh di masa lalu.")
    start, end = p["jam_mulai"], p["jam_selesai"]
    if end <= start: raise BusinessValidationError("Jam selesai harus setelah jam mulai.")
    for old in data_access.ambil_semua_booking():
        if old["lapangan_id"] == p["lapangan_id"] and old["tanggal"] == p["tanggal"] and old["status"] != "DIBATALKAN":
            if start < old["jam_selesai"] and end > old["jam_mulai"]:
                raise BusinessValidationError("Jadwal lapangan sudah dibooking.")
    from datetime import datetime
    a = datetime.strptime(start, "%H:%M").time()
    b = datetime.strptime(end, "%H:%M").time()
    hours = (b.hour*60+b.minute-a.hour*60-a.minute)/60
    total = field["harga_per_jam"] * hours - NoDiscount().calculate(field["harga_per_jam"] * hours)
    rec = {"id":str(uuid4()),"nama_pemesan":p["nama_pemesan"],"lapangan_id":p["lapangan_id"],
           "tanggal":p["tanggal"],"jam_mulai":start,"jam_selesai":end,"durasi_jam":hours,
           "total_harga":total,"status":"MENUNGGU_PEMBAYARAN"}
    data_access.tambah_booking(rec)
    return rec

def daftar_booking(): return data_access.ambil_semua_booking()
def detail_booking(bid):
    item = data_access.ambil_booking(bid)
    if not item: raise BusinessValidationError("Booking tidak ditemukan.")
    return item
def ubah_booking(bid, p):
    old = detail_booking(bid)
    if old["status"] == "DIBATALKAN": raise BusinessValidationError("Booking dibatalkan tidak dapat diubah.")
    data_access.hapus_booking(bid)
    try:
        new = buat_booking({"nama_pemesan":old["nama_pemesan"], **p})
        data_access.hapus_booking(new["id"]); new["id"] = bid
        data_access.perbarui_booking(bid,new)
        return new
    except Exception:
        data_access.tambah_booking(old)
        raise
def hapus_booking(bid):
    if not data_access.hapus_booking(bid): raise BusinessValidationError("Booking tidak ditemukan.")
def proses_pembayaran(bid):
    item = detail_booking(bid)
    if item["status"] == "DIBATALKAN": raise BusinessValidationError("Booking dibatalkan tidak dapat dibayar.")
    if CheckoutService(SimulatedPaymentGateway()).complete_booking_payment(bid,item["total_harga"]):
        item["status"]="TERKONFIRMASI"
        data_access.perbarui_booking(bid,item)
    return item
def batalkan_booking(bid):
    item=detail_booking(bid); item["status"]="DIBATALKAN"
    data_access.perbarui_booking(bid,item); return item
