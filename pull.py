from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional, List
import json
import time
import requests
from bs4 import BeautifulSoup, Tag
import re


@dataclass
class WorkoutSession:
    """Data model for a workout session."""

    session_id: str
    date: str
    user_name: str
    workout_title: str
    workout_url: str
    result: str
    description: str
    notes: Optional[str]
    likes: int
    comments: int
    fetched_at: str
    raw_html: Optional[str] = None

    def to_filename(self) -> str:
        """Generate filename for this session."""
        # Clean date to use in filename
        date_clean = self.date.replace(",", "").replace(" ", "-")
        return f"{self.session_id}_{date_clean}.json"


class BtwbHttpClient:
    """HTTP client for Beyond the Whiteboard."""

    def __init__(self, member_id: str, session_cookie: str):
        self.member_id = member_id
        self.base_url = (
            f"https://beyondthewhiteboard.com/members/{member_id}/workout_sessions"
        )
        self.headers = {
            "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Referer": f"https://beyondthewhiteboard.com/members/{member_id}",
            "Connection": "keep-alive",
            "Cookie": f"_btwb_session_id={session_cookie}",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Priority": "u=0, i",
            "Pragma": "no-cache",
            "Cache-Control": "no-cache",
        }

    def fetch_page(self, url: str) -> str:
        """Fetch a page and return HTML content."""
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.text

    def get_page_url(self, page_number: int) -> str:
        """Get URL for a specific page number."""
        return (
            self.base_url if page_number == 1 else f"{self.base_url}?page={page_number}"
        )


class BtwbHtmlParser:
    """HTML parser for Beyond the Whiteboard pages."""

    def parse_sessions_from_page(self, html: str) -> List[WorkoutSession]:
        """Parse all workout sessions from a page HTML."""
        soup = BeautifulSoup(html, "html.parser")
        sessions = []

        # Find all workout session <li> elements
        session_elements = soup.find_all("li", class_="workout_session")

        for elem in session_elements:
            try:
                session = self._parse_session_element(elem)
                if session:
                    sessions.append(session)
            except Exception as e:
                print(f"Error parsing session: {e}")
                continue

        return sessions

    def _parse_session_element(self, elem: Tag) -> Optional[WorkoutSession]:
        """Parse a single workout session element."""
        # Extract session ID from the <li> id attribute
        session_id_match = re.search(r"workout_session_(\d+)", elem.get("id", ""))
        if not session_id_match:
            return None
        session_id = session_id_match.group(1)

        # Extract date
        date_elem = elem.find("span", class_="post-privacy-text")
        date = date_elem.get_text(strip=True) if date_elem else "Unknown"

        # Extract user name
        user_name_elem = elem.find("span", class_="user_name")
        user_name = user_name_elem.get_text(strip=True) if user_name_elem else "Unknown"

        # Extract workout title and URL
        notes_div = elem.find("div", class_="notes")
        workout_title = "Unknown"
        workout_url = ""
        result = ""

        if notes_div:
            title_link = notes_div.find("a", href=re.compile(r"/workouts/"))
            if title_link:
                workout_title = title_link.get_text(strip=True)
                workout_url = title_link.get("href", "")

            # Extract result (time, rounds, etc.)
            result_link = notes_div.find("a", href=re.compile(r"/workout_sessions/"))
            if result_link:
                result = result_link.get_text(strip=True)

        # Extract workout description
        description_div = elem.find("div", class_="workout-description")
        description = description_div.get_text(strip=True) if description_div else ""

        # Extract notes (the italic text before the workout title)
        notes = None
        notes_full = elem.find("div", class_="notes_full")
        if notes_full:
            # Get the <i> tag that comes before notes_full in the parent
            parent = notes_full.parent
            i_tag = parent.find("i")
            if i_tag:
                notes = i_tag.get_text(strip=True)

        # Extract likes count
        likes = 0
        emotions_span = elem.find("span", id=re.compile(r"emotions_workout_session_"))
        if emotions_span:
            likes_match = re.search(r"(\d+)\s*likes?", emotions_span.get_text())
            if likes_match:
                likes = int(likes_match.group(1))

        # Extract comments count
        comments = 0
        comments_link = elem.find(
            "a",
            class_="activity-comments-expander",
            string=re.compile(r"\d+\s*comments?"),
        )
        if comments_link:
            comments_match = re.search(r"(\d+)", comments_link.get_text())
            if comments_match:
                comments = int(comments_match.group(1))

        return WorkoutSession(
            session_id=session_id,
            date=date,
            user_name=user_name,
            workout_title=workout_title,
            workout_url=workout_url,
            result=result,
            description=description,
            notes=notes,
            likes=likes,
            comments=comments,
            fetched_at=datetime.now().isoformat(),
            raw_html=str(elem),
        )

    def has_workout_sessions(self, html: str) -> bool:
        """Check if HTML contains workout sessions."""
        soup = BeautifulSoup(html, "html.parser")
        session_elements = soup.find_all("li", class_="workout_session")
        return len(session_elements) > 0 and len(html) > 1000


