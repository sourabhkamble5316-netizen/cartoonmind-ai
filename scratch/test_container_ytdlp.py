import yt_dlp

url = "https://www.youtube.com/watch?v=jNQXAC9IVRw" # Me at the zoo (2005) - iconic first YouTube video
print(f"Extracting info for {url}...")

opts = {
    "quiet": False,
    "no_warnings": False,
    "skip_download": True,
}

try:
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        print("Success! Title:", info.get("title"))
except Exception as e:
    print("Failed:", type(e).__name__, str(e))
