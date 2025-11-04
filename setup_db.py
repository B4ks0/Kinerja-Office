import pymysql
from pymysql.cursors import DictCursor

def check_mysql_connection():
    try:
        # Coba koneksi ke MySQL
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            charset='utf8mb4',
            cursorclass=DictCursor
        )
        print("✅ Berhasil terhubung ke MySQL!")
        return conn
    except Exception as e:
        print("❌ Gagal terhubung ke MySQL!")
        print(f"Error: {str(e)}")
        return None

def create_database(conn):
    try:
        with conn.cursor() as cursor:
            # Cek apakah database sudah ada
            cursor.execute("SHOW DATABASES LIKE 'kinerja_office_db'")
            exists = cursor.fetchone()
            
            if not exists:
                # Buat database baru
                sql = """
                CREATE DATABASE kinerja_office_db
                CHARACTER SET utf8mb4
                COLLATE utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                conn.commit()
                print("✅ Database kinerja_office_db berhasil dibuat!")
            else:
                print("ℹ️ Database kinerja_office_db sudah ada!")
                
    except Exception as e:
        print("❌ Gagal membuat database!")
        print(f"Error: {str(e)}")

def main():
    print("🔄 Memeriksa koneksi MySQL...")
    conn = check_mysql_connection()
    
    if conn:
        print("\n🔄 Mencoba membuat database...")
        create_database(conn)
        conn.close()
        print("\n✅ Selesai!")

if __name__ == "__main__":
    main()