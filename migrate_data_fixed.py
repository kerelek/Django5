import sqlite3
import psycopg2
import os
import django
import sys

sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_app.settings')
django.setup()

def migrate_data():
    # Подключение к SQLite
    sqlite_conn = sqlite3.connect('db.sqlite3')
    sqlite_cursor = sqlite_conn.cursor()
    
    # Подключение к PostgreSQL
    postgres_conn = psycopg2.connect(
        dbname='myapp_db',
        user='myapp_user',
        password='myapp_password',
        host='db',
        port='5432'
    )
    postgres_cursor = postgres_conn.cursor()
    
    # Получаем список таблиц
    sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [table[0] for table in sqlite_cursor.fetchall() 
              if not table[0].startswith('sqlite_') and table[0] != 'django_migrations']
    
    for table in tables:
        print(f"Мигрируем таблицу: {table}")
        
        try:
            # Очищаем таблицу в PostgreSQL перед вставкой
            postgres_cursor.execute(f"DELETE FROM {table}")
            print(f"  → Очищена существующая таблица")
            
            # Получаем данные из SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table}")
            rows = sqlite_cursor.fetchall()
            
            # Получаем названия колонок
            sqlite_cursor.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in sqlite_cursor.fetchall()]
            
            if rows and columns:
                placeholders = ', '.join(['%s'] * len(columns))
                columns_str = ', '.join(columns)
                
                # Вставляем данные
                postgres_cursor.executemany(
                    f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})",
                    rows
                )
                print(f"  → Успешно: {len(rows)} записей")
                
        except Exception as e:
            print(f"  → Ошибка: {e}")
            postgres_conn.rollback()
            continue
    
    postgres_conn.commit()
    print("Миграция завершена!")
    
    sqlite_conn.close()
    postgres_conn.close()

if __name__ == "__main__":
    migrate_data()
