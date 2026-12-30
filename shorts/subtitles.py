from pathlib import Path

def stamp(t):
    cs=max(0,round(t*100))
    return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"

def safe(s):
    return s.replace("\\","／").replace("{","(").replace("}",")").replace("\n"," ")

def write_ass(words,path):
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,68,&H00FFFFFF,&H0000FFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,2,5,85,155,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    groups=[]
    for w in words:
        if not groups or len(groups[-1])>=3 or len(" ".join(x["text"] for x in groups[-1]+[w]))>22 or w["start"]-groups[-1][-1]["end"]>.35:
            groups.append([])
        groups[-1].append(w)
    lines=[]
    for gi,g in enumerate(groups):
        for i,w in enumerate(g):
            end=g[i+1]["start"] if i+1<len(g) else min(w["end"]+.15,groups[gi+1][0]["start"]) if gi+1<len(groups) else w["end"]+.15
            if stamp(end)==stamp(w["start"]) or end<=w["start"]: continue
            phrase=" ".join((r"{\c&H00E8FF&}" if j==i else r"{\c&HFFFFFF&}")+safe(x["text"]) for j,x in enumerate(g))
            lines.append(f'Dialogue: 0,{stamp(w["start"])},{stamp(end)},Default,,0,0,0,,{phrase}')
    if not lines: raise ValueError("Empty subtitles")
    path.write_text(header+"\n".join(lines)+"\n",encoding="utf-8-sig")
    return path
