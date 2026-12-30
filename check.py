"""Offline independent row-level checks. Run with Python 3.10+ and SQLite 3.25+."""
import csv, io, itertools, json, runpy, sqlite3
from pathlib import Path
base=Path(__file__).resolve().parent
classify=runpy.run_path(str(base/"probe.py"))["classify"]
sql=(base/"oracle.sql").read_text(encoding="utf-8-sig")
db=sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders(row_id INTEGER PRIMARY KEY,order_id TEXT,amount_cents INTEGER)")
def check(data,expected=None):
    table=[(i,key,amt) for i,(key,amt) in enumerate(data,1)]
    stream=io.StringIO()
    csv.writer(stream).writerows([("row_id","order_id","amount_cents"),*table])
    stream.seek(0)
    groups=classify(stream)
    left=sorted((i,status) for status,indices in groups.items() for i in indices)
    db.execute("DELETE FROM orders")
    db.executemany("INSERT INTO orders VALUES (?,?,?)",reversed(table))
    right=db.execute(sql).fetchall()
    if left!=right or [i for i,status in left]!=list(range(1,len(table)+1)):
        raise ValueError((data,left,right))
    if expected is not None and [v for i,v in left]!=expected:
        raise ValueError((data,expected,left))
    return groups["accepted"],sum(table[i-1][2] for i in groups["accepted"])
with (base/"fixture.csv").open(encoding="utf-8-sig",newline="") as f:
    data=[(r["order_id"],int(r["amount_cents"])) for r in csv.DictReader(f)]
r6=check(data,["accepted","duplicate","conflict","conflict","accepted","missing"])
if r6!=([1,5],3000):raise ValueError(r6)
print("R6",r6)
trap=check([("A",100),("A",100),("B",200)],["accepted","duplicate","accepted"])
if trap!=([1,3],300):raise ValueError(trap)
print("Row identity",trap,"last-wins would keep [2,3] for the same 300 cents")
cases=json.loads((base/"cases.json").read_text(encoding="utf-8-sig"))
for c in cases:check(c["rows"],c["expected"])
print("Fixed boundary cases",len(cases))
count=0
for n in range(4):
    for batch in itertools.product([("01",0),(" 01 ",5),("1",0),("1",5),(" ",7),("A",8),("a",8),("\t",4)],repeat=n):
        check(batch)
        count+=1
print("All batches of length 0 to 3 from 8 rows",count)
print("PASS Python and SQLite agree on",count+len(cases)+2,"batches, including row identities")
