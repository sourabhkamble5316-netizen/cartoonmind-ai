import asyncio

from cartoonmind.infrastructure.ingestion.youtube_discovery_service import (
    YouTubeDiscoveryService,
)


async def main():
    discovery = YouTubeDiscoveryService()
    results = await discovery.search_youtube_cartoons(
        "Mickey Mouse Steamboat Willie", max_results=5
    )
    for r in results:
        print(f"Video ID: {r['video_id']}, Title: {r['title']}")


if __name__ == "__main__":
    asyncio.run(main())
