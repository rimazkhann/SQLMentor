from pathlib import Path
import sqlite3
ROOT=Path(__file__).resolve().parents[1]
def initialise(path=None, variant=0):
    path=Path(path or ROOT/'instance/practice.db'); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): return
    with sqlite3.connect(path) as con:
        con.executescript((ROOT/'database/practice_schema.sql').read_text())
        con.executescript((ROOT/'database/practice_seed.sql').read_text())
        if variant:
            con.execute("INSERT INTO students VALUES (13,'Asha',20,2)")
            con.execute("INSERT INTO students VALUES (14,'Zoe',28,NULL)")
            con.execute("UPDATE students SET age=26 WHERE id=4")
if __name__=='__main__': initialise()
