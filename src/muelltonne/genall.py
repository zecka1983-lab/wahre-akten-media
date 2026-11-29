import sys, time
sys.path.insert(0,"/tmp/work/make2")
from cf import gen
from concurrent.futures import ThreadPoolExecutor
ST="flat 2D cartoon illustration, thick dark outlines, bold flat colors, isolated single object on plain white background, no text, no shadow"
J={
"banana":f"a single banana peel, funny, glossy, {ST}",
"gelber_sack":f"a yellow plastic garbage bag tied at the top, stuffed full, with an angry funny face, {ST}",
"yogurt":f"an empty yoghurt cup with a spoon, small, with a sweaty worried face, {ST}",
"bottles":f"five plastic deposit bottles with green caps standing in a row, shiny, {ST}",
"braune_tonne":f"a funny cartoon brown wheelie compost bin with a grumpy sleepy face and a banana peel hanging out, {ST}",
"papiertonne":f"a funny cartoon blue wheelie paper bin lawyer wearing small round glasses and a red tie, holding a briefcase, stern, {ST}",
"nachbarin":f"an elderly neighbour woman with curly grey hair and glasses looking through huge binoculars out of an apartment window, creepy and funny, cartoon, flat colors, thick outlines, plain white background, no text",
"sperrmuell":f"a big messy pile of old bulky waste on the street: ripped sofa, old fridge, mattress, broken chair, creepy funny, {ST}",
"bg_yard":"flat 2D cartoon illustration of a german apartment building backyard with a row of colorful trash bins area, brick wall, bicycles, a fence, evening light, empty, no characters, no text, wide scene",
}
def job(k):
    for a in range(4):
        try: gen(J[k],f"/tmp/work/de/props/{k}.jpg",steps=6); return k,"ok"
        except Exception as e: err=str(e)[:80]; time.sleep(2+a*2)
    return k,"FAIL "+err
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(job,J): print(*r,flush=True)
