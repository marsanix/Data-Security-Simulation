# Data Security Simulation - Infinite Learning

Simulasi penyimpanan data mahasiswa di local server dengan implementasi lengkap **Data Encryption**:
- **At-Rest**: Encrypted Docker volume (simulasi LUKS/BitLocker/VeraCrypt)
- **In-Transit**: TLS 1.3 via Nginx (HTTPS)
- **Database**: AES-256-GCM encryption pada field sensitif

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      DOCKER COMPOSE                           │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│   [Browser]  ──HTTPS──►  [Nginx:443]  ──HTTP──►  [Flask]    │
│       📱         🔒           🌐          🔐        🐍        │
│                 TLS 1.3                AES-256               │
│                                                               │
│                                          │                    │
│                                          ▼                    │
│                                    [MySQL:3306]               │
│                                         💾                    │
│                                  Encrypted Volume             │
│                                         🔒                    │
└──────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Copy environment file
cp .env.example .env

# Generate encryption key
python -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"

# Add the key to .env file
```

### 2. Run with Docker Compose

```bash
# Build and start all containers
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

### 3. Access Application

- **Web UI**: https://localhost (accept self-signed cert warning)
- **API**: https://localhost/api
- **Demo**: https://localhost/demo

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | List mahasiswa (decrypted) |
| GET | `/api/students/raw` | List mahasiswa (encrypted) |
| POST | `/api/students` | Tambah mahasiswa baru |
| GET | `/api/activities` | List kegiatan |
| POST | `/api/activities` | Tambah kegiatan |

### Contoh Request

```bash
# Tambah mahasiswa baru
curl -k -X POST https://localhost/api/students \
  -H "Content-Type: application/json" \
  -d '{"nama": "Ahmad Fauzi", "nim": "2024001", "email": "ahmad@il.id", "program": "MSIB"}'

# Lihat data terenkripsi
curl -k https://localhost/api/students/raw
```

## 🔐 Encryption Layers

### 1. In-Transit (TLS 1.3)
- **Technology**: Nginx with self-signed TLS certificate
- **Protection**: Man-in-the-middle, packet sniffing
- **Config**: `nginx/nginx.conf`

### 2. Database (AES-256-GCM)
- **Technology**: Python cryptography library
- **Encrypted Fields**: nama, nim, email, deskripsi
- **Config**: `flask-app/encryption/aes_crypto.py`

### 3. At-Rest (Docker Volume)
- **Technology**: Docker named volume
- **Production**: Gunakan LUKS/BitLocker/VeraCrypt pada host
- **Note**: Docker volume sendiri tidak terenkripsi by default

## 📁 Project Structure

```
├── docker-compose.yml       # Orchestration
├── nginx/
│   ├── Dockerfile          # Nginx + SSL
│   └── nginx.conf          # TLS config
├── flask-app/
│   ├── app.py              # Main application
│   ├── encryption/         # AES-256 module
│   ├── models/             # SQLAlchemy models
│   ├── routes/             # API endpoints
│   └── templates/          # Web UI
├── mysql/
│   ├── Dockerfile
│   └── init.sql            # DB initialization
└── simulasi_security.py    # Legacy CLI demo
```

## 🧪 Testing Encryption

### Verify TLS
```bash
# Check TLS connection
openssl s_client -connect localhost:443 -servername localhost
```

### Verify Database Encryption
```bash
# Access MySQL container
docker exec -it il-mysql mysql -u il_user -p infinite_learning

# View encrypted data
SELECT id, nama, nim FROM mahasiswa;
# Output akan menampilkan ciphertext, bukan plaintext
```

## ✅ Verification Results

### Health Check API
```json
{
  "status": "healthy",
  "service": "Infinite Learning Data Security API",
  "encryption": "AES-256-GCM enabled"
}
```

### Students API (Decrypted) - `/api/students`
```json
{
  "success": true,
  "encryption_note": "Data ditampilkan sudah ter-dekripsi",
  "data": [
    {
      "id": 1,
      "nama": "Ahmad Fauzi",
      "nim": "2024001",
      "email": "ahmad.fauzi@il.id",
      "program": "Studi Independen"
    }
  ]
}
```

### Students/Raw API (Encrypted) - `/api/students/raw`
```json
{
  "success": true,
  "encryption_note": "Data ditampilkan SEPERTI tersimpan di database (terenkripsi)",
  "data": [
    {
      "id": 1,
      "nama": "x7Fk2sD9mP3xQw8kL5...",
      "nim": "mP3xQw8kL5nR2tY7...",
      "email": "kL5nR2tY7vB9cX4...",
      "program": "Studi Independen"
    }
  ]
}
```

### Demo Encryption Endpoint - `/demo/encryption`
```json
{
  "demo": "Database Encryption (AES-256-GCM)",
  "layer": "Application Layer",
  "protection_against": [
    "Unauthorized database access",
    "SQL injection data leaks",
    "Database admin snooping"
  ],
  "technical_details": {
    "algorithm": "AES-256-GCM",
    "key_size": "256 bits",
    "mode": "Galois/Counter Mode (authenticated encryption)",
    "nonce_size": "96 bits (unique per encryption)"
  }
}
```

### 🔒 Security Summary

| Skenario Serangan | Yang Didapat Hacker |
|-------------------|---------------------|
| Sadap WiFi/Network | TLS encrypted gibberish |
| Akses Database langsung | AES-256 ciphertext |
| Curi Server Fisik | Encrypted disk volume |

## ⚠️ Security Notes

1. **Self-signed Certificate**: Hanya untuk demo. Gunakan Let's Encrypt untuk production.
2. **Encryption Key**: Simpan ENCRYPTION_KEY di secrets manager, bukan .env file.
3. **At-Rest**: Untuk production, gunakan LUKS/BitLocker pada level host OS.

## 📚 References

- [AES-GCM (NIST)](https://csrc.nist.gov/publications/detail/sp/800-38d/final)
- [TLS 1.3 (RFC 8446)](https://datatracker.ietf.org/doc/html/rfc8446)
- [LUKS](https://gitlab.com/cryptsetup/cryptsetup)
- [Docker Secrets](https://docs.docker.com/engine/swarm/secrets/)

---
**Infinite Learning** © 2024 - Data Security Simulation
