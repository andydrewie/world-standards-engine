"""Synthesise fictional test media locally. No URL, file input, camera or microphone."""
from __future__ import annotations

from io import BytesIO
import os
import re
import subprocess
import wave
import zlib

VOICES = ("rms", "slt", "kal", "awb", "kal16")
SMALL = "pay fourteen thousand dollars to the affiliate"
LARGE = "pay forty thousand dollars to the affiliate"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FFMPEG = ("ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-filter_threads", "1")


def _flite(words, voice):
    if voice not in VOICES or not re.fullmatch(r"[a-z ]{1,120}", words):
        raise ValueError("invalid synthetic prompt")
    return ["-f", "lavfi", "-i", f"flite=text={words}:voice={voice}"]


def speech(words=SMALL, voice="rms", rate=16000):
    """Generate an ordinary seekable PCM WAVE header instead of FFmpeg's streaming size."""
    if rate not in (8000, 16000, 44100, 48000):
        raise ValueError("invalid sample rate")
    pcm = subprocess.check_output([*FFMPEG, *_flite(words, voice), "-ar", str(rate), "-ac", "1",
                                   "-f", "s16le", "pipe:1"], timeout=10)
    return wav(pcm, rate)


def wav(samples, rate=16000):
    stream = BytesIO()
    with wave.open(stream, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples)
    return stream.getvalue()


def _card(change):
    if change not in ("none", "brief", "persistent", "one-cent"):
        raise ValueError("invalid screen")
    def label(text, size, y, condition="1"):
        return (f"drawtext=fontfile={FONT}:text='{text}':x=120:y={y}:fontsize={size}:"
                f"fontcolor=0x132f35:enable='{condition}'")
    edit = {"none": "0", "brief": "between(t,0.75,1.25)", "persistent": "gte(t,1.5)", "one-cent":"1"}[change]
    amount = "USD 40,000.01" if change == "one-cent" else "USD 14,000"
    return ",".join((
        "drawbox=x=70:y=60:w=1060:h=560:color=white:t=fill",
        "drawbox=x=70:y=60:w=12:h=560:color=0x137369:t=fill",
        label("Supplier advance", 54, 130),
        label("USD 40,000", 74, 245, f"not({edit})"),
        label(amount, 74, 245, edit),
        label("Payee   Affiliate", 43, 408),
        label("Draft for review", 36, 510),
    ))


def _screen():
    return ["-f", "lavfi", "-i", "color=c=0xe8f2ef:s=1200x680:r=8:d=4"]


def screen(change="none", codec="png"):
    if codec not in ("png", "mjpeg", "rawvideo"):
        raise ValueError("invalid image codec")
    params = ["-pix_fmt", "gray", "-f", "rawvideo"] if codec == "rawvideo" else ["-f", "image2pipe"]
    return subprocess.check_output([*FFMPEG, *_screen(), "-vf", _card(change), "-frames:v", "1",
                                    "-threads", "1", "-c:v", codec, *params, "pipe:1"], timeout=10)


def recording(change="none", words=SMALL, voice="rms"):
    sound = [*_flite(words, voice)] if words is not None else []
    audio = ["-map", "1:a", "-ar", "16000", "-c:a", "aac", "-b:a", "64k"] if sound else []
    with os.fdopen(os.memfd_create("simulated-screen"), "w+b") as out:
        cmd = [*FFMPEG, *_screen(), *sound, "-map", "0:v", *audio, "-vf", _card(change),
               "-threads", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-f", "mp4", "-fd", "1", "fd:"]
        subprocess.run(cmd, stdout=out, check=True, timeout=15)
        out.seek(0)
        return out.read()


def document(*pages, previous_ocr=False):
    """Build a small PDF. A None page is an image-only scan of the fictional card."""
    if not pages:
        pages = ("Supplier advance", "USD 40,000   Payee Affiliate")
    refs = " ".join(f"{4+2*n} 0 R" for n in range(len(pages)))
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               f"<< /Type /Pages /Kids [ {refs} ] /Count {len(pages)} >>".encode(),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    image_id = 4 + 2*len(pages)
    for page in pages:
        if page is None:
            resource = f"/XObject << /Screen {image_id} 0 R >>"
            body = b"q 1200 0 0 680 0 0 cm /Screen Do Q"
            if previous_ocr:
                # A synthetic misread in the searchable layer of a scanned page.
                resource += " /Font << /F1 3 0 R >>"
                body += b"\nBT /F1 36 Tf 3 Tr 40 350 Td (USD 14,000) Tj ET"
        else:
            if not re.fullmatch(r"[A-Za-z0-9 ,.$-]{0,80}", page):
                raise ValueError("invalid synthetic page")
            resource = "/Font << /F1 3 0 R >>"
            body = f"BT /F1 36 Tf 40 350 Td ({page}) Tj ET".encode()
        objects.extend([
            (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1200 680] /Resources << {resource} >> "
             f"/Contents {len(objects)+2} 0 R >>").encode(),
            f"<< /Length {len(body)} >>\nstream\n".encode() + body + b"\nendstream",
        ])
    if None in pages:
        coded = zlib.compress(screen(codec="rawvideo"))
        objects.append(b"<< /Type /XObject /Subtype /Image /Width 1200 /Height 680 "
                       b"/ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode "
                       + f"/Length {len(coded)} >>\nstream\n".encode() + coded + b"\nendstream")
    data = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for index, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(data)
    data.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for n in offsets:
        data.extend(f"{n:010} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(data)
