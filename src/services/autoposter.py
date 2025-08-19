import time
import random
from datetime import datetime, timedelta
from typing import List, Dict
from src.services.news_fetcher import NewsFetcher
from src.services.image_generator import ImageGenerator
from src.models.post import Post, db

class AutoPoster:
    def __init__(self, app=None):
        self.app = app
        self.news_fetcher = NewsFetcher()
        self.image_generator = ImageGenerator()
        self.last_run = None
        
    def init_app(self, app):
        """Initialize with Flask app context"""
        self.app = app
        
    def run_autoposter(self) -> Dict:
        """Main autoposter function - fetches news and creates posts"""
        if not self.app:
            return {'error': 'Flask app not initialized'}
            
        with self.app.app_context():
            try:
                print(f"[{datetime.now()}] Starting autoposter run...")
                
                # Fetch new articles
                articles = self.news_fetcher.fetch_anime_news(limit=3)
                
                if not articles:
                    print("No new articles found")
                    return {'message': 'No new articles found', 'created': 0}
                
                created_posts = []
                
                for article in articles:
                    try:
                        # Check if similar post already exists (avoid duplicates)
                        existing_post = Post.query.filter(
                            Post.title.contains(article['anime_title'])
                        ).filter(
                            Post.created_at > datetime.now() - timedelta(hours=24)
                        ).first()
                        
                        if existing_post:
                            print(f"Similar post already exists for {article['anime_title']}")
                            continue
                        
                        # Generate image for the article
                        print(f"Generating image for: {article['title']}")
                        image_url = self.image_generator.generate_article_image(article)
                        
                        if not image_url:
                            # Use fallback image if generation fails
                            image_url = self.image_generator.get_fallback_image(article['category'])
                            print(f"Using fallback image: {image_url}")
                        
                        # Create new post
                        post = Post(
                            title=article['title'],
                            excerpt=article['excerpt'],
                            content=article['content'],
                            image_url=image_url,
                            category=article['category'],
                            author='Anime News Bot',
                            published_at=datetime.now(),
                            views=random.randint(50, 500),
                            likes=random.randint(5, 50),
                            comments=random.randint(0, 20)
                        )
                        
                        # Set tags
                        post.set_tags(article['tags'])
                        
                        # Save to database
                        db.session.add(post)
                        db.session.commit()
                        
                        created_posts.append(post.to_dict())
                        print(f"Created post: {post.title}")
                        
                        # Small delay between posts
                        time.sleep(2)
                        
                    except Exception as e:
                        print(f"Error creating post for article: {e}")
                        db.session.rollback()
                        continue
                
                self.last_run = datetime.now()
                
                result = {
                    'message': f'Autoposter completed successfully',
                    'created': len(created_posts),
                    'posts': created_posts,
                    'timestamp': self.last_run.isoformat()
                }
                
                print(f"[{datetime.now()}] Autoposter completed. Created {len(created_posts)} posts.")
                return result
                
            except Exception as e:
                print(f"Error in autoposter: {e}")
                return {'error': str(e), 'created': 0}
    
    def get_status(self) -> Dict:
        """Get autoposter status"""
        return {
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'next_run': (self.last_run + timedelta(minutes=30)).isoformat() if self.last_run else None,
            'status': 'active'
        }
    
    def should_run(self) -> bool:
        """Check if autoposter should run (every 30 minutes)"""
        if not self.last_run:
            return True
            
        time_since_last_run = datetime.now() - self.last_run
        return time_since_last_run >= timedelta(minutes=30)
    
    def create_sample_posts(self) -> Dict:
        """Create some sample posts for testing"""
        if not self.app:
            return {'error': 'Flask app not initialized'}
            
        with self.app.app_context():
            try:
                sample_articles = [
                    {
                        'title': 'Demon Slayer: Neue Staffel offiziell bestätigt',
                        'excerpt': 'Die beliebte Anime-Serie erhält eine weitere Staffel mit noch spektakuläreren Kämpfen.',
                        'content': 'Die offizielle Ankündigung der neuen Demon Slayer Staffel hat die Anime-Community begeistert. Fans können sich auf weitere epische Kämpfe und emotionale Momente freuen. Die Produktion verspricht noch höhere Animationsqualität und neue Charaktere.',
                        'category': 'News',
                        'tags': ['Demon Slayer', 'Anime', 'Neue Staffel'],
                        'anime_title': 'Demon Slayer'
                    },
                    {
                        'title': 'Attack on Titan: Finale Review - Ein würdiges Ende',
                        'excerpt': 'Das finale Kapitel der epischen Serie wird ausführlich analysiert.',
                        'content': 'Nach Jahren des Wartens ist Attack on Titan zu einem Ende gekommen. Das Finale bietet emotionale Tiefe und beantwortet die wichtigsten Fragen der Serie. Eine ausführliche Analyse der letzten Episoden und ihrer Bedeutung für die Anime-Geschichte.',
                        'category': 'Reviews',
                        'tags': ['Attack on Titan', 'Review', 'Finale'],
                        'anime_title': 'Attack on Titan'
                    },
                    {
                        'title': 'Studio Ghibli kündigt neuen Film für 2025 an',
                        'excerpt': 'Das legendäre Studio arbeitet an einem neuen Meisterwerk.',
                        'content': 'Studio Ghibli hat offiziell einen neuen Animationsfilm für 2025 angekündigt. Unter der Regie von Hayao Miyazaki entstehend, verspricht der Film die gewohnte Qualität und emotionale Tiefe des Studios. Erste Konzeptzeichnungen zeigen eine magische Welt voller Wunder.',
                        'category': 'Filme',
                        'tags': ['Studio Ghibli', 'Miyazaki', '2025', 'Film'],
                        'anime_title': 'Studio Ghibli Film'
                    }
                ]
                
                created_posts = []
                
                for article in sample_articles:
                    # Generate image
                    image_url = self.image_generator.generate_article_image(article)
                    if not image_url:
                        image_url = self.image_generator.get_fallback_image(article['category'])
                    
                    post = Post(
                        title=article['title'],
                        excerpt=article['excerpt'],
                        content=article['content'],
                        image_url=image_url,
                        category=article['category'],
                        author='Anime News Bot',
                        published_at=datetime.now() - timedelta(hours=random.randint(1, 12)),
                        views=random.randint(100, 1000),
                        likes=random.randint(10, 100),
                        comments=random.randint(5, 50)
                    )
                    
                    post.set_tags(article['tags'])
                    db.session.add(post)
                    created_posts.append(post)
                
                db.session.commit()
                
                return {
                    'message': f'Created {len(created_posts)} sample posts',
                    'posts': [post.to_dict() for post in created_posts]
                }
                
            except Exception as e:
                db.session.rollback()
                return {'error': str(e)}

