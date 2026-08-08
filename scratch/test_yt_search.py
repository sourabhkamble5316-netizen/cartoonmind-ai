import json

import yt_dlp


def search_youtube(query: str, max_results: int = 10):
    search_query = f"ytsearch{max_results}:{query} cartoon english"
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=False)
        entries = info.get("entries", [])

        results = []
        for entry in entries:
            video_id = entry.get("id") or entry.get("url")
            title = entry.get("title", "")
            channel = entry.get("uploader") or entry.get("channel") or "Unknown Channel"
            view_count = entry.get("view_count") or entry.get("views") or 0

            # Formulate standard thumbnail URL if thumbnails list is empty
            thumbnail = (
                entry.get("thumbnail")
                or f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
            )

            results.append(
                {
                    "video_id": video_id,
                    "title": title,
                    "channel": channel,
                    "thumbnail": thumbnail,
                    "views": view_count,
                }
            )
        return results


if __name__ == "__main__":
    res = search_youtube("Mickey Mouse", max_results=10)
    print(f"Total results: {len(res)}")
    print(json.dumps(res[:2], indent=2))
