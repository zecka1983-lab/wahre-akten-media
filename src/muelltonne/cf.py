import sys, json, base64, urllib.request
ACC=open("/tmp/work/gen/acc.txt").read().strip()
def gen(prompt, out, steps=6, seed=None):
    body={"prompt":prompt,"steps":steps}
    r=urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-1-schnell",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    d=json.load(urllib.request.urlopen(r,timeout=120))
    if not d.get("success"): raise RuntimeError(str(d)[:300])
    open(out,"wb").write(base64.b64decode(d["result"]["image"]))
if __name__=="__main__": gen(sys.argv[1],sys.argv[2],seed=int(sys.argv[3]) if len(sys.argv)>3 else None)
