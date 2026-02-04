import time
import sys
import os
import random
import string

# Konfigurasi Warna (ANSI Escape Codes)
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def typing_print(text, delay=0.03, color=Colors.ENDC):
    sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write(Colors.ENDC + '\n')

def generate_garbage(length=10):
    return ''.join(random.choices(string.ascii_letters + string.digits + "!@#$%^&*", k=length))

def loading_animation(text, duration=2):
    end_time = time.time() + duration
    while time.time() < end_time:
        for char in "|/-\\":
            sys.stdout.write(f'\r{Colors.CYAN}{text} {char}{Colors.ENDC}')
            sys.stdout.flush()
            time.sleep(0.1)
    sys.stdout.write('\r' + ' ' * (len(text) + 2) + '\r') # Clear line

def simulate_transit(data):
    print(f"\n{Colors.HEADER}--- FASE 1: DATA IN-TRANSIT (TLS/SSL) ---{Colors.ENDC}")
    print("Mengirim data dari Laptop Mahasiswa ke Local Server...")
    
    distance = 30
    encrypted_data = generate_garbage(len(data))
    
    for i in range(distance + 1):
        # Visualisasi paket bergerak
        spaces = " " * i
        remaining = " " * (distance - i)
        
        # Di tengah jalan, data terlihat terenkripsi (gembok tertutup)
        display_data = encrypted_data if 5 < i < 25 else data
        lock_icon = "🔒" if 5 < i < 25 else "📄"
        color = Colors.GREEN if 5 < i < 25 else Colors.BLUE
        
        sys.stdout.write(f'\r[Laptop] {spaces}{color}{lock_icon} {display_data}{Colors.ENDC}{remaining} [Server]')
        sys.stdout.flush()
        time.sleep(0.1)
    
    print(f"\n\n{Colors.GREEN}✔ Data diterima Server via HTTPS (Port 443){Colors.ENDC}")
    time.sleep(1)

def simulate_database_encryption(data):
    print(f"\n{Colors.HEADER}--- FASE 2: DATABASE ENCRYPTION (Application Level) ---{Colors.ENDC}")
    print("Server memproses data sebelum masuk ke PostgreSQL...")
    time.sleep(1)
    
    print(f"Data Asli (Plaintext) : {Colors.BLUE}{data}{Colors.ENDC}")
    
    # Proses enkripsi AES-256
    loading_animation("Applying AES-256 Encryption...")
    
    encrypted_data = generate_garbage(len(data) + 12)
    print(f"Data Tersimpan (Cipher): {Colors.FAIL}{encrypted_data}{Colors.ENDC}")
    print(f"{Colors.WARNING}* Admin database tidak bisa membaca ini tanpa kunci aplikasi *{Colors.ENDC}")
    time.sleep(2)
    return encrypted_data

def simulate_at_rest(encrypted_db_data):
    print(f"\n{Colors.HEADER}--- FASE 3: ENCRYPTION AT-REST (Disk Level) ---{Colors.ENDC}")
    print("Menulis data ke Hard Disk Server (Linux LUKS / Windows BitLocker)...")
    
    # Visualisasi Disk Writing
    disk_bar = ["⬜"] * 10
    for i in range(10):
        disk_bar[i] = "⬛" # Blok terisi
        bar_str = "".join(disk_bar)
        sys.stdout.write(f'\rWriting to Disk: [{bar_str}]')
        sys.stdout.flush()
        time.sleep(0.2)
    
    print(f"\n{Colors.GREEN}✔ Data tersimpan aman di piringan disk yang terenkripsi.{Colors.ENDC}")
    print(f"\n{Colors.BOLD}KESIMPULAN KEAMANAN:{Colors.ENDC}")
    print(f"1. Hacker sadap WiFi? -> Dapatnya: {Colors.FAIL}{generate_garbage(10)}{Colors.ENDC} (In-Transit)")
    print(f"2. Hacker curi file DB? -> Dapatnya: {Colors.FAIL}{encrypted_db_data}{Colors.ENDC} (Database)")
    print(f"3. Hacker curi Server Fisik? -> Tidak bisa boot tanpa password (At-Rest)")

# --- MAIN PROGRAM ---
def main():
    clear_screen()
    typing_print("INFINITE LEARNING SECURE SERVER SIMULATION", color=Colors.HEADER)
    typing_print("System: Local Server (On-Premise)", color=Colors.CYAN)
    print("-" * 50)
    
    try:
        raw_input_data = input(f"{Colors.BOLD}Masukkan Nama Mahasiswa (Contoh: Budi): {Colors.ENDC}")
        if not raw_input_data: raw_input_data = "Mahasiswa IL"
        
        # Jalankan Simulasi
        simulate_transit(raw_input_data)
        encrypted_db = simulate_database_encryption(raw_input_data)
        simulate_at_rest(encrypted_db)
        
        print("\n" + "-" * 50)
        print("Simulasi Selesai.")
        
    except KeyboardInterrupt:
        print("\nSimulasi dibatalkan.")

if __name__ == "__main__":
    main()