from database import Session
from models import Pelanggan, Lapangan, Booking, Feedback, AuditLog

def _dict(o): return {c.name: getattr(o, c.name) for c in o.__table__.columns}

def _booking(o):
    d = _dict(o); d.pop("pelanggan_id")
    return {**d, "nama_pemesan": o.pelanggan.nama}

def tambah_lapangan(item):
    with Session.begin() as s: s.merge(Lapangan(**item))
def ambil_semua_lapangan():
    with Session() as s: return [_dict(o) for o in s.query(Lapangan).order_by(Lapangan.id)]
def ambil_lapangan(item_id):
    with Session() as s:
        o = s.get(Lapangan, item_id); return _dict(o) if o else None

def tambah_booking(item):
    data = dict(item); nama = data.pop("nama_pemesan")
    with Session.begin() as s:
        p = s.query(Pelanggan).filter_by(nama=nama).first() or Pelanggan(nama=nama)
        s.merge(Booking(**data, pelanggan=p))
def perbarui_booking(item_id, item): tambah_booking({**item, "id": item_id})
def ambil_semua_booking():
    with Session() as s: return [_booking(o) for o in s.query(Booking)]
def ambil_booking(item_id):
    with Session() as s:
        o = s.get(Booking, item_id); return _booking(o) if o else None
def hapus_booking(item_id):
    with Session.begin() as s:
        o = s.get(Booking, item_id)
        if o: s.delete(o)
        return o is not None

def tambah_feedback(item):
    with Session.begin() as s: s.add(Feedback(**item))
def tambah_audit(data):
    with Session.begin() as s: s.add(AuditLog(**data))
def ambil_audit(batas=100):
    with Session() as s:
        return [_dict(o) for o in s.query(AuditLog).order_by(AuditLog.id.desc()).limit(batas)]
