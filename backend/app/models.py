import os, sqlite3, re, random
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data.db"
SCHEMA = Path(__file__).resolve().parent / "schema.sql"

def conn():
    cx = sqlite3.connect(str(DB_PATH))
    cx.row_factory = sqlite3.Row
    return cx

def init_db():
    first_time = not DB_PATH.exists()
    with conn() as cx:
        cx.executescript(SCHEMA.read_text())
        # defaults
        cx.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('points_per_bottle','10')")
        cx.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('quiz_bonus_correct','10')")
        if first_time:
            # datos de ejemplo m�nimos
            cx.execute("INSERT INTO classrooms(name,grade,section,code) VALUES(?,?,?,?)",
                       ("5�B",5,"B","05B"))
            cx.execute("INSERT INTO students(full_name,classroom_id,code) VALUES(?,?,?)",
                       ("Invitado Demo",1,"N000005B00"))
            cx.executemany(
                "INSERT INTO questions(text,opt_a,opt_b,opt_c,opt_d,correct,points,active) VALUES(?,?,?,?,?,?,?,1)",
                [
                    ("�De qu� color va el vidrio?", "Verde", "Azul", "Rojo", "Amarillo", "A", 10),
                    ("�Qu� ganamos al reciclar?", "M�s basura", "Menos contaminaci�n", "M�s humo", "Menos �rboles", "B", 10),
                    ("�D�nde va la botella pl�stica?", "Org�nicos", "Papel", "Pl�stico", "Vidrio", "C", 10),
                ]
            )

def get_setting(key, default:int) -> int:
    with conn() as cx:
        r = cx.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return int(r["value"]) if r else int(default)

# --- Generadores de c�digos tecleables ---
T9 = {'ABC':2,'DEF':3,'GHI':4,'JKL':5,'MNO':6,'PQRS':7,'TUV':8,'WXYZ':9}
def t9_name_digits(name, n=4):
    s = re.sub(r'[^A-Z]','', name.upper())
    out=[]
    for ch in s:
        for grp, d in T9.items():
            if ch in grp:
                out.append(str(d)); break
        if len(out) == n: break
    while len(out) < n: out.append('0')
    return ''.join(out)

def gen_student_code(full_name:str, grade:int, section:str) -> str:
    base = t9_name_digits(full_name,4) + f"{grade:02d}{section}"
    with conn() as cx:
        while True:
            suf = f"{random.randint(0,99):02d}"
            code = "N"+base+suf
            if not cx.execute("SELECT 1 FROM students WHERE code=?", (code,)).fetchone():
                return code

def gen_teacher_code(full_name:str) -> str:
    base = t9_name_digits(full_name,4)
    with conn() as cx:
        while True:
            suf = f"{random.randint(0,999):03d}"
            code = "M"+base+suf
            if not cx.execute("SELECT 1 FROM teachers WHERE code=?", (code,)).fetchone():
                return code

# --- CRUD m�nimos usados por el flujo ---
def find_student_by_code(code:str):
    with conn() as cx:
        return cx.execute("""SELECT s.*, c.name classroom_name, c.id classroom_id
                             FROM students s JOIN classrooms c ON s.classroom_id=c.id
                             WHERE s.code=?""", (code,)).fetchone()

def upsert_student(full_name:str, grade:int, section:str):
    code = gen_student_code(full_name, grade, section)
    name = f"{grade}�{section}"
    with conn() as cx:
        cr = cx.execute("SELECT id FROM classrooms WHERE grade=? AND section=?", (grade, section)).fetchone()
        if not cr:
            cx.execute("INSERT INTO classrooms(name,grade,section,code) VALUES(?,?,?,?)", (name, grade, section, f"{grade:02d}{section}"))
            classroom_id = cx.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        else:
            classroom_id = cr["id"]
        cx.execute("INSERT INTO students(full_name,classroom_id,code) VALUES(?,?,?)",
                   (full_name, classroom_id, code))
        sid = cx.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        return {"id":sid, "code":code, "classroom_id":classroom_id}

def add_session(student_id:int, classroom_id:int, bottles:int, quiz_score:int) -> int:
    ppb = get_setting("points_per_bottle", 10)
    total = bottles*ppb + quiz_score
    with conn() as cx:
        cx.execute("INSERT INTO sessions(student_id,classroom_id,bottles_count,quiz_score,total_points) VALUES(?,?,?,?,?)",
                   (student_id, classroom_id, bottles, quiz_score, total))
        sid = cx.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        cx.execute("UPDATE students SET bottles_total=bottles_total+?, points_total=points_total+? WHERE id=?",
                   (bottles, total, student_id))
        cx.execute("UPDATE classrooms SET bottles_total=bottles_total+?, points_total=points_total+? WHERE id=?",
                   (bottles, total, classroom_id))
        return sid

def top_students(limit=20):
    with conn() as cx:
        return cx.execute("""SELECT s.full_name, s.code, c.name classroom, s.bottles_total, s.points_total
                             FROM students s JOIN classrooms c ON s.classroom_id=c.id
                             ORDER BY s.points_total DESC, s.bottles_total DESC
                             LIMIT ?""", (limit,)).fetchall()

def top_classrooms(limit=20):
    with conn() as cx:
        return cx.execute("""SELECT name, grade, section, bottles_total, points_total
                             FROM classrooms
                             ORDER BY points_total DESC, bottles_total DESC
                             LIMIT ?""", (limit,)).fetchall()

# util
def row_to_dict(r): return dict(r) if r else None