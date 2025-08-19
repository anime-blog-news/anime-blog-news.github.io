import os
import requests
import json
from typing import Optional, Dict
import hashlib
import time

class ImageGenerator:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.api_base = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
        self.images_dir = os.path.join(os.path.dirname(__file__), '..', 'static', 'images')
        
        # Create images directory if it doesn't exist
        os.makedirs(self.images_dir, exist_ok=True)
        
    def generate_article_image(self, article_data: Dict) -> Optional[str]:
        """Generate an image for an article based on its content"""
        try:
            # Create a prompt based on the article
            prompt = self._create_image_prompt(article_data)
            
            # Generate a unique filename based on the article content
            content_hash = hashlib.md5(
                (article_data.get('title', '') + article_data.get('anime_title', '')).encode()
            ).hexdigest()[:8]
            
            filename = f"article_{content_hash}_{int(time.time())}.png"
            filepath = os.path.join(self.images_dir, filename)
            
            # Generate the image
            if self._generate_image_with_openai(prompt, filepath):
                # Return the relative URL path
                return f"/images/{filename}"
            
            return None
            
        except Exception as e:
            print(f"Error generating image: {e}")
            return None
    
    def _create_image_prompt(self, article_data: Dict) -> str:
        """Create an image generation prompt based on article data"""
        anime_title = article_data.get('anime_title', '')
        category = article_data.get('category', 'News')
        title = article_data.get('title', '')
        
        # Base anime style description
        base_style = "High-quality anime art style, vibrant colors, detailed illustration, professional anime artwork"
        
        # Category-specific prompts
        if category == 'News':
            prompt = f"Anime news illustration featuring characters from {anime_title}, dynamic action scene, exciting announcement atmosphere, {base_style}, news banner style, energetic composition"
        elif category == 'Reviews':
            prompt = f"Anime review illustration of {anime_title}, character showcase, emotional scene, {base_style}, review thumbnail style, dramatic lighting"
        elif category == 'Seasonal':
            prompt = f"Seasonal anime illustration featuring {anime_title}, beautiful seasonal atmosphere, character group shot, {base_style}, seasonal poster style"
        elif category == 'Community':
            prompt = f"Community celebration illustration for {anime_title}, fan art style, popular characters, {base_style}, community event atmosphere"
        else:
            prompt = f"Anime illustration related to {anime_title}, main characters, iconic scene, {base_style}, promotional artwork style"
        
        # Add specific elements based on title keywords
        if 'staffel' in title.lower() or 'season' in title.lower():
            prompt += ", new season announcement, continuation theme"
        elif 'finale' in title.lower() or 'ende' in title.lower():
            prompt += ", dramatic finale scene, emotional conclusion"
        elif 'film' in title.lower() or 'movie' in title.lower():
            prompt += ", movie poster style, cinematic composition"
        elif 'review' in title.lower():
            prompt += ", review showcase, character analysis theme"
        
        return prompt
    
    def _generate_image_with_openai(self, prompt: str, filepath: str) -> bool:
        """Generate image using OpenAI DALL-E API"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'dall-e-3',
                'prompt': prompt,
                'n': 1,
                'size': '1024x1024',
                'quality': 'standard',
                'response_format': 'url'
            }
            
            response = requests.post(
                f'{self.api_base}/images/generations',
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                image_url = result['data'][0]['url']
                
                # Download the image
                img_response = requests.get(image_url, timeout=30)
                if img_response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        f.write(img_response.content)
                    return True
            
            print(f"Image generation failed: {response.status_code} - {response.text}")
            return False
            
        except Exception as e:
            print(f"Error in image generation: {e}")
            return False
    
    def get_fallback_image(self, category: str = 'News') -> str:
        """Get a fallback image URL for when generation fails"""
        fallback_images = {
            'News': '/images/fallback_news.png',
            'Reviews': '/images/fallback_review.png',
            'Seasonal': '/images/fallback_seasonal.png',
            'Community': '/images/fallback_community.png'
        }
        
        return fallback_images.get(category, '/images/fallback_default.png')

