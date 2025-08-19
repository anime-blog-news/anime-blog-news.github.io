import requests
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import random
import time

class NewsFetcher:
    def __init__(self):
        self.jikan_base_url = "https://api.jikan.moe/v4"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Anime-Blog-Bot/1.0'
        })
        
    def fetch_anime_news(self, limit: int = 5) -> List[Dict]:
        """Fetch anime news from Jikan API"""
        try:
            # Get recent anime IDs first
            anime_ids = self._get_recent_anime_ids()
            
            news_articles = []
            for anime_id in anime_ids[:limit]:
                try:
                    # Rate limiting - Jikan allows 3 requests per second
                    time.sleep(0.4)
                    
                    # Get anime details
                    anime_response = self.session.get(f"{self.jikan_base_url}/anime/{anime_id}")
                    if anime_response.status_code == 200:
                        anime_data = anime_response.json()['data']
                        
                        # Create a news article based on anime data
                        article = self._create_article_from_anime(anime_data)
                        if article:
                            news_articles.append(article)
                            
                except Exception as e:
                    print(f"Error fetching anime {anime_id}: {e}")
                    continue
                    
            return news_articles
            
        except Exception as e:
            print(f"Error fetching anime news: {e}")
            return []
    
    def _get_recent_anime_ids(self) -> List[int]:
        """Get IDs of recent/popular anime"""
        try:
            # Get current season anime
            response = self.session.get(f"{self.jikan_base_url}/seasons/now")
            if response.status_code == 200:
                data = response.json()
                anime_list = data['data'][:20]  # Get top 20
                return [anime['mal_id'] for anime in anime_list]
            
            # Fallback to top anime
            response = self.session.get(f"{self.jikan_base_url}/top/anime?limit=20")
            if response.status_code == 200:
                data = response.json()
                anime_list = data['data']
                return [anime['mal_id'] for anime in anime_list]
                
        except Exception as e:
            print(f"Error getting anime IDs: {e}")
            
        # Fallback to some popular anime IDs
        return [16498, 38524, 40748, 41467, 48583, 50172, 51009, 52991, 54492, 55701]
    
    def _create_article_from_anime(self, anime_data: Dict) -> Optional[Dict]:
        """Create a news article from anime data"""
        try:
            title = anime_data.get('title', 'Unknown Anime')
            synopsis = anime_data.get('synopsis', '')
            
            # Generate different types of news articles
            article_types = [
                self._create_announcement_article,
                self._create_review_article,
                self._create_season_article,
                self._create_popularity_article
            ]
            
            article_creator = random.choice(article_types)
            return article_creator(anime_data)
            
        except Exception as e:
            print(f"Error creating article: {e}")
            return None
    
    def _create_announcement_article(self, anime_data: Dict) -> Dict:
        """Create an announcement-style article"""
        title = anime_data.get('title', 'Unknown Anime')
        synopsis = anime_data.get('synopsis', '')[:200] + "..." if anime_data.get('synopsis') else ""
        
        templates = [
            f"Neue Staffel von '{title}' offiziell angekündigt",
            f"'{title}': Fortsetzung bestätigt - Fans können jubeln",
            f"Breaking: '{title}' erhält Anime-Adaption",
            f"'{title}' - Neue Details zur kommenden Staffel enthüllt"
        ]
        
        content_templates = [
            f"Die offizielle Ankündigung hat die Anime-Community begeistert: '{title}' wird fortgesetzt! {synopsis}\n\nFans können sich auf weitere spannende Episoden freuen. Die Produktion hat bereits begonnen und weitere Details werden in den kommenden Wochen erwartet.",
            f"Große Neuigkeiten für Anime-Fans: '{title}' wurde offiziell für eine neue Staffel bestätigt. {synopsis}\n\nDie Ankündigung erfolgte während einer speziellen Veranstaltung und hat bereits für viel Aufregung in der Community gesorgt.",
            f"'{title}' setzt seine erfolgreiche Geschichte fort. {synopsis}\n\nMit dieser Ankündigung erfüllen sich die Wünsche vieler Fans, die seit langem auf eine Fortsetzung gehofft haben."
        ]
        
        return {
            'title': random.choice(templates),
            'excerpt': synopsis,
            'content': random.choice(content_templates),
            'category': 'News',
            'tags': [title, 'Anime', 'Ankündigung', 'Neue Staffel'],
            'anime_title': title,
            'anime_image': anime_data.get('images', {}).get('jpg', {}).get('large_image_url')
        }
    
    def _create_review_article(self, anime_data: Dict) -> Dict:
        """Create a review-style article"""
        title = anime_data.get('title', 'Unknown Anime')
        score = anime_data.get('score', 0)
        synopsis = anime_data.get('synopsis', '')[:200] + "..." if anime_data.get('synopsis') else ""
        
        review_templates = [
            f"Review: '{title}' - Ein Meisterwerk des Anime",
            f"'{title}' im Test - Lohnt sich das Anschauen?",
            f"Kritik: '{title}' überzeugt auf ganzer Linie",
            f"'{title}' - Unsere ausführliche Bewertung"
        ]
        
        content_templates = [
            f"'{title}' hat mit einer Bewertung von {score}/10 die Herzen der Anime-Fans erobert. {synopsis}\n\nDie Serie überzeugt durch hervorragende Animation, eine fesselnde Handlung und gut entwickelte Charaktere. Besonders beeindruckend sind die emotionalen Momente und die durchdachte Erzählstruktur.",
            f"Mit einer beeindruckenden Wertung von {score}/10 gehört '{title}' zu den Highlights der Anime-Saison. {synopsis}\n\nDie Qualität der Animation und die Tiefe der Geschichte machen diese Serie zu einem absoluten Muss für jeden Anime-Fan.",
            f"'{title}' setzt neue Maßstäbe im Anime-Bereich. {synopsis}\n\nDie Serie kombiniert spektakuläre Kampfszenen mit emotionaler Tiefe und schafft es, sowohl Action-Fans als auch Liebhaber von Character-Development zu begeistern."
        ]
        
        return {
            'title': random.choice(review_templates),
            'excerpt': synopsis,
            'content': random.choice(content_templates),
            'category': 'Reviews',
            'tags': [title, 'Review', 'Bewertung', 'Anime'],
            'anime_title': title,
            'anime_image': anime_data.get('images', {}).get('jpg', {}).get('large_image_url')
        }
    
    def _create_season_article(self, anime_data: Dict) -> Dict:
        """Create a seasonal article"""
        title = anime_data.get('title', 'Unknown Anime')
        year = anime_data.get('year', datetime.now().year)
        season = anime_data.get('season', 'winter').capitalize()
        synopsis = anime_data.get('synopsis', '')[:200] + "..." if anime_data.get('synopsis') else ""
        
        season_templates = [
            f"'{title}' dominiert die {season} {year} Anime-Saison",
            f"{season} {year} Highlight: '{title}' begeistert Fans weltweit",
            f"Saison-Tipp: Warum '{title}' das Must-Watch des {season}s ist",
            f"'{title}' - Der Überraschungshit der {season}-Saison {year}"
        ]
        
        content_templates = [
            f"'{title}' hat sich als einer der Favoriten der {season} {year} Saison etabliert. {synopsis}\n\nDie Serie hat bereits in den ersten Episoden gezeigt, was sie kann und verspricht eine spannende Fortsetzung der Saison.",
            f"In der umkämpften {season} {year} Saison sticht '{title}' besonders hervor. {synopsis}\n\nMit seiner einzigartigen Herangehensweise und der hochwertigen Produktion hat sich die Serie schnell einen Namen gemacht.",
            f"'{title}' beweist, warum die {season}-Saison {year} eine der besten der letzten Jahre ist. {synopsis}\n\nFans und Kritiker sind sich einig: Diese Serie sollte auf keiner Watchlist fehlen."
        ]
        
        return {
            'title': random.choice(season_templates),
            'excerpt': synopsis,
            'content': random.choice(content_templates),
            'category': 'Seasonal',
            'tags': [title, f'{season} {year}', 'Saison', 'Anime'],
            'anime_title': title,
            'anime_image': anime_data.get('images', {}).get('jpg', {}).get('large_image_url')
        }
    
    def _create_popularity_article(self, anime_data: Dict) -> Dict:
        """Create a popularity-based article"""
        title = anime_data.get('title', 'Unknown Anime')
        popularity = anime_data.get('popularity', 1000)
        members = anime_data.get('members', 10000)
        synopsis = anime_data.get('synopsis', '')[:200] + "..." if anime_data.get('synopsis') else ""
        
        popularity_templates = [
            f"'{title}' erreicht Meilenstein von {members:,} Fans",
            f"Phänomen '{title}': Warum alle darüber sprechen",
            f"'{title}' bricht Popularitätsrekorde - Ranking #{popularity}",
            f"Community-Liebling: '{title}' erobert die Anime-Welt"
        ]
        
        content_templates = [
            f"'{title}' hat einen beeindruckenden Meilenstein erreicht: Über {members:,} Fans folgen bereits der Serie. {synopsis}\n\nDie wachsende Popularität zeigt, wie sehr die Serie die Anime-Community begeistert und neue Maßstäbe setzt.",
            f"Mit einer Popularitätswertung von #{popularity} gehört '{title}' zu den meistdiskutierten Anime der aktuellen Zeit. {synopsis}\n\nDie Serie hat es geschafft, eine treue Fanbase aufzubauen und kontinuierlich neue Zuschauer zu gewinnen.",
            f"'{title}' beweist einmal mehr seine Anziehungskraft auf Anime-Fans weltweit. {synopsis}\n\nDie stetig wachsende Community und die positiven Reaktionen zeigen, dass diese Serie etwas ganz Besonderes ist."
        ]
        
        return {
            'title': random.choice(popularity_templates),
            'excerpt': synopsis,
            'content': random.choice(content_templates),
            'category': 'Community',
            'tags': [title, 'Popularität', 'Community', 'Fans'],
            'anime_title': title,
            'anime_image': anime_data.get('images', {}).get('jpg', {}).get('large_image_url')
        }

