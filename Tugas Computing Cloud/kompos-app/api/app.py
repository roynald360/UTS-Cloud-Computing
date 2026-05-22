import os
import time
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

# Fungsi untuk mendapatkan koneksi ke database PostgreSQL
def get_db_connection():
    # Mengambil konfigurasi database dari environment variables
    db_url = os.environ.get('DATABASE_URL')
    
    # Mencoba melakukan koneksi ke database dengan mekanisme retry (percobaan ulang)
    # Ini penting karena database PostgreSQL mungkin membutuhkan waktu beberapa detik untuk siap saat pertama kali dijalankan di Docker
    for i in range(10):
        try:
            if db_url:
                conn = psycopg2.connect(db_url)
            else:
                conn = psycopg2.connect(
                    host=os.environ.get('DB_HOST', 'db'),
                    database=os.environ.get('DB_NAME', 'kompos_db'),
                    user=os.environ.get('DB_USER', 'postgres'),
                    password=os.environ.get('DB_PASSWORD', 'password'),
                    port=os.environ.get('DB_PORT', '5432')
                )
            return conn
        except psycopg2.OperationalError as e:
            print(f"Koneksi database gagal (percobaan ke-{i+1}/10). Mencoba kembali dalam 2 detik...")
            time.sleep(2)
            
    # Jika semua percobaan gagal, lempar exception terakhir
    raise Exception("Tidak dapat terhubung ke database PostgreSQL setelah beberapa kali mencoba.")

# Fungsi untuk menginisialisasi database dan membuat tabel 'barang'
def init_db():
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Membuat tabel 'barang' jika belum ada di database
        cur.execute('''
            CREATE TABLE IF NOT EXISTS barang (
                id SERIAL PRIMARY KEY,
                nama VARCHAR(100) NOT NULL,
                harga INTEGER NOT NULL
            );
        ''')
        conn.commit()
        print("Tabel 'barang' berhasil dibuat atau sudah ada.")
        cur.close()
    except Exception as e:
        print(f"Gagal menginisialisasi tabel database: {e}")
    finally:
        if conn:
            conn.close()

# Jalankan inisialisasi tabel saat aplikasi dimulai
init_db()

# Endpoint default untuk mengecek status API
@app.route('/', methods=['GET'])
def hello():
    return jsonify({"status": "API is running"}), 200

# Endpoint untuk mendapatkan semua data barang (GET /barang)
@app.route('/barang', methods=['GET'])
def dapatkan_semua_barang():
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Mengambil semua baris dari tabel barang
        cur.execute("SELECT id, nama, harga FROM barang ORDER BY id ASC;")
        rows = cur.fetchall()
        cur.close()
        
        # Mengubah hasil query menjadi format JSON list of dicts
        daftar_barang = []
        for row in rows:
            daftar_barang.append({
                'id': row[0],
                'nama': row[1],
                'harga': row[2]
            })
            
        return jsonify(daftar_barang), 200
        
    except Exception as e:
        return jsonify({'error': f"Gagal mengambil data barang: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

# Endpoint untuk menambahkan barang baru (POST /barang)
@app.route('/barang', methods=['POST'])
def tambah_barang_baru():
    conn = None
    try:
        # Mengambil data dari body request format JSON
        data = request.get_json()
        
        # Validasi input data
        if not data or 'nama' not in data or 'harga' not in data:
            return jsonify({'error': 'Input tidak lengkap. Wajib menyertakan nama dan harga.'}), 400
            
        nama = data['nama']
        harga = data['harga']
        
        # Validasi tipe data (nama harus string, harga harus angka bulat/integer)
        if not isinstance(nama, str) or not isinstance(harga, (int, float)):
            return jsonify({'error': 'Format input salah. Nama harus berupa teks dan harga harus berupa angka.'}), 400
            
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Memasukkan data ke tabel barang dan langsung mengembalikan hasil data yang baru di-insert
        cur.execute(
            "INSERT INTO barang (nama, harga) VALUES (%s, %s) RETURNING id, nama, harga;",
            (nama, int(harga))
        )
        data_baru = cur.fetchone()
        conn.commit()
        cur.close()
        
        # Menyusun response data
        response = {
            'id': data_baru[0],
            'nama': data_baru[1],
            'harga': data_baru[2]
        }
        return jsonify(response), 201
        
    except Exception as e:
        return jsonify({'error': f"Gagal menyimpan data barang baru: {str(e)}"}), 500
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    # Jalankan Flask app pada host 0.0.0.0 dan port 8080
    app.run(host='0.0.0.0', port=8080)
