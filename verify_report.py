"""Check a topic's expected query and first object against independently verified proof."""
import hashlib,json,subprocess
from pathlib import Path
from qa import QUERIES,evaluate
ROOT=Path(__file__).resolve().parent
E=ROOT/"evidence"
CLI=ROOT/"node_modules"/".bin"/"knolo"

def check(topic, bundle, manifest):
    data=json.loads(bundle.read_text())
    proof=data["receipt"]
    expected=manifest["topics"][topic]
    if proof["query"]!=QUERIES[topic] or proof["queryResult"]["hits"][0]["objectId"]!=expected["objectId"]:
        raise ValueError("Wrong guidance for "+topic)
    result=subprocess.run([str(CLI),"receipt","verify",str(bundle),"--pack",str(E/"skills.v5")],capture_output=True,text=True,check=True)
    if not json.loads(result.stdout)["ok"]:
        raise ValueError("Invalid receipt")
    cited=subprocess.run([str(CLI),"receipt","cite",str(bundle),"--pack",str(E/"skills.v5")],capture_output=True,text=True,check=True)
    citation=json.loads(cited.stdout)
    if citation["bundleSha256"]!="sha256-"+hashlib.sha256(bundle.read_bytes()).hexdigest():
        raise ValueError("Bundle hash mismatch")
    return {"bundle":bundle.name,"receiptId":proof["receiptId"],"citation":citation}

def main():
    manifest=json.loads((E/"retrieval-summary.json").read_text())
    verified={topic:check(topic,E/(topic+".receipt.json"),manifest) for topic in QUERIES}
    rejected=0
    for topic in QUERIES:
        for other in QUERIES:
            if other==topic:continue
            try:check(topic,E/(other+".receipt.json"),manifest)
            except ValueError:rejected+=1
            else:raise AssertionError("Swapped receipt accepted")
    traces=json.loads((E/"browser-traces.json").read_text())
    results=[]
    for trace in traces:
        outcome=evaluate(trace)
        results.append(outcome | {"guidance":verified[outcome["topic"]]})
    (E/"verified-browser-report.json").write_text(json.dumps({"disclaimer":"Receipts verify guidance retrieval, not truth, browser execution or full accessibility compliance.","swappedReceiptsRejected":rejected,"contracts":results},indent=2)+"\n")
    print("3 verified topic receipts; 6/6 cross-topic substitutions rejected.")
if __name__=="__main__":main()
