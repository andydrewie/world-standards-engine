"""Local passage extraction for trusted synthetic inputs, outside the decision evaluator.

No filename or URL input. Native decoders are optional and are not a secure upload
boundary. Every result requires human inspection against the original, including
when two passages agree. A failed capture yields no partial list.
"""
from __future__ import annotations

from fractions import Fraction
from io import BytesIO
import json
import os
import re
import selectors
import struct
import subprocess
import sys
import time
import unicodedata
import wave
import zlib

MAX_BYTES = 8 * 1024 * 1024
MAX_CHARS = 8192
MAX_PAGES = 8
MAX_AUDIO_SECONDS = 20
MAX_VIDEO_SECONDS = 10
MAX_PIXELS = 8_388_608
RATE = 16_000
_FAILURE = "Cannot read this local capture. Check the format, limits and installed tools."
_PNG = b"\x89PNG\r\n\x1a\n"


def _require(ok):
    if not ok:
        raise ValueError(_FAILURE)


def _tool(command, raw, *, limit=65_536, timeout=8):
    """Linux only. Anonymous seekable input, bounded pipe output, no shell or stderr."""
    _require(hasattr(os, "memfd_create"))
    with os.fdopen(os.memfd_create("local-capture"), "w+b") as source:
        source.write(raw)
        source.seek(0)
        env = dict(os.environ, OMP_THREAD_LIMIT="1", LC_ALL="C.UTF-8")
        with subprocess.Popen(command, stdin=source, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=env) as proc:
            try:
                until = time.monotonic() + timeout
                data = bytearray()
                with selectors.DefaultSelector() as sel:
                    sel.register(proc.stdout, selectors.EVENT_READ)
                    while True:
                        remaining = until - time.monotonic()
                        _require(remaining > 0 and sel.select(remaining))
                        chunk = os.read(proc.stdout.fileno(), min(65536, limit - len(data) + 1))
                        if not chunk:
                            break
                        data.extend(chunk)
                        _require(len(data) <= limit)
                _require(proc.wait(timeout=until - time.monotonic()) == 0)
                return bytes(data)
            finally:
                if proc.poll() is None:
                    proc.kill()


def _passage(raw, locator, method, machine):
    text = raw.decode("utf-8-sig")
    _require(all(c in "\t\n\r" or unicodedata.category(c) not in {"Cc", "Cs", "Cf"} for c in text))
    text = " ".join(text.split())
    _require(0 < len(text) <= MAX_CHARS and unicodedata.is_normalized("NFC", text))
    return {"text": text, "locator": locator, "method": method, "machine": machine}


def _size(width, height):
    _require(0 < width <= 4096 and 0 < height <= 4096 and width*height <= MAX_PIXELS)


def _image_header(raw):
    if raw.startswith(_PNG):
        _require(raw[8:16] == b"\x00\x00\x00\rIHDR")
        _size(*struct.unpack(">II", raw[16:24]))
        pos = 8
        while pos + 12 <= len(raw):
            length, kind = struct.unpack_from(">I4s", raw, pos)
            end = pos + 8 + length
            _require(end + 4 <= len(raw) and kind != b"acTL")
            _require(zlib.crc32(raw[pos+4:end]) == struct.unpack_from(">I", raw, end)[0])
            pos = end + 4
            if kind == b"IEND":
                _require(not length and pos == len(raw))
                return
    elif raw.startswith(b"\xff\xd8\xff") and raw.endswith(b"\xff\xd9"):
        # Baseline or progressive JPEG. Check dimensions before invoking the decoder.
        pos = 2
        while pos + 4 <= len(raw) and raw[pos] == 255:
            marker = raw[pos+1]
            length = int.from_bytes(raw[pos+2:pos+4], "big")
            _require(2 <= length <= len(raw)-pos-2 and marker != 0xda)
            if marker in (0xc0, 0xc2):
                _require(length >= 8)
                height, width = struct.unpack_from(">HH", raw, pos+5)
                _size(width, height)
                return
            pos += 2 + length
    raise ValueError(_FAILURE)


