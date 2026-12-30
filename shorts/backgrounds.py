import os
import random
from pathlib import Path

def procedural(folder, index):
    from PIL import Image, ImageDraw, ImageFilter
    # Original artwork: soft-focus atmospheric lights and vignette.
    folder.mkdir(parents=True,exist_ok=True)
    rng=random.Random(921+index)
    palettes=[((9,18,32),(43,91,133)),((24,13,22),(146,72,48)),((8,27,25),(43,112,92)),((20,13,34),(92,57,140)),((12,20,36),(133,85,66))]
    dark, accent=palettes[index%len(palettes)]
    im=Image.new("RGB",(540,960),dark)
    glow=Image.new("RGB",im.size,dark)
    d=ImageDraw.Draw(glow)
    for _ in range(25):
        x,y=rng.randrange(540),rng.randrange(960)
        r=rng.randrange(8,110)
        c=tuple(int(a*rng.uniform(.25,.95)) for a in accent)
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    im=Image.blend(im,glow.filter(ImageFilter.GaussianBlur(24)),.75)
    path=folder/"background.png"
    im.save(path)
    return path,dict(provider="original procedural artwork",palette=index)

def pexels(query,folder):
    import requests
    key=os.environ.get("PEXELS_API_KEY")
    if not key: raise RuntimeError("Missing PEXELS_API_KEY")
    r=requests.get("https://api.pexels.com/v1/videos/search",headers={"Authorization":key},params={"query":query,"orientation":"portrait","per_page":15,"min_duration":10},timeout=30)
    r.raise_for_status()
    candidates=[]
    for v in r.json().get("videos",[]):
        for f in v.get("video_files",[]):
            w,h=f.get("width") or 0,f.get("height") or 0
            if 0<w<h and f.get("file_type")=="video/mp4" and f.get("link"):
                candidates.append(((w<720,abs(w-1080),abs(w/h-9/16)),v,f))
    if not candidates: raise RuntimeError("No matching Pexels background")
    _,v,f=min(candidates,key=lambda x:x[0])
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/"background.mp4"
    with requests.get(f["link"],stream=True,timeout=(15,90)) as res:
        res.raise_for_status()
        with path.open("wb") as out:
            for chunk in res.iter_content(1024*1024): out.write(chunk)
    return path,dict(provider="Pexels",url=v.get("url"),author=v.get("user",{}).get("name"),author_url=v.get("user",{}).get("url"))
