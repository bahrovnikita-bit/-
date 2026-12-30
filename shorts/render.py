import subprocess
import json

def run(args,**kwargs):
    return subprocess.run([str(x) for x in args],check=True,**kwargs)

def probe(path):
    return json.loads(run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",path],capture_output=True,text=True).stdout)

def render(bg,voice,ass,out,music=None):
    duration=float(probe(voice)["format"]["duration"])+.25
    out=out.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y"]
    if bg.suffix==".png":
        cmd+=["-i",bg.resolve()]
        vf="[0:v]scale=2160:3840,zoompan=z='min(zoom+0.00025,1.14)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d="+str(int(duration*30)+3)+":s=1080x1920:fps=30"
    else:
        cmd+=["-stream_loop","-1","-i",bg.resolve()]
        vf="[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.08"
    cmd+=["-i",voice.resolve()]
    vf+=",setsar=1,ass=captions.ass[v]"
    af="[1:a]aresample=48000,apad[voice]"
    if music:
        cmd+=["-stream_loop","-1","-i",music.resolve()]
        af+=";[2:a]aresample=48000,volume=0.10[m];[voice][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
    else:
        af+=";[voice]alimiter=limit=0.95[a]"
    tmp=out.with_name(out.stem+".part.mp4")
    try:
        run(cmd+["-filter_complex_threads","2","-filter_complex",vf+";"+af,"-map","[v]","-map","[a]","-t",f"{duration:.3f}","-c:v","libx264","-preset","veryfast","-crf","20","-threads","4","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",tmp],cwd=ass.resolve().parent)
        info=probe(tmp)
        v=next(s for s in info["streams"] if s["codec_type"]=="video")
        a=next(s for s in info["streams"] if s["codec_type"]=="audio")
        actual=float(info["format"]["duration"])
        assert (v["width"],v["height"],v["codec_name"],v["r_frame_rate"],a["codec_name"])==(1080,1920,"h264","30/1","aac")
        assert abs(actual-duration)<.3
        tmp.replace(out)
        return dict(width=1080,height=1920,fps=30,duration=actual)
    finally:
        tmp.unlink(missing_ok=True)
