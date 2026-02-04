"""
Encryption Demo Routes - Visual demonstration of all encryption layers
"""
from flask import Blueprint, render_template, jsonify, request
from encryption import AESCrypto, encrypt_field, decrypt_field
import random
import string
import time

demo_bp = Blueprint('demo', __name__)


@demo_bp.route('/')
def demo_home():
    """Demo home page with links to all demos."""
    return render_template('demo.html')


@demo_bp.route('/encryption', methods=['GET', 'POST'])
def demo_database_encryption():
    """
    Demonstrate database-level AES-256-GCM encryption.
    Shows plaintext → ciphertext transformation.
    """
    if request.method == 'POST':
        data = request.get_json()
        plaintext = data.get('text', 'Contoh Data Mahasiswa')
    else:
        plaintext = request.args.get('text', 'Budi Santoso - 12345678')
    
    # Encrypt the text
    ciphertext = encrypt_field(plaintext)
    
    # Decrypt it back
    decrypted = decrypt_field(ciphertext)
    
    return jsonify({
        'demo': 'Database Encryption (AES-256-GCM)',
        'layer': 'Application Layer',
        'protection_against': ['Unauthorized database access', 'SQL injection data leaks', 'Database admin snooping'],
        'process': {
            '1_input': plaintext,
            '2_encrypted': ciphertext,
            '3_decrypted': decrypted,
            '4_match': plaintext == decrypted
        },
        'technical_details': {
            'algorithm': 'AES-256-GCM',
            'key_size': '256 bits',
            'mode': 'Galois/Counter Mode (authenticated encryption)',
            'nonce_size': '96 bits (unique per encryption)'
        }
    })


@demo_bp.route('/transit')
def demo_in_transit():
    """
    Demonstrate in-transit encryption (TLS/HTTPS).
    Shows how data is protected during network transmission.
    """
    sample_data = request.args.get('data', 'Nama: Budi, NIM: 12345678')
    
    # Simulate encrypted transit
    encrypted_representation = ''.join(random.choices(string.ascii_letters + string.digits + '+/=', k=len(sample_data) + 20))
    
    return jsonify({
        'demo': 'In-Transit Encryption (TLS 1.3)',
        'layer': 'Network Layer',
        'protection_against': ['Man-in-the-Middle attacks', 'Packet sniffing on WiFi', 'Network eavesdropping'],
        'simulation': {
            'client_sends': sample_data,
            'attacker_sees': encrypted_representation,
            'server_receives': sample_data
        },
        'current_connection': {
            'protocol': request.headers.get('X-Forwarded-Proto', 'https'),
            'ssl_info': 'TLS 1.3 with AES-256-GCM cipher',
            'port': 443
        },
        'explanation': {
            'step_1': 'Browser melakukan TLS handshake dengan server',
            'step_2': 'Session key dibuat menggunakan Diffie-Hellman',
            'step_3': 'Semua data dienkripsi dengan session key',
            'step_4': 'Server mendekripsi menggunakan session key yang sama'
        }
    })


@demo_bp.route('/at-rest')
def demo_at_rest():
    """
    Demonstrate at-rest encryption concept (LUKS/BitLocker/VeraCrypt).
    Shows how data is protected when stored on disk.
    """
    sample_file = "students.db"
    
    # Simulate disk-level encryption visualization
    raw_sectors = [''.join(random.choices('0123456789ABCDEF', k=32)) for _ in range(4)]
    
    return jsonify({
        'demo': 'At-Rest Encryption (Full Disk Encryption)',
        'layer': 'Storage Layer',
        'protection_against': ['Physical theft of server', 'Disk forensics', 'Unauthorized disk access', 'Cold boot attacks'],
        'technologies': {
            'linux': 'LUKS (Linux Unified Key Setup)',
            'windows': 'BitLocker',
            'cross_platform': 'VeraCrypt'
        },
        'simulation': {
            'file_stored': sample_file,
            'size_bytes': 1024 * 1024,
            'encrypted_sectors': raw_sectors,
            'readable_without_key': False
        },
        'explanation': {
            'step_1': 'Seluruh partisi/volume dienkripsi dengan master key',
            'step_2': 'Master key dilindungi oleh password atau TPM',
            'step_3': 'Saat sistem boot, user memasukkan password',
            'step_4': 'Data didekripsi secara transparent saat diakses'
        },
        'docker_note': 'Dalam Docker, kita menggunakan encrypted volume. Di production, gunakan LUKS/BitLocker/VeraCrypt pada host.'
    })


@demo_bp.route('/full-flow')
def demo_full_flow():
    """
    Demonstrate complete data flow through all encryption layers.
    """
    sample_data = request.args.get('data', 'Ahmad Fauzi - ahmad@il.id')
    
    # Simulate full encryption flow
    transit_encrypted = ''.join(random.choices(string.ascii_letters + string.digits, k=40))
    db_encrypted = encrypt_field(sample_data)
    disk_sectors = [''.join(random.choices('0123456789ABCDEF', k=16)) for _ in range(2)]
    
    return jsonify({
        'demo': 'Complete Data Security Flow',
        'data_journey': {
            '1_client': {
                'location': 'Browser User',
                'data': sample_data,
                'state': 'Plaintext'
            },
            '2_network': {
                'location': 'Internet/Network',
                'data': transit_encrypted + '...',
                'state': 'TLS Encrypted',
                'protection': 'In-Transit (TLS 1.3)'
            },
            '3_application': {
                'location': 'Flask Server',
                'data_received': sample_data,
                'data_to_store': db_encrypted,
                'state': 'AES-256 Encrypted',
                'protection': 'Database Encryption'
            },
            '4_database': {
                'location': 'MySQL Server',
                'data': db_encrypted,
                'state': 'Ciphertext stored'
            },
            '5_disk': {
                'location': 'Physical Disk',
                'sectors': disk_sectors,
                'state': 'Double Encrypted (AES + Disk)',
                'protection': 'At-Rest (LUKS/BitLocker)'
            }
        },
        'attack_scenarios': {
            'wifi_sniffer': f'Melihat: {transit_encrypted[:20]}... (tidak berguna)',
            'db_breach': f'Melihat: {db_encrypted[:30]}... (tidak bisa dibaca)',
            'stolen_disk': f'Melihat: {disk_sectors[0]}... (sektor terenkripsi)'
        }
    })


@demo_bp.route('/compare')
def demo_compare():
    """
    Compare data as seen by different roles/attackers.
    """
    nama = "Budi Santoso"
    nim = "123456789"
    email = "budi@infinite-learning.id"
    
    nama_enc = encrypt_field(nama)
    nim_enc = encrypt_field(nim)
    email_enc = encrypt_field(email)
    
    return jsonify({
        'demo': 'Data Visibility Comparison',
        'views': {
            'authorized_admin': {
                'can_see': {'nama': nama, 'nim': nim, 'email': email},
                'has_key': True,
                'description': 'Admin dengan encryption key dapat melihat data asli'
            },
            'database_admin_no_key': {
                'can_see': {'nama': nama_enc, 'nim': nim_enc, 'email': email_enc},
                'has_key': False,
                'description': 'DBA tanpa app key hanya melihat ciphertext'
            },
            'network_attacker': {
                'can_see': 'TLS encrypted gibberish',
                'has_key': False,
                'description': 'Attacker di jaringan tidak bisa membaca traffic'
            },
            'disk_thief': {
                'can_see': 'Encrypted disk sectors',
                'has_key': False,
                'description': 'Pencuri disk tidak bisa boot atau baca data'
            }
        }
    })
