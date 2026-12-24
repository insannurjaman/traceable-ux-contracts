"""Produce genuine MCP retrieval receipts for each contract topic, entirely offline."""
import hashlib
import json
import os
import pathlib
import subprocess
import tempfile
from qa import QUERIES, evaluate

ROOT=pathlib.Path(__file__).resolve().parent
BIN=ROOT/"node_modules"/".bin"
EVIDENCE=ROOT/"evidence"
PACK=EVIDENCE/"skills.v5"

def run(*args, **kwargs):
    proc=subprocess.run([str(x) for x in args],check=True,capture_output=True,text=True,timeout=30,**kwargs)
    return proc.stdout

def main():
    with tempfile.TemporaryDirectory(prefix="knolo-ux-") as tmp:
        temp=pathlib.Path(tmp)
        audit=temp/"audit"; audit.mkdir()
        config=temp/"mount.json"
        env=dict(os.environ,HOME=tmp)
        run(BIN/"knolo","mount","add","sha256:"+hashlib.sha256(PACK.read_bytes()).hexdigest(),"--path",PACK,"--policy",EVIDENCE/"policy.json","--config",config,"--id","skills","--agent","receiver","--audit-dir",audit,env=env)
        child=subprocess.Popen([str(BIN/"knolo-mcp"),"--config",str(config)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1,env=env)
        i=0
        def call(method, params):
            nonlocal i
            i+=1
            child.stdin.write(json.dumps({"jsonrpc":"2.0","id":i,"method":method,"params":params})+"\n");child.stdin.flush()
            while True:
                line=child.stdout.readline()
                if not line:
                    raise RuntimeError("MCP exited")
                reply=json.loads(line)
                if reply.get("id")==i:
                    if "error" in reply: raise RuntimeError(reply)
                    result=reply["result"]
                    if result.get("isError"): raise RuntimeError(result)
                    return result
        results={}
        try:
            call("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"ux-contract-demo","version":"1.0.0"}})
            child.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n");child.stdin.flush()
            for topic,question in QUERIES.items():
                answer=call("tools/call",{"name":"knolo_search","arguments":{"query":question,"imageIds":["skills"]}})["structuredContent"]
                hits=answer["hits"]
                hit=hits[0]
                loaded=call("tools/call",{"name":"knolo_get","arguments":{"imageId":hit["imageId"],"objectId":hit["objectId"],"stateRoot":hit["stateRoot"]}})["structuredContent"]["content"]
                assert loaded.startswith("source: skills/"+topic+"/SKILL.md\n"), (topic, loaded[:200])
                receipt=answer["receipts"][0]["receiptId"]
                file=EVIDENCE/(topic+".receipt.json")
                run(BIN/"knolo","receipt","export",receipt,"--audit-dir",audit,"--policy",EVIDENCE/"policy.json","--out",file,"--redact",env=env)
                verification=json.loads(run(BIN/"knolo","receipt","verify",file,"--pack",PACK,env=env))
                citation=json.loads(run(BIN/"knolo","receipt","cite",file,"--pack",PACK,env=env))
                assert verification["ok"]
                (EVIDENCE/(topic+".verify.json")).write_text(json.dumps(verification,indent=2)+"\n")
                (EVIDENCE/(topic+".cite.json")).write_text(json.dumps(citation,indent=2)+"\n")
                results[topic]={"query":question,"objectId":hit["objectId"],"receiptId":receipt,"verification":True,"bundle":file.name}
                print(topic, "verified", receipt)
        finally:
            child.terminate()
            child.wait(timeout=5)
        # Negative test: a modified pack must fail verification, not produce a citation.
        corrupted=temp/"corrupted.v5"
        data=bytearray(PACK.read_bytes());data[len(data)//2]^=1;corrupted.write_bytes(data)
        negative=subprocess.run([str(BIN/"knolo"),"receipt","verify",str(EVIDENCE/"dialog-focus.receipt.json"),"--pack",str(corrupted)],capture_output=True,text=True,env=env,timeout=30)
        assert negative.returncode != 0, "modified pack was accepted"
        report=[evaluate(f) | {"evidence":results[evaluate(f)["topic"]]} for f in json.loads((ROOT/"fixtures.json").read_text())]
        (EVIDENCE/"contract-report.json").write_text(json.dumps(report,indent=2)+"\n")
        (EVIDENCE/"retrieval-summary.json").write_text(json.dumps({"topics":results,"tamperedPackRejected":True},indent=2)+"\n")
        print("Tamper check passed; report generated.")
if __name__=="__main__":
    main()