class FileSystemStorage:
    """File system storage for workout sessions."""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.sessions_dir = self.data_dir / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def save_session(self, session: WorkoutSession) -> None:
        """Save a workout session as JSON file."""
        filename = session.to_filename()
        filepath = self.sessions_dir / filename

        # Convert to dict and save
        session_dict = asdict(session)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(session_dict, f, indent=2, ensure_ascii=False)

    def session_exists(self, session_id: str) -> bool:
        """Check if a session already exists by searching for files with this session_id."""
        # Look for any file starting with the session_id
        pattern = f"{session_id}_*.json"
        matches = list(self.sessions_dir.glob(pattern))
        return len(matches) > 0

    def get_session_count(self) -> int:
        """Get the total number of stored sessions."""
        return len(list(self.sessions_dir.glob("*.json")))


class WorkoutSessionFetcher:
    """Main service for fetching workout sessions."""

    def __init__(
        self,
        http_client: BtwbHttpClient,
        parser: BtwbHtmlParser,
        storage: FileSystemStorage,
        delay_seconds: float = 1.0,
    ):
        self.http_client = http_client
        self.parser = parser
        self.storage = storage
        self.delay_seconds = delay_seconds

    def fetch_all(self) -> None:
        """Fetch all workout session pages and parse individual sessions."""
        page = 1
        total_sessions = 0
        new_sessions = 0
        skipped_sessions = 0

        while True:
            url = self.http_client.get_page_url(page)
            print(f"\nFetching page {page}...")

            try:
                html = self.http_client.fetch_page(url)

                # Check if page has workout sessions
                if not self.parser.has_workout_sessions(html):
                    print(f"No more workout sessions found on page {page}. Stopping.")
                    break

                # Parse all sessions from this page
                sessions = self.parser.parse_sessions_from_page(html)
                print(f"Found {len(sessions)} sessions on page {page}")

                # Save each session
                for session in sessions:
                    total_sessions += 1

                    # Check if session already exists
                    if self.storage.session_exists(session.session_id):
                        print(
                            f"  ✓ Session {session.session_id} already exists, skipping..."
                        )
                        skipped_sessions += 1
                        continue

                    # Save new session
                    self.storage.save_session(session)
                    new_sessions += 1
                    print(f"  ✓ Saved session {session.session_id} ({session.date})")

                page += 1
                time.sleep(self.delay_seconds)

            except requests.exceptions.RequestException as e:
                print(f"Error fetching page {page}: {e}")
                break

        print(f"\n{'=' * 50}")
        print(f"Total sessions processed: {total_sessions}")
        print(f"New sessions saved: {new_sessions}")
        print(f"Sessions skipped (already exist): {skipped_sessions}")
        print(f"Total sessions in storage: {self.storage.get_session_count()}")


def run_pull(member_id: str, session_cookie: str, remember_token: str, data_dir: Path):
    """Execute the pull action."""
    print("Starting Beyond the Whiteboard data pull...")
    print("=" * 50)

    # Initialize components
    http_client = BtwbHttpClient(member_id, session_cookie, remember_token)
    parser = BtwbHtmlParser()
    storage = FileSystemStorage(data_dir)
    fetcher = WorkoutSessionFetcher(http_client, parser, storage)

    # Fetch all pages and parse sessions
    fetcher.fetch_all()

    print("=" * 50)
    print("Fetch complete!")
