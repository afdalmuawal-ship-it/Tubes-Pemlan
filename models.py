from sqlalchemy import Column, String, Float, Integer, Text, DateTime, JSON, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Pelanggan(Base):
    __tablename__ = "pelanggan"
    id = Column(Integer, primary_key=True)
    nama = Column(String(100), unique=True, nullable=False)

class Lapangan(Base):
    __tablename__ = "lapangan"
    id = Column(String(30), primary_key=True)
    nama = Column(String(100), nullable=False)
    jenis_olahraga = Column(String(50), nullable=False)
    harga_per_jam = Column(Float, nullable=False)

class Booking(Base):
    __tablename__ = "booking"
    id = Column(String(36), primary_key=True)
    pelanggan_id = Column(ForeignKey("pelanggan.id"), nullable=False)
    lapangan_id = Column(ForeignKey("lapangan.id"), nullable=False)
    tanggal = Column(String(10), nullable=False)
    jam_mulai = Column(String(5), nullable=False)
    jam_selesai = Column(String(5), nullable=False)
    durasi_jam = Column(Float, nullable=False)
    total_harga = Column(Float, nullable=False)
    status = Column(String(30), nullable=False)
    pelanggan = relationship(Pelanggan)

class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(String(36), primary_key=True)
    booking_id = Column(ForeignKey("booking.id", ondelete="CASCADE"), nullable=False)
    teks_feedback = Column(Text, nullable=False)
    hasil_ai = Column(JSON)
    status = Column(String(30))

class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    waktu = Column(DateTime, server_default=func.now())
    ip_address = Column(String(45))
    endpoint = Column(String(255))
    status_code = Column(Integer)
