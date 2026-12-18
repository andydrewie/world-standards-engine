"""Recheck the four source and four related open-caption cuts in a private, staged copy."""
import argparse
import json
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
from operations.commerce_site import BASE, file_hash, verify, check


def examine(root, meta, name):
    file = root/"before"/name
    sha = file_hash(file)
    check(sha == meta["distributionFiles"][name],name)
    probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=codec_name,codec_type,width,height,duration,channels,nb_frames:format=duration","-of","json",file]))
    video, = (s for s in probe["streams"] if s["codec_type"] == "video")
    audio, = (s for s in probe["streams"] if s["codec_type"] == "audio")
    expected = (1080,1920) if name.startswith("portrait") else (1920,1080)
    check((video["width"],video["height"]) == expected,"film geometry "+name)
    check(abs(float(probe["format"]["duration"])-59.4)<.1,"wrong duration "+name)
    for stream in (video,audio):
        check(abs(float(stream["duration"])-59.4)<.1,"unexpected stream length "+name)
    check(audio["channels"]>0 and int(audio["nb_frames"])>1000 and int(video["nb_frames"])>1000,name)
    # Decode both streams and test for audio signal. No files are written.
    decoded=subprocess.run(["ffmpeg","-nostdin","-xerror","-threads","2","-hide_banner",
        "-nostats","-i",str(file),"-map","0:v:0","-map","0:a:0","-af","volumedetect",
        "-f","null","-"],capture_output=True,text=True,check=True)
    lines=[line.split("mean_volume: ")[1].split()[0] for line in decoded.stderr.splitlines() if "mean_volume: " in line]
    check(len(lines)==1 and -65<float(lines[0])<0,"no usable mean-level reading "+name)
    return dict(file=name,sha256=sha,width=video["width"],height=video["height"],
                video=video["codec_name"],audio=audio["codec_name"],duration=probe["format"]["duration"],
                frames=video["nb_frames"],meanAudioDb=lines[0])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    args=p.parse_args()
    meta=verify(args.base,original=True)
    names=[aspect+suffix+".mp4" for aspect in ("portrait","landscape") for suffix in
           ("","-cmn","-en","-cmn-zh-Hant")]
    with ThreadPoolExecutor(2) as t:
        rows=list(t.map(lambda n:examine(args.base,meta,n),names))
    print(json.dumps(dict(filmBase=BASE,imagesAndAudio=rows),indent=2))


if __name__=="__main__":
    main()
