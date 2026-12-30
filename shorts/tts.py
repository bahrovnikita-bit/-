import hashlib
import json
from pathlib import Path

async def synthesize(text, folder, voice="ru-RU-DmitryNeural"):
    import edge_tts
    folder.mkdir(parents=True, exist_ok=True)
    audio, meta = folder/"voice.mp3", folder/"words.json"
    key = hashlib.sha256((voice+"\n"+text).encode()).hexdigest()
    if audio.exists() and audio.stat().st_size and meta.exists():
        saved=json.loads(meta.read_text(encoding="utf-8"))
        if saved.get("key")==key and saved.get("words"):
            return audio, saved["words"]
    words=[]
    tmp=folder/"voice.part"
    try:
        with tmp.open("wb") as out:
            stream=edge_tts.Communicate(text, voice, rate="+5%", pitch="-5Hz", boundary="WordBoundary")
            async for c in stream.stream():
                if c["type"]=="audio":
                    out.write(c["data"])
                elif c["type"]=="WordBoundary":
                    start=c["offset"]/1e7
                    words.append(dict(text=c["text"], start=start, end=start+c["duration"]/1e7))
        if not words or not tmp.stat().st_size:
            raise RuntimeError("TTS returned no audio or word timestamps")
        tmp.replace(audio)
        meta.write_text(json.dumps(dict(key=key,words=words),ensure_ascii=False),encoding="utf-8")
    finally:
        tmp.unlink(missing_ok=True)
    return audio,words
