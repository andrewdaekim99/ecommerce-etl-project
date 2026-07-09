import os
from db import get_connection

def create_schema():
    conn = get_connection()
    cursor = conn.cursor()

    sql_path = os.path.join(os.path.dirname(__file__), '../sql/create_schema.sql')
    with open(sql_path, 'r') as f:
        sql = f.read()

    for statement in sql.split(';'):
        statement = statement.strip()
        if statement:
            cursor.execute(statement)
    conn.commit()
    print('Schema created successfully.')
    cursor.close()
    conn.close()

if __name__ == '__main__':
    create_schema()