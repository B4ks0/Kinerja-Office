import pymysql

# Buat koneksi ke MySQL
connection = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='',
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        # Buat database jika belum ada
        sql = "CREATE DATABASE IF NOT EXISTS kinerja_office_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        cursor.execute(sql)
        print("Database berhasil dibuat!")
finally:
    connection.close()