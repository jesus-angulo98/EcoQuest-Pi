import sqlite3
from datetime import datetime

DB = 'reciclaje.db'

def init_db():
    c=sqlite3.connect(DB).cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS Reciclaje(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user TEXT, puntos REAL, fecha TEXT
    )""")
    c.connection.commit(); c.connection.close()

def insert_record(u,p):
    conn=sqlite3.connect(DB); c=conn.cursor()
    c.execute(
      "INSERT INTO Reciclaje(user,puntos,fecha) VALUES(?,?,?)",
      (u,p,datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit(); conn.close()

def get_ranking(limit=10):
    conn=sqlite3.connect(DB); c=conn.cursor()
    c.execute("""
      SELECT user, SUM(puntos) total
      FROM Reciclaje GROUP BY user
      ORDER BY total DESC LIMIT ?
    """,(limit,))
    rows=c.fetchall(); conn.close()
    return rows
