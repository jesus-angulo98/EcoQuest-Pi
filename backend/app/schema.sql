PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS settings (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS classrooms (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          TEXT NOT NULL,
  grade         INTEGER NOT NULL,
  section       TEXT NOT NULL,
  code          TEXT NOT NULL UNIQUE,     -- "05B"
  bottles_total INTEGER NOT NULL DEFAULT 0,
  points_total  INTEGER NOT NULL DEFAULT 0,
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_classrooms_grade_section ON classrooms(grade, section);

CREATE TABLE IF NOT EXISTS teachers (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name  TEXT NOT NULL,
  code       TEXT NOT NULL UNIQUE,        -- "MxxxxNNN"
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS teacher_classroom (
  teacher_id   INTEGER NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
  classroom_id INTEGER NOT NULL REFERENCES classrooms(id) ON DELETE CASCADE,
  PRIMARY KEY (teacher_id, classroom_id)
);

CREATE TABLE IF NOT EXISTS students (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name     TEXT NOT NULL,
  classroom_id  INTEGER NOT NULL REFERENCES classrooms(id) ON DELETE CASCADE,
  code          TEXT NOT NULL UNIQUE,     -- "NxxxxNNLNN"
  bottles_total INTEGER NOT NULL DEFAULT 0,
  points_total  INTEGER NOT NULL DEFAULT 0,
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_students_classroom ON students(classroom_id);

CREATE TABLE IF NOT EXISTS questions (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  text     TEXT NOT NULL,
  opt_a    TEXT NOT NULL,
  opt_b    TEXT NOT NULL,
  opt_c    TEXT NOT NULL,
  opt_d    TEXT NOT NULL,
  correct  TEXT NOT NULL CHECK (correct IN ('A','B','C','D')),
  points   INTEGER NOT NULL DEFAULT 10,
  active   INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sessions (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id    INTEGER REFERENCES students(id),
  classroom_id  INTEGER REFERENCES classrooms(id),
  bottles_count INTEGER NOT NULL,
  quiz_score    INTEGER NOT NULL DEFAULT 0,
  total_points  INTEGER NOT NULL,
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS bottle_logs (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  delta      INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS quiz_results (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES questions(id),
  chosen      TEXT NOT NULL CHECK (chosen IN ('A','B','C','D')),
  correct     INTEGER NOT NULL
);
