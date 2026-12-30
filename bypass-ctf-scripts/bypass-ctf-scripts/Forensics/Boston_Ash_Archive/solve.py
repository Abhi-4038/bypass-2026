import sqlite3
c = sqlite3.connect("Boston_Ash_Archive.sqlite")
c.text_factory = bytes
print(c.execute("pragma integrity_check").fetchall())
for name, in c.execute("select name from sqlite_master where type='table'").fetchall():
    print(name, c.execute(f"select count(*) from {name.decode()}").fetchone())
Table
Rows
What it holds
volume
1
