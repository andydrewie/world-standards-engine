"""Reassemble the two deadline scenes against the selected B release.

Inputs: released B directory, camera cache (WATER, GATE, REOPEN), English
and Mandarin mixes, fresh work path. Copy all untouched H.264 packets.
"""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from alternate import inspect, LENGTH, RATE, run
from film import share, SIZES, overlay, subtitles

EDITS = {
    "ruler": (492,570,[("WATER",78)]),
    "lift": (945,1444,[("GATE",249),("REOPEN",250)])
}

def camera(cache,stem,start,shots):
    w,h = SIZES[stem]
    n=start
    for shot,count in shots:
        src=cache/(shot+str(int(h>w))+".mkv")
        with sp.Popen(["ffmpeg","-nostdin","-loglevel","error","-threads","1","-filter_threads","1",
                       "-i",src,"-frames:v",str(count),"-an","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE) as dec:
            for i in range(count):
                buf=dec.stdout.read(w*h*3)
                if len(buf)!=w*h*3:raise ValueError(f"Short negative {src}: {i}")
                picture=overlay(Image.frombytes("RGB",(w,h),buf),n/RATE,zh=stem.endswith("-cmn"))
                yield picture.tobytes()
                n+=1
            if dec.stdout.read() or dec.wait(): raise ValueError(src)


def segment(work,cache,stem,kind, *, edit=None, caption_frames=None):
    start,end,shots=edit if edit is not None else EDITS[kind]
    span = end-start if caption_frames is None else caption_frames
    if not 0 < span <= end-start:
        raise ValueError("Caption interval exceeds clean scene")
    w,h=SIZES[stem]
    out=work/kind
    out.mkdir(exist_ok=True)
    clean=out/(stem+".mp4")
    matrix="setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    options=["-an","-preset","fast","-c:v","libx264","-pix_fmt","yuv420p","-colorspace","bt709",
             "-color_trc","bt709","-color_primaries","bt709"]
    if not clean.exists():
        temp=out/(stem+".part.mp4")
        with sp.Popen(["ffmpeg","-nostdin","-v","error","-y","-filter_threads","1","-f","rawvideo",
                        "-s",f"{w}x{h}","-pix_fmt","rgb24","-r","30","-i","-",
                        "-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"+matrix,
                        *options,"-threads","3","-crf","16",temp],stdin=sp.PIPE) as enc:
            for frame in camera(cache,stem,start,shots): enc.stdin.write(frame)
            enc.stdin.close()
            if enc.wait():raise ValueError("Camera encode failed")
        inspect(temp,end-start)
        temp.rename(clean)
    inspect(clean,end-start)
    print(kind,clean.name,flush=True)
    for lang in (["zh-Hant"] if stem.endswith("-cmn") else ["en","zh-Hant"]):
        ass=out/(stem+"-"+lang+".ass")
        ass.write_text(share.ass(stem,lang))
        movie=ass.with_suffix(".mp4")
        if not movie.exists():
            part=ass.with_suffix(".part.mp4")
            run("-threads","2","-i",clean,"-vf",
                f"setpts=PTS+{start}*512,ass={ass},setpts=PTS-STARTPTS,"+matrix,
                *options,"-frames:v",str(span),"-r","30","-threads","3","-crf","19",part)
            inspect(part,span)
            part.rename(movie)
        inspect(movie,span)
        print(kind,movie.name,flush=True)


def assemble(work,prior,sound,stem):
    old=json.loads(Path(__file__).with_name("selected-b.json").read_text())
    dest=work/"output"
    dest.mkdir(exist_ok=True)
    subtitles(dest)
    lang="cmn" if stem.endswith("-cmn") else "en"
    for sub in (["","-zh-Hant"] if lang=="cmn" else ["","-en","-zh-Hant"]):
        name=stem+sub+".mp4"
        src=prior/name
        if hashlib.sha256(src.read_bytes()).hexdigest()!=old["files"][name]["sha256"]:
            raise ValueError("Mismatched input "+name)
        profile,original=inspect(src,LENGTH)
        expected=original.copy()
        output=dest/name
        with TemporaryDirectory(dir=work) as tmp:
            d=Path(tmp)
            lines=["ffconcat version 1.0"]
            def add(file,length):
                lines.extend([f"file '{file.resolve()}'",f"duration {length/RATE:.9f}"])
            def retained(first,last):
                take=d/f"{first}.mp4"
                run("-ss",str(first/RATE),"-i",src,"-frames:v",str(last-first),"-an","-c:v","copy",take)
                add(take,last-first)
            pos=0
            for key,(start,end,_) in EDITS.items():
                retained(pos,start)
                take=work/key/name
                codec,middle=inspect(take,end-start)
                if codec!=profile:raise ValueError("Incompatible codec "+name)
                expected[start:end]=middle
                add(take,end-start)
                pos=end
            retained(pos,LENGTH)
            recipe=d/"cut.ffconcat"
            recipe.write_text("\n".join(lines)+"\n")
            new=d/"sealed.mp4"
            run("-auto_convert","0","-safe","0","-f","concat","-i",recipe,"-i",sound/(lang+".wav"),
                "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","224k","-ar","48000",
                "-movflags","+faststart",new)
            actual,packets=inspect(new,LENGTH)
            if actual!=profile or packets!=expected:raise ValueError("Frames shifted "+name)
            if output.exists(): raise FileExistsError(output)
            new.rename(output)
        print("matched",name, "1205 original video packets outside both intervals",flush=True)


if __name__=="__main__":
    prior,cache,sound,work=map(lambda s:Path(s).resolve(),sys.argv[1:5])
    work.mkdir(exist_ok=True)
    which=sys.argv[5:]
    for kind in [*EDITS,"finish"]:
        for stem in SIZES:
            if which and kind not in which and kind+":"+stem not in which:continue
            if kind=="finish":assemble(work,prior,sound,stem)
            else:segment(work,cache,stem,kind)
