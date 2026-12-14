"""Download the audio of an online video (YouTube, Vimeo, public Google Drive) with yt-dlp."""
from pathlib import Path
from urllib.parse import urlsplit

# Only known video sites: letting the server open any URL would let a user reach private network addresses.
HOSTS = ("youtube.com", "youtu.be", "vimeo.com", "drive.google.com")


def check_url(url: str) -> str:
    url = url.strip()
    p = urlsplit(url)
    host = (p.hostname or "").lower()
    if p.scheme not in ("http", "https") or not any(host == h or host.endswith("." + h) for h in HOSTS):
        raise ValueError("Paste a YouTube, Vimeo or Google Drive video link.")
    return url


def download(url: str, folder: Path, max_bytes: int) -> Path:
    import yt_dlp

    opts = {"format": "bestaudio/best", "noplaylist": True, "max_filesize": max_bytes, "quiet": True,
            "outtmpl": str(folder / "%(title).80B.%(ext)s"), "allowed_extractors": ["youtube", "vimeo", "GoogleDrive"],
            "js_runtimes": {"deno": {}, "node": {}}}  # YouTube needs a JavaScript runtime
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
    done = [f for f in folder.iterdir() if f.is_file() and f.suffix not in (".part", ".ytdl")]
    if not done:
        raise RuntimeError("Nothing was downloaded. The video may be private, live, a playlist or too large.")
    return done[0]
