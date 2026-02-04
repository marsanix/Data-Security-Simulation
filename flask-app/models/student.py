"""
SQLAlchemy Models with Automatic Field Encryption
Implements transparent encryption/decryption for sensitive data
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from encryption import encrypt_field, decrypt_field

db = SQLAlchemy()


class EncryptedMixin:
    """Mixin to provide encryption/decryption helpers for models."""
    
    # Override in subclass: list of field names that should be encrypted
    _encrypted_fields = []
    
    def encrypt_fields(self):
        """Encrypt all sensitive fields before saving."""
        for field in self._encrypted_fields:
            value = getattr(self, field, None)
            if value and not self._is_encrypted(value):
                setattr(self, field, encrypt_field(value))
    
    def _is_encrypted(self, value: str) -> bool:
        """Check if value appears to be already encrypted (base64)."""
        if not value:
            return False
        try:
            # Encrypted values are base64 and longer than plaintext
            import base64
            decoded = base64.b64decode(value)
            return len(decoded) > 12  # At least nonce size
        except:
            return False
    
    def to_dict(self, decrypt=True):
        """Convert to dictionary, optionally decrypting sensitive fields."""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if decrypt and column.name in self._encrypted_fields and value:
                try:
                    value = decrypt_field(value)
                except:
                    pass  # Keep encrypted if decryption fails
            result[column.name] = value
        return result
    
    def to_dict_raw(self):
        """Convert to dictionary WITHOUT decryption (show encrypted data)."""
        return self.to_dict(decrypt=False)


class Mahasiswa(db.Model, EncryptedMixin):
    """
    Student model with encrypted sensitive fields.
    
    Encrypted fields:
    - nama: Student full name
    - nim: Student ID number
    - email: Student email address
    """
    __tablename__ = 'mahasiswa'
    _encrypted_fields = ['nama', 'nim', 'email']
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama = db.Column(db.Text, nullable=False)  # ENCRYPTED
    nim = db.Column(db.Text, nullable=False)   # ENCRYPTED
    email = db.Column(db.Text, nullable=False) # ENCRYPTED
    program = db.Column(db.String(100), nullable=False)  # Not encrypted (non-PII)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to activities
    kegiatan = db.relationship('Kegiatan', backref='mahasiswa', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Mahasiswa {self.id}>'


class Kegiatan(db.Model, EncryptedMixin):
    """
    Activity/Event model for student participation tracking.
    
    Encrypted fields:
    - deskripsi: Activity description (may contain sensitive details)
    """
    __tablename__ = 'kegiatan'
    _encrypted_fields = ['deskripsi']
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey('mahasiswa.id'), nullable=False)
    nama_kegiatan = db.Column(db.String(200), nullable=False)
    tanggal_mulai = db.Column(db.Date, nullable=False)
    tanggal_selesai = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(50), default='Aktif')  # Aktif, Selesai, Dibatalkan
    deskripsi = db.Column(db.Text, nullable=True)  # ENCRYPTED
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Kegiatan {self.nama_kegiatan}>'
    
    def to_dict(self, decrypt=True):
        """Override to include formatted dates."""
        result = super().to_dict(decrypt)
        result['tanggal_mulai'] = self.tanggal_mulai.isoformat() if self.tanggal_mulai else None
        result['tanggal_selesai'] = self.tanggal_selesai.isoformat() if self.tanggal_selesai else None
        return result
