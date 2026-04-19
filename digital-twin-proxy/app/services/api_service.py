import logging
import httpx
from typing import List, Dict, Any
from datetime import datetime
from app.utils.schemas import Trend
from config.settings import get_settings

logger = logging.getLogger(__name__)


class TrendAggregatorService:
    """Aggregates trending topics from multiple sources"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def fetch_hacker_news_trends(self) -> List[Trend]:
        """Fetch top stories from Hacker News"""
        try:
            url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = await self.client.get(url)
            story_ids = response.json()[:30]
            
            trends = []
            for story_id in story_ids[:5]:  # Get first 5 for demo
                story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                story_response = await self.client.get(story_url)
                story = story_response.json()
                
                if story and "title" in story:
                    trend = Trend(
                        topic=story["title"],
                        source="hacker_news",
                        url=story.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
                        summary=story["title"],
                        timestamp=datetime.now()
                    )
                    trends.append(trend)
            
            logger.info(f"Fetched {len(trends)} trends from Hacker News")
            return trends
        except Exception as e:
            logger.error(f"Error fetching HN trends: {e}")
            return []
    
    async def fetch_dev_to_trends(self) -> List[Trend]:
        """Fetch trending posts from Dev.to"""
        try:
            url = "https://dev.to/api/articles?sort_by=trending"
            response = await self.client.get(url)
            articles = response.json()[:10]
            
            trends = []
            for article in articles[:5]:
                trend = Trend(
                    topic=article["title"],
                    source="dev_to",
                    url=article["url"],
                    summary=article.get("description", article["title"]),
                    timestamp=datetime.now()
                )
                trends.append(trend)
            
            logger.info(f"Fetched {len(trends)} trends from Dev.to")
            return trends
        except Exception as e:
            logger.error(f"Error fetching Dev.to trends: {e}")
            return []
    
    async def fetch_arxiv_trends(self, category: str = "cs.CR") -> List[Trend]:
        """Fetch recent papers from ArXiv (Computer Science categories)"""
        try:
            url = f"http://export.arxiv.org/api/query?search_query=cat:{category}&start=0&max_results=10&sortBy=submittedDate&sortOrder=descending"
            response = await self.client.get(url)
            
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            trends = []
            for entry in root.findall("{http://www.w3.org/2005/Atom}entry")[:5]:
                title_elem = entry.find("{http://www.w3.org/2005/Atom}title")
                summary_elem = entry.find("{http://www.w3.org/2005/Atom}summary")
                id_elem = entry.find("{http://www.w3.org/2005/Atom}id")
                
                if title_elem is not None:
                    trend = Trend(
                        topic=title_elem.text,
                        source="arxiv",
                        url=id_elem.text if id_elem is not None else "",
                        summary=summary_elem.text if summary_elem is not None else "",
                        timestamp=datetime.now()
                    )
                    trends.append(trend)
            
            logger.info(f"Fetched {len(trends)} trends from ArXiv")
            return trends
        except Exception as e:
            logger.error(f"Error fetching ArXiv trends: {e}")
            return []
    
    async def aggregate_all_trends(self) -> List[Trend]:
        """Aggregate trends from all sources"""
        try:
            hn_trends = await self.fetch_hacker_news_trends()
            dev_trends = await self.fetch_dev_to_trends()
            arxiv_trends = await self.fetch_arxiv_trends()
            
            all_trends = hn_trends + dev_trends + arxiv_trends
            logger.info(f"Aggregated {len(all_trends)} total trends")
            return all_trends
        except Exception as e:
            logger.error(f"Error aggregating trends: {e}")
            return []


class GitHubService:
    """Service for GitHub API interactions"""
    
    def __init__(self):
        self.token = get_settings().github_token
        self.base_url = "https://api.github.com"
        self.client = httpx.Client(
            headers={"Authorization": f"token {self.token}"}
            if self.token
            else {}
        )
    
    def get_user_repos(self, username: str) -> List[Dict[str, Any]]:
        """Fetch user repositories"""
        try:
            url = f"{self.base_url}/users/{username}/repos"
            response = self.client.get(url, params={"per_page": 100})
            data = response.json()
            logger.info(f"Fetched {len(data)} repos for {username}")
            return data
        except Exception as e:
            logger.error(f"Error fetching repos: {e}")
            return []
    
    def get_repo_readme(self, owner: str, repo: str) -> str:
        """Fetch README from a repository"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/readme"
            response = self.client.get(url, headers={"Accept": "application/vnd.github.v3.raw"})
            if response.status_code == 200:
                logger.info(f"Fetched README from {owner}/{repo}")
                return response.text
            return ""
        except Exception as e:
            logger.error(f"Error fetching README: {e}")
            return ""
    
    def get_user_languages(self, username: str) -> Dict[str, int]:
        """Get programming languages used by user across all repos"""
        try:
            repos = self.get_user_repos(username)
            languages = {}
            
            for repo in repos:
                if not repo.get("languages_url"):
                    continue
                
                lang_response = self.client.get(repo["languages_url"])
                if lang_response.status_code == 200:
                    repo_langs = lang_response.json()
                    for lang, count in repo_langs.items():
                        languages[lang] = languages.get(lang, 0) + count
            
            logger.info(f"Aggregated languages for {username}")
            return languages
        except Exception as e:
            logger.error(f"Error getting languages: {e}")
            return {}