def _ocr(raw, locator, *, video=False):
    _image_header(raw)
    _require(_tool(["tesseract", "--version"], b"").startswith(b"tesseract 5."))
    words = _tool(["tesseract", "stdin", "stdout", "-l", "eng", "--psm", "6"], raw)
    return _passage(words, locator, "video-tesseract-5" if video else "tesseract-5", True)


def _pdf(raw):
    _require(re.match(rb"%PDF-(?:1\.[0-7]|2\.0)[\r\n]", raw) and raw.rstrip().endswith(b"%%EOF"))
    body = _tool(["pdftotext", "-layout", "-enc", "UTF-8", "-l", str(MAX_PAGES+1), "-", "-"],
                 raw, limit=MAX_PAGES*65_536)
    pages = body.split(b"\f")
    _require(1 < len(pages) <= MAX_PAGES + 1 and pages[-1] == b"")
    listing = _tool(["pdfimages", "-list", "-"], raw).splitlines()
    _require(len(listing) >= 2 and listing[0].split()[:2] == [b"page", b"num"])
    raster = set()
    for row in listing[2:]:
        fields = row.split()
        _require(len(fields) > 4 and 1 <= int(fields[0]) < len(pages))
        _size(int(fields[3]), int(fields[4]))
        raster.add(int(fields[0]))
    _require(len(pages)-1 + sum(bool(pages[n-1].strip()) for n in raster) <= MAX_PAGES)
    out = []
    for number, words in enumerate(pages[:-1], 1):
        label = f"page {number}"
        if words.strip():
            out.append(_passage(words, label, "pdftotext", False))
        if number in raster or not words.strip():
            # A scan can also contain an inaccurate searchable text layer.
            # Keep both readings of that page, even when they look identical.
            picture = _tool(["pdftoppm", "-png", "-scale-to", "2048", "-singlefile",
                             "-f", str(number), "-l", str(number), "-"], raw, limit=16*1024*1024)
            out.append(_ocr(picture, label + (" raster" if words.strip() else "")))
    return out


_SPEECH = """
import sys
from importlib.metadata import version
from pocketsphinx import Decoder
if version('pocketsphinx').split('.')[0] != '5':
    raise SystemExit(1)
decoder = Decoder(loglevel='ERROR', samprate=16000)
decoder.start_utt()
decoder.process_raw(sys.stdin.buffer.read(), no_search=False, full_utt=True)
decoder.end_utt()
hypothesis = decoder.hyp()
if hypothesis is None:
    raise SystemExit(1)
sys.stdout.buffer.write(hypothesis.hypstr.encode('utf-8'))
"""


