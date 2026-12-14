# from playwright.sync_api import sync_playwright
# from datetime import datetime
# import time

# #Daily Score Update
# #chromium --> Cricket Live score update --> extract the report
# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=False)
#     page = browser.new_page()
#     page.goto("https://www.cricbuzz.com", wait_until="networkidle")  # Wait until the network is idle (no more than 2 network connections for at least 500 ms)
#     page.screenshot(path="cricscore.png")

#     # 2. Click the specific navigation menu (e.g., "Live Scores")
#     # Using .first avoids strict-mode errors if a menu label appears twice
#     live_scores_menu = page.get_by_role("link", name="Live Scores").first
#     live_scores_menu.wait_for(state="visible", timeout=10000)
#     live_scores_menu.click()
#     page.wait_for_load_state("domcontentloaded")

#     # 3. Click into the first match card/link on the Live Scores page
#     # Match links on Cricbuzz typically contain "/live-cricket-scores/" or "/cricket-match/"
#     first_match = page.locator('a[href*="/live-cricket-scores/"], a[href*="/cricket-match/"]').first
#     first_match.wait_for(state="visible", timeout=10000)
#     first_match.click()
#     page.wait_for_load_state("domcontentloaded")
#     time.sleep(5)  # Wait for 2 seconds to ensure the match page is fully loaded

    
#     # 3. Click into the first match card/link on the Live Scores page
#     # Match links on Cricbuzz typically contain "/live-cricket-scores/" or "/cricket-match/"
#     second_match = page.locator('a[href*="/Current Matches/"], a[href*="/cricket-match/"]').first
#     second_match.wait_for(state="visible", timeout=10000)
#     second_match.click()
#     page.wait_for_load_state("domcontentloaded")
#     time.sleep(5)  # Wait for 2 seconds to ensure the match page is fully loaded

#     # 3. Click into the first match card/link on the Live Scores page
#     # Match links on Cricbuzz typically contain "/live-cricket-scores/" or "/cricket-match/"
#     third_match = page.locator('a[href*="/Recent/"], a[href*="/cricket-match/"]').first
#     third_match.wait_for(state="visible", timeout=10000)
#     third_match.click()
#     page.wait_for_load_state("domcontentloaded")
#     time.sleep(5)  # Wait for 2 seconds to ensure the match page is fully loaded

#     # 4. Extract visible text from the match page and clean empty lines
#     body_text = page.locator("body").inner_text()
#     lines = [line.strip() for line in body_text.splitlines() if line.strip()]
#     time.sleep(5)  # Wait for 1 second before printing the output
#     print("Latest Match Snapshot:", " | ".join(lines[:12]) if lines else "No score text found")
    
   
# browser.close()

import re
from playwright.sync_api import sync_playwright


def get_latest_scorecard():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                " (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        print("Navigating to Cricbuzz Recent Matches...")
        page.goto(
            "https://www.cricbuzz.com/cricket-match/live-scores/",
            wait_until="domcontentloaded",
        )

        # 1. Grab the href of the first match card
        first_match = page.locator("a[href*='/live-cricket-scores/']").first
        first_match.wait_for(state="visible", timeout=15000)

        match_href = first_match.get_attribute("href")
        match_title = first_match.get_attribute("title") or first_match.inner_text()
        print(f"\nLatest Match: {match_title.strip().splitlines()[0]}")

        # 2. Go directly to the scorecard URL (avoids tab click/SPA race conditions)
        scorecard_url = "https://www.cricbuzz.com" + match_href.replace(
            "/live-cricket-scores/", "/live-cricket-scorecard/"
        )
        print(f"Opening Scorecard: {scorecard_url}\n")
        page.goto(scorecard_url, wait_until="domcontentloaded")

        # 3. Wait for the "Batter" header text to appear (works across old & new Cricbuzz DOMs)
        #page.locator("text=Batter").first.wait_for(state="visible", timeout=150000)
        page.locator("text=Batter").locator("visible=true").first.wait_for(state="visible", timeout=15000)
        

        # 4. Extract clean text from the main scorecard container
        # Using inner_text() on the main body preserves visual row/column structure cleanly
        body_text = page.locator("body").inner_text()

        # Slice out the scorecard section between the match header and footer
        lines = [line.strip() for line in body_text.splitlines() if line.strip()]

        print("=" * 65)
        printing = False
        for line in lines:
            # Start printing from the match result/status or first innings header
            if any(
                keyword in line
                for keyword in ["won by", "Match tied", "No result", "Innings", "Batter"]
            ):
                printing = True

            # Stop once we hit the page footer / unrelated sections
            if line in ("Latest News", "FOLLOW US ON", "MOBILE SITE & APPS", "COMPANY"):
                break

            if printing:
                # Highlight innings headers and section dividers
                if re.search(r"\d+-\d+\s*\(\d+(\.\d+)?\s*Ov\)", line) or line in (
                    "Batter",
                    "Bowler",
                    "Fall of Wickets",
                    "Powerplays",
                ):
                    print("-" * 65)
                print(line)
        print("=" * 65)
        page.screenshot(path="cricscore.png")
        browser.close()


if __name__ == "__main__":
    get_latest_scorecard()