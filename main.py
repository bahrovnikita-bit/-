import argparse
import asyncio
import json
import os
from pathlib import Path
from shorts.scenarios import SCENARIOS
from shorts.tts import synthesize
from shorts.subtitles import write_ass
from shorts.backgrounds import procedural,pexels
from shorts.render import render,run

async def main():
    p=argparse.ArgumentParser()
    p.add_argument("--limit",type=int,choices=range(1,6),default=5)
    p.add_argument("--pexels",action="store_true")
    p.add_argument("--background",type=Path)
    p.add_argument("--music",type=Path)
    p.add_argument("--smoke",action="store_true")
    args=p.parse_args()
    if args.smoke:
        folder=Path("work/smoke")
        folder.mkdir(parents=True,exist_ok=True)
        voice=folder/"test.wav"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","sine=frequency=440:duration=2",voice])
        words=[dict(text="Технический",start=0,end=.8),dict(text="тест",start=.8,end=1.8)]
        bg,_=procedural(folder,0)
        print(render(bg,voice,write_ass(words,folder/"captions.ass"),Path("work/smoke/test.mp4")))
        return
    for i,s in enumerate(SCENARIOS[:args.limit]):
        folder=Path("work")/s["id"]
        voice,words=await synthesize(s["text"],folder,os.getenv("TTS_VOICE","ru-RU-DmitryNeural"))
        ass=write_ass(words,folder/"captions.ass")
        if args.background:
            bg,source=args.background,dict(provider="local",file=args.background.name)
        elif args.pexels:
            bg,source=pexels(s["query"],folder)
        else:
            bg,source=procedural(folder,i)
        out=Path("output")/f'short_{s["id"]}.mp4'
        info=render(bg,voice,ass,out,args.music)
        out.with_suffix(".json").write_text(json.dumps(dict(**s,source=source,render=info),ensure_ascii=False,indent=2),encoding="utf-8")
        print(out,info,flush=True)

if __name__=="__main__":
    asyncio.run(main())