def _speech(samples, *, video=False):
    # One top hypothesis over the whole clip. No amount grammar, substitution or spell check.
    _require(RATE//2 <= len(samples) <= 2*RATE*MAX_AUDIO_SECONDS and len(samples) % 2 == 0)
    _require(samples.strip(b"\0"))
    text = _tool([sys.executable, "-B", "-P", "-c", _SPEECH], samples, timeout=20)
    duration_ms = (len(samples)*1000 + 2*RATE - 1) // (2*RATE)
    label = f"00:00–00:{duration_ms//1000:02}.{duration_ms%1000:03}"
    return _passage(text, ("audio track " if video else "") + label, "pocketsphinx-5-en", True)


_FFMPEG = ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-threads", "1"]
_PCM = ["-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "pipe:1"]


def _audio(raw):
    _require(raw.startswith(b"RIFF") and raw[8:12] == b"WAVE")
    _require(int.from_bytes(raw[4:8], "little") + 8 == len(raw))
    # The wave reader stops at the first data chunk. Do not discard a second
    # utterance or accept a different length in the container and the payload.
    pos, found = 12, []
    while pos + 8 <= len(raw):
        key, size = struct.unpack_from("<4sI", raw, pos)
        if key in (b"fmt ", b"data"):
            found.append(key)
        _require(key != b"LIST" or raw[pos+8:pos+12] != b"wavl")
        pos += 8 + size + size % 2
    _require(pos == len(raw) and found == [b"fmt ", b"data"])
    with wave.open(BytesIO(raw), "rb") as wav:
        rate, count, channels = wav.getframerate(), wav.getnframes(), wav.getnchannels()
        _require(8000 <= rate <= 48000 and 0 < count <= rate*MAX_AUDIO_SECONDS)
        _require(wav.getsampwidth() == 2 and channels in (1, 2) and wav.getcomptype() == "NONE")
        samples = wav.readframes(count)
        _require(len(samples) == 2*count*channels)
    if rate != RATE or channels != 1:
        samples = _tool([*_FFMPEG, "-protocol_whitelist", "pipe", "-f", "s16le", "-ar", str(rate),
                         "-ac", str(channels), "-i", "pipe:0", *_PCM], samples,
                        limit=2*RATE*MAX_AUDIO_SECONDS)
    return _speech(samples)


_MOV = ["-protocol_whitelist", "fd", "-f", "mov", "-enable_drefs", "0",
        "-use_absolute_path", "0", "-fd", "0", "-i", "fd:"]


def _video(raw):
    _require(raw[4:8] == b"ftyp" and 16 <= int.from_bytes(raw[:4], "big") <= len(raw))
    _require(raw[8:12] in (b"isom", b"iso2", b"mp41", b"mp42", b"avc1", b"M4V "))
    fields = "format=duration:stream=codec_type,codec_name,width,height,duration,avg_frame_rate,channels"
    info = json.loads(_tool(["ffprobe", "-loglevel", "error", *_MOV,
                             "-show_entries", fields, "-of", "json"], raw))
    streams = info["streams"]
    _require(0 < Fraction(info["format"]["duration"]) <= MAX_VIDEO_SECONDS)
    _require(sorted(s["codec_type"] for s in streams) in (["video"], ["audio", "video"]))
    video = next(s for s in streams if s["codec_type"] == "video")
    _require(video["codec_name"] == "h264" and 0 < Fraction(video["avg_frame_rate"]) <= 60)
    _size(video["width"], video["height"])
    duration = Fraction(video["duration"])
    _require(0 < duration <= MAX_VIDEO_SECONDS)
    out = []
    for second in range(0, MAX_VIDEO_SECONDS, 2):
        if second >= duration:
            break
        # First available frame at or after the requested point in the video track.
        select = f"setpts=PTS-STARTPTS,select=gte(t\\,{second})"
        frame = _tool([*_FFMPEG, *_MOV, "-map", "0:v:0", "-vf", select, "-frames:v", "1",
                       "-pix_fmt", "gray", "-c:v", "png", "-threads", "1", "-f", "image2pipe", "pipe:1"],
                      raw, limit=MAX_PIXELS*2)
        out.append(_ocr(frame, f"frame at or after 00:{second:02}", video=True))
    if len(streams) == 2:
        audio = next(s for s in streams if s["codec_type"] == "audio")
        _require(audio["codec_name"] == "aac" and audio["channels"] in (1, 2))
        samples = _tool([*_FFMPEG, *_MOV, *_PCM], raw, limit=2*RATE*(MAX_VIDEO_SECONDS+1))
        out.append(_speech(samples, video=True))
    return out


def read_bytes(raw: bytes, kind: str) -> list[dict]:
    """Extract local passages from one trusted sample. No partial success or external action."""
    _require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES and type(kind) is str)
    try:
        if kind == "text":
            _require(len(raw) <= 4*MAX_CHARS + 3)
            return [_passage(raw, "text", "utf8", False)]
        if kind == "pdf":
            return _pdf(raw)
        if kind == "image":
            return [_ocr(raw, "image")]
        if kind == "audio":
            return [_audio(raw)]
        if kind == "video":
            return _video(raw)
    except (ValueError, TypeError, KeyError, OverflowError, ZeroDivisionError, OSError, EOFError,
            subprocess.SubprocessError, wave.Error, struct.error, RecursionError):
        # No parser diagnostics, environment, source bytes, file paths or partial output.
        pass
    raise ValueError(_FAILURE)
