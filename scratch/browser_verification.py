import asyncio

from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Track network requests
        network_logs = []
        page.on(
            "request",
            lambda req: network_logs.append(f"-> {req.method} {req.url}"),
        )
        page.on(
            "response",
            lambda res: network_logs.append(f"<- {res.status} {res.url}"),
        )

        print("\n=== STEP 1: Navigating to Search Page ===")
        await page.goto("http://localhost:3000/search")
        await page.wait_for_timeout(2000)
        await page.screenshot(path="scratch/screenshot_01_search_page.png")

        print("\n=== STEP 2: Searching 'Mickey Mouse' ===")
        await page.fill("input[type='text']", "Mickey Mouse")
        await page.click("button[type='submit']")
        await page.wait_for_timeout(4000)
        await page.screenshot(path="scratch/screenshot_02_search_results.png")

        print("\n=== STEP 3: Ingesting First Video Result ===")
        ingest_buttons = await page.query_selector_all(
            "button:has-text('Ingest & Index Video')"
        )
        if ingest_buttons:
            await ingest_buttons[0].click()
            await page.wait_for_timeout(3000)
            await page.screenshot(path="scratch/screenshot_03_ingest_dashboard.png")

        print("\n=== STEP 4: Navigating to Chat Page ===")
        await page.goto("http://localhost:3000/chat")
        await page.wait_for_timeout(2000)

        print("\n=== STEP 5: Asking Question in Chat ===")
        await page.fill("textarea", "What happens in the video?")
        await page.click("button[type='submit']")
        await page.wait_for_timeout(25000)
        await page.screenshot(path="scratch/screenshot_04_chat_response.png")

        print("\n=== Captured Network Requests ===")
        for log in network_logs:
            if "/api/v1/" in log:
                print(log)

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
