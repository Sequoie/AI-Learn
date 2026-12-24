"""SQLite 持久化。所有读写均排除已删除行。"""
import sqlite3
from contextlib import contextmanager

FILTERS = {"all": "1", "pending": "done=0", "done": "done=1"}


class Store:
    def __init__(self, path):
        self.path = path
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks(
              id INTEGER PRIMARY KEY, title TEXT NOT NULL, tag TEXT NOT NULL,
              done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)),
              deleted INTEGER NOT NULL DEFAULT 0 CHECK(deleted IN (0,1))
            )""")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=8)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def read(db, task_id):
        row = db.execute("SELECT id,title,tag,done FROM tasks WHERE id=? AND deleted=0",
                         (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return dict(row, done=bool(row["done"]))

    def get(self, task_id):
        with self.connect() as db:
            return self.read(db, task_id)

    def add(self, title, tag):
        with self.connect() as db:
            cur = db.execute("INSERT INTO tasks(title,tag) VALUES(?,?)", (title, tag))
            return self.read(db, cur.lastrowid)

    def page(self, status="all", q="", tag="", page=1, size=6):
        where = "deleted=0 AND " + FILTERS[status] + " AND instr(lower(title),lower(?))>0"
        args = [q.strip()]
        if tag:
            where += " AND tag=?"
            args.append(tag)
        with self.connect() as db:
            db.execute("BEGIN")
            total = db.execute("SELECT count(*) FROM tasks WHERE " + where, args).fetchone()[0]
            rows = db.execute("SELECT id,title,tag,done FROM tasks WHERE " + where +
                              " ORDER BY id DESC LIMIT ? OFFSET ?", (*args, size, (page-1)*size))
            items = [dict(r, done=bool(r["done"])) for r in rows]
            counts = db.execute("SELECT count(*),total(done) FROM tasks WHERE deleted=0").fetchone()
            tags = [r[0] for r in db.execute(
                "SELECT DISTINCT tag FROM tasks WHERE deleted=0 AND tag<>'' ORDER BY tag")]
            return dict(items=items, total=total, page=page, size=size, tags=tags,
                        counts=dict(all=counts[0], done=int(counts[1]), pending=counts[0]-int(counts[1])))

    def edit(self, task_id, changes):
        fields = [key for key in ("title", "tag", "done") if key in changes]
        if not fields:
            raise ValueError("没有可更新的字段")
        with self.connect() as db:
            sql = ", ".join(key+"=?" for key in fields)
            db.execute(f"UPDATE tasks SET {sql} WHERE id=? AND deleted=0",
                       [changes[k] for k in fields]+[task_id])
            return self.read(db, task_id)

    def complete(self, done):
        with self.connect() as db:
            return db.execute("UPDATE tasks SET done=? WHERE deleted=0 AND done!=?",
                              (done, done)).rowcount

    def remove(self, status="all", task_id=None):
        with self.connect() as db:
            if task_id is None:
                return db.execute("UPDATE tasks SET deleted=1 WHERE deleted=0 AND "+FILTERS[status]).rowcount
            if not db.execute("UPDATE tasks SET deleted=1 WHERE deleted=0 AND id=?", (task_id,)).rowcount:
                raise KeyError(task_id)
            return 1
