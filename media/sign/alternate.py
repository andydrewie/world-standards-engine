"""Replace only PRICE and FACT in an existing full-view print.

Use an isolated alternate-camera cache. Refuse open or incompatible GOPs,
changed audio, shifted edits and any change outside the two shots.
"""

from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

from film import share, SIZES

START, END, LENGTH, RATE = 570, 945, 1782, 30


def run(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-filter_threads", "1", *args], check=True)


def inspect(movie, count):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v", "-show_packets", "-show_streams",
        "-show_entries", "packet=pts,dts,flags,data_hash:stream=time_base,extradata_hash",
        "-show_data_hash", "SHA256", "-of", "json", movie])
    report = json.loads(raw)
    stream, = report["streams"]
    frames = report["packets"]
    if (len(frames) != count or stream["time_base"] != "1/15360"
            or sorted(f["pts"] for f in frames) != [n*512 for n in range(count)]
            or any(f["dts"] != (n-2)*512 for n,f in enumerate(frames))):
        raise ValueError(f"{movie} has unexpected timing")
    if count == LENGTH and any("K" not in frames[n]["flags"] or frames[n]["pts"] != n*512
                               for n in (START, END)):
        raise ValueError(f"{movie} needs an independent frame at each edit")
    return stream["extradata_hash"], [f["data_hash"] for f in frames]


def encode(cache, name, language, work):
    label = name + ("-"+language if language else "")
    clip = work/(label + ".mp4")
    matrix = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    encode = ["-an", "-preset", "fast", "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709"]
    if language:
        ass = work/"dialogue.ass"
        ass.write_text(share.ass(name, language))
        run("-threads","2","-i",work/(name+".mp4"), "-vf",
            f"setpts=PTS+19/TB,ass={ass},setpts=PTS-19/TB,"+matrix, *encode,
            "-r","30","-threads","4","-crf","19",clip)
    else:
        w,h = SIZES[name]
        tall = int(h>w)
        folder = cache/("translated" if name.endswith("-cmn") else "negative")
        # Match the original camera-to-RGB conversion and encoder.
        with subprocess.Popen(["ffmpeg","-nostdin","-v","error","-n","-filter_threads","1",
                               "-f","rawvideo","-s",f"{w}x{h}","-pix_fmt","rgb24","-r","30","-i","-",
                               "-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"+matrix,
                               *encode,"-threads","3","-crf","16",clip], stdin=subprocess.PIPE) as proc:
            for shot in ("PRICE","FACT"):
                subprocess.run(["ffmpeg","-v","error","-threads","1","-filter_threads","1",
                                "-i",folder/f"{shot}{tall}.mkv","-pix_fmt","rgb24",
                                "-fps_mode","passthrough","-f","rawvideo","-"],
                               stdout=proc.stdin, check=True)
            proc.stdin.close()
            if proc.wait():
                raise ValueError("Could not encode "+label)
    return clip


def splice(src, clip, dest, temp, *, start=START, end=END):
    profile, original = inspect(src, LENGTH)
    replacement, insert = inspect(clip, end-start)
    if replacement != profile:
        raise ValueError("H.264 parameter sets differ for "+src.name)
    head, tail = temp/"opening.mp4", temp/"return.mp4"
    run("-i",src,"-frames:v",str(start),"-an","-c:v","copy",head)
    run("-ss",str(end/RATE),"-i",src,"-an","-c:v","copy",tail)
    edit = temp/"join.ffconcat"
    edit.write_text(f"ffconcat version 1.0\nfile opening.mp4\nduration {start/RATE:.9f}\nfile '{clip}'\nduration {(end-start)/RATE:.9f}\nfile return.mp4\n")
    result = temp/"full.mp4"
    run("-auto_convert","0","-safe","0","-f","concat","-i",edit,"-i",src,
        "-map","0:v","-map","1:a","-c","copy","-movflags","+faststart",result)
    final_profile, actual = inspect(result, LENGTH)
    def audio(path):
        return subprocess.check_output(["ffmpeg","-v","error","-i",path,"-map","0:a",
                                        "-c","copy","-f","hash","-hash","sha256","-"])
    if (final_profile != profile or actual != original[:start]+insert+original[end:]
            or audio(result) != audio(src)):
        raise ValueError("Unexpected change to picture or sound in "+src.name)
    result.rename(dest)


def build(full, camera, name):
    out = camera/"out"
    out.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=camera) as d:
        for lang in (["", "zh-Hant"] if name.endswith("-cmn") else ["","en","zh-Hant"]):
            clip = encode(camera, name, lang, Path(d))
            target = out/clip.name
            if target.exists():
                raise FileExistsError(target)
            with TemporaryDirectory(dir=camera) as temp:
                splice(full/clip.name, clip, target, Path(temp))
            print(target.name, "unchanged audio and 1,407 surrounding video packets", flush=True)


if __name__ == "__main__":
    full, camera = (Path(s).resolve() for s in sys.argv[1:3])
    for name in sys.argv[3:] or SIZES:
        build(full,camera,name)
    for path in (*full.glob("*.srt"), *full.glob("*.vtt")):
        (camera/"out"/path.name).write_bytes(path.read_bytes())
