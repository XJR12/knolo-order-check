"""Offline Knolo V5 demo: python demo.py path/to/tool-root new-empty-work-directory"""
import os,subprocess as sp,sys,json,shutil,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
tools=Path(sys.argv[1]).resolve()/"node_modules"/"@knolo"
home=Path(sys.argv[2]).resolve()
home.mkdir(exist_ok=False,parents=True)
for part in ("empty","tmp","audit"): (home/part).mkdir()
shutil.copytree(root/"skills",home/"skills")
env={k:v for k,v in os.environ.items() if k.upper() in ("PATH","SYSTEMROOT","WINDIR","PATHEXT","COMSPEC","LANG")}
env.update(HOME=str(home),USERPROFILE=str(home),TEMP=str(home/"tmp"),TMP=str(home/"tmp"),TMPDIR=str(home/"tmp"))
def call(tool,*args,stdin=""):
    cmd=["node",str(tools/tool/"bin"/{"cli":"knolo","box":"knolo-box","mcp":"knolo-mcp"}[tool])+".mjs",*map(str,args)]
    proc=sp.run(cmd,input=stdin,capture_output=True,cwd=home,env=env,timeout=30,encoding="utf8")
    if proc.returncode:
        raise RuntimeError((tool,args,proc.stdout[:400],proc.stderr[:600]))
    return proc.stdout
def cli(*args):return call("cli",*args)
def save(name,s): (home/name).write_text(s,encoding="utf8")
config=home/"box.json"
call("box","init","--config",config,"--skills",home/"skills","--managed-skills",home/"empty","--agent","publisher")
call("box","build","--config",config)
area=home/".knolo"/"box"
image=area/"skills.v5"
pin=hashlib.sha256(image.read_bytes()).hexdigest()
print("image",len(image.read_bytes()),pin)
policy=area/"policy.json"
save("integrity.txt",cli("verify",image))
mount=home/"mount.json"
cli("mount","add","sha256:"+pin,"--path",image,"--policy",policy,"--config",mount,"--id","orders","--agent","receiver","--audit-dir",home/"audit")
def rpc(method,params,num=None):
    body=dict(jsonrpc="2.0",method=method,params=params)
    if num:body["id"]=num
    return json.dumps(body)+"\n"
for topic,term,expected in [("settlement","R6 settlement","3000 cents"),("identity","identity trap","300 cents")]:
    before=set((home/"audit").glob("*.json"))
    msg=rpc("initialize",dict(protocolVersion="2025-03-26",capabilities={},clientInfo=dict(name="orders",version="1.0")),1)
    msg+=rpc("notifications/initialized",{})
    msg+=rpc("tools/call",dict(name="knolo_search",arguments=dict(query=term,limit=1)),2)
    import threading
    with sp.Popen(["node",str(tools/"mcp"/"bin"/"knolo-mcp.mjs"),"--config",str(mount)],stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,cwd=home,env=env,encoding="utf8") as server:
        timer=threading.Timer(20,server.kill)
        timer.start()
        try:
            raw=""
            for line in msg.splitlines():
                server.stdin.write(line+"\n")
                server.stdin.flush()
                if "id" in json.loads(line):
                    raw+=server.stdout.readline()
            server.stdin.close()
            if server.wait(timeout=5):raise RuntimeError(server.stderr.read()[:300])
        finally:
            timer.cancel()
    save(topic+"-rpc.jsonl",raw)
    resp=[json.loads(line) for line in raw.splitlines() if line.startswith("{")]
    answer=next((r for r in resp if r.get("id")==2),{})
    if expected not in json.dumps(answer):
        raise ValueError(str(answer)[:470])
    (audit,)=set((home/"audit").glob("*.json"))-before
    bundle=home/(topic+".json")
    cli("receipt","export",audit.stem,"--config",mount,"--out",bundle)
    for op in ["verify","cite"]:
        res=cli("receipt",op,bundle,"--pack",image)
        info=json.loads(res)
        if op=="verify" and (info.get("ok")!=True or info.get("byteSha256")!=pin or info.get("decision")!="allow"):
            raise ValueError("receipt verification failed")
        if op=="cite" and (info["pack"]["byteSha256"]!=pin or info["bundleSha256"]!="sha256-"+hashlib.sha256(bundle.read_bytes()).hexdigest()):
            raise ValueError("unexpected citation target")
        save(topic+"-"+op+".txt",res)
    print(topic,"MCP query + export + verify + cite OK")
