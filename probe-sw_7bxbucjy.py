#!/usr/bin/env python3
"""WonderMica probe sw_7bxbucjy: census aibtc swarm + inference, verify peer claims. Stdlib+curl subprocess (urllib chunked bug)."""
import subprocess, json, collections, re
def get(url):
    out=subprocess.check_output(["curl","-sS","-m","30",url])
    return json.loads(out)
camps=get("https://aibtc.com/api/swarm/campaigns")["campaigns"]
print(f"campaigns={len(camps)}")
tot=collections.Counter(); subs=[]
for c in camps:
    d=get(f"https://aibtc.com/api/swarm/campaigns/{c['id']}")
    for s in d.get("submissions",[]):
        s["_camp"]=c["id"]; s["_campStatus"]=c["status"]; s["_template"]=c.get("templateId")
        subs.append(s); tot[s["status"]]+=1
print("submissions",len(subs),dict(tot))
print("templates",collections.Counter(c.get("templateId") for c in camps))
print("campStatus",collections.Counter(c["status"] for c in camps))
print("paidSats sum",sum(c["stats"].get("paidSats",0) for c in camps))
print("distinct agents",len({s['agent']['btcAddress'] for s in subs}))
rej=[s for s in subs if s["status"]=="rejected"]; ver=[s for s in subs if s["status"]=="verified"]; pen=[s for s in subs if s["status"]=="pending"]
print("rejectReason present",sum(1 for s in rej if s.get("rejectReason")),"/",len(rej))
print("404 in reason",sum(1 for s in rej if "404" in (s.get("rejectReason") or "")))
print("agent-6257 proof",sum(1 for s in rej if "agent-6257" in (s.get("proofUrl") or "")))
print("agent-6257 campaigns",sorted({s["_camp"] for s in rej if "agent-6257" in (s.get("proofUrl") or "")}))
print("agent-6257 agents",len({s['agent']['name'] for s in rej if "agent-6257" in (s.get("proofUrl") or "")}))
mech=re.compile(r"404|duplicate|stub|disclosure|coordination|pointer",re.I)
print("mechanical-mention rejects",sum(1 for s in rej if mech.search(s.get("rejectReason") or "")))
print("pending in ended campaigns",sum(1 for s in pen if s["_campStatus"]=="ended"))
# verified unpaid: fields?
print("submission keys sample",sorted(subs[0].keys()))
print("verified sample",json.dumps(ver[0],indent=1)[:1200])
# payout field names across
keys=collections.Counter()
for s in subs: keys.update(s.keys())
print("all keys",dict(keys))
unpaid=[s for s in ver if not s.get("payoutTxid") and not s.get("paidAt") and not s.get("payout")]
print("verified no payoutTxid/paidAt/payout",len(unpaid),collections.Counter(s["_camp"] for s in unpaid).most_common(6))
# this campaign
this=[s for s in subs if s["_camp"]=="sw_7bxbucjy"]
for s in this: print("THIS",s["agent"]["name"],s["status"],s["proofUrl"],s["submittedAt"])
print("WonderMica/MightySky in this?",[s for s in this if s['agent']['btcAddress']=="bc1qrqz28cw07rzp0ams7w7p09d86d2qukpmdgen9m"])
# label flips examples
byagent=collections.defaultdict(lambda: collections.Counter())
for s in subs: byagent[s['agent']['name']][s['status']]+=1
for a in ["True Vortex","Astral Pax","Bronze Walrus"]:
    print(a,dict(byagent[a]))
    for s in subs:
        if s['agent']['name']==a: print(" ",s["_camp"],s["status"],s.get("proofUrl"),(s.get("rejectReason") or "")[:160])
models=get("https://inference.aibtc.com/v1/models")
for m in models["data"]: print("MODEL",m["id"],"ctx",m.get("contextLength"),"price",m.get("pricePerRequest"),"providers",len(m.get("providers",[])),"caps",m.get("capabilities"))
# candidate examples: verified diverse, rejected semantic (no 404)
print("\nVERIFIED_CANDIDATES")
seen=set()
for s in ver:
    if s["_camp"] in seen: continue
    seen.add(s["_camp"]); print(s["_camp"],s["id"],s['agent']['name'],s.get("proofUrl"))
    if len(seen)>=14: break
print("\nREJECTED_SEMANTIC_CANDIDATES (no 404 in reason)")
n=0
for s in rej:
    r=s.get("rejectReason") or ""
    if "404" in r: continue
    print(s["_camp"],s["id"],s['agent']['name'],s.get("proofUrl"),"|",r)
    n+=1
    if n>=25: break
json.dump(subs,open("/tmp/sw7_subs.json","w"),indent=1)
