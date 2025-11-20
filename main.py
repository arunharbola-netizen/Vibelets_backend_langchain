"""
LangChain-powered Product Ad Campaign Agent
Scrapes product data, analyzes target audience, generates ad scripts,
creates voiceovers, and integrates with HeyGen avatars.
"""
from dotenv import load_dotenv

import os
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
import time
from elevenlabs.client import ElevenLabs
from elevenlabs.play import play
load_dotenv()
# Configuration
class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
    HEYGEN_API_KEY = os.getenv("HEYGEN_API_KEY")
    
    # API Endpoints
    ELEVENLABS_TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech"
    HEYGEN_CREATE_VIDEO_URL = "https://api.heygen.com/v1/video.generate"
    HEYGEN_STATUS_URL = "https://api.heygen.com/v1/video_status.get"

class ProductScraper:
    """Handles web scraping of product and store data"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_url(self, url: str) -> Dict:
        """Scrape product or store page"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic information
            title = self._extract_title(soup)
            description = self._extract_description(soup)
            price = self._extract_price(soup)
            images = self._extract_images(soup)
            
            # Determine if it's a store or product page
            is_store = self._is_store_page(soup, url)
            products = self._extract_products(soup) if is_store else []
            
            return {
                "url": url,
                "title": title,
                "description": description,
                "price": price,
                "images": images,
                "is_store": is_store,
                "products": products,
                "raw_text": soup.get_text()  # First 2000 chars
            }
        except Exception as e:
            return {"error": f"Failed to scrape URL: {str(e)}"}
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        title_tags = ['h1', 'title', '[property="og:title"]']
        for tag in title_tags:
            element = soup.select_one(tag)
            if element:
                return element.get_text().strip()
        return "Unknown Product"
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        desc_selectors = [
            'meta[name="description"]',
            'meta[property="og:description"]',
            '.product-description',
            '#product-description'
        ]
        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                return element.get('content', element.get_text()).strip()
        return ""
    
    def _extract_price(self, soup: BeautifulSoup) -> str:
        price_selectors = ['.price', '.product-price', '[itemprop="price"]', '.cost']
        for selector in price_selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        return "Price not found"
    
    def _extract_images(self, soup: BeautifulSoup) -> List[str]:
        images = []
        img_tags = soup.find_all('img', limit=5)
        for img in img_tags:
            src = img.get('src') or img.get('data-src')
            if src and 'product' in src.lower():
                images.append(src)
        return images[:3]
    
    def _is_store_page(self, soup: BeautifulSoup, url: str) -> bool:
        # Check if page contains multiple products
        product_indicators = ['.product-item', '.product-card', '[data-product]']
        for indicator in product_indicators:
            if len(soup.select(indicator)) > 1:
                return True
        return 'shop' in url.lower() or 'store' in url.lower()
    
    def _extract_products(self, soup: BeautifulSoup) -> List[Dict]:
        products = []
        product_selectors = ['.product-item', '.product-card', '[data-product]']
        
        for selector in product_selectors:
            items = soup.select(selector)[:10]  # Limit to 10 products
            if items:
                for idx, item in enumerate(items):
                    title = item.select_one('h2, h3, .product-title')
                    title_text = title.get_text().strip() if title else f"Product {idx+1}"
                    products.append({
                        "id": idx + 1,
                        "name": title_text
                    })
                break
        return products

class ProductAnalyzer:
    """Analyzes product data using LangChain and OpenAI"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.7,
            openai_api_key=Config.OPENAI_API_KEY
        )
    
    def analyze_product(self, product_data: Dict) -> Dict:
        """Generate comprehensive product analysis"""
        
        analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert marketing analyst specializing in product analysis and target audience identification."),
            ("human", """
Analyze this product and provide a detailed analysis:

Product Name: {title}
Description: {description}
Price: {price}
Additional Context: {raw_text}

Provide:
1. Product Category and Key Features
2. Target Audience (demographics, psychographics, pain points)
3. Unique Selling Propositions (USPs)
4. Marketing Angles and Emotional Triggers
5. Competitive Positioning

Format as JSON with keys: category, features, target_audience, usps, marketing_angles, positioning
""")
        ])
        
        # Modern LCEL chain
        chain = analysis_prompt | self.llm | StrOutputParser()
        
        result = chain.invoke({
            "title": product_data.get('title', ''),
            "description": product_data.get('description', ''),
            "price": product_data.get('price', ''),
            "raw_text": product_data.get('raw_text', '')
        })
        
        try:
            return json.loads(result)
        except:
            return {"analysis": result}
    
    def generate_ad_scripts(self, product_data: Dict, analysis: Dict) -> List[str]:
        """Generate 3 short-form ad campaign scripts"""
        
        script_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a creative copywriter specializing in short-form video ad scripts for social media."),
            ("human", """
Create 3 unique short-form video ad scripts (30-45 seconds each) for this product:

Product: {title}
Target Audience: {target_audience}
USPs: {usps}
Marketing Angles: {marketing_angles}

Each script should:
- Hook viewers in the first 3 seconds
- Address a pain point or desire
- Highlight key benefits
- Include a clear call-to-action
- Be conversational and engaging
- Use AIDA framework (Attention, Interest, Desire, Action)

Format each script with:
SCRIPT [1/2/3]:
[Script content - spoken word only, 30-45 seconds when read aloud, around 100 words max.]
---

Make each script distinctly different in approach (problem-solution, testimonial-style, lifestyle-focused).
Output only the voice over without additional commentary.
""")
        ])
        
        # Modern LCEL chain
        chain = script_prompt | self.llm | StrOutputParser()
        
        result = chain.invoke({
            "title": product_data.get('title', ''),
            "target_audience": str(analysis.get('target_audience', '')),
            "usps": str(analysis.get('usps', '')),
            "marketing_angles": str(analysis.get('marketing_angles', ''))
        })
        
        # Parse the scripts
        scripts = []
        parts = result.split('---')
        for part in parts[:3]:
            if 'SCRIPT' in part:
                script_text = part.split(':', 1)[-1].strip()
                if script_text:
                    scripts.append(script_text)
        
        return scripts if scripts else [result]

class ElevenLabsVoiceGenerator:
    """Handles text-to-speech generation using Eleven Labs API"""
    
    def __init__(self):
        self.api_key = Config.ELEVENLABS_API_KEY
        self.voice_id = "raMcNf2S8wCmuaBcyI6E"  # Tyler Kirk voice ID
    
    def generate_voice(self, text: str, output_filename: str = "voiceover.mp3") -> str:
        """Generate voice from text and save to file"""
        
        url = f"{Config.ELEVENLABS_TTS_URL}/{self.voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        try:
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            
            # Save audio file
            with open(output_filename, 'wb') as f:
                f.write(response.content)
            
            print(f"✓ Voice generated and saved to {output_filename}")
            return output_filename
        except Exception as e:
            print(f"✗ Error generating voice: {str(e)}")
            return None

class HeyGenAvatarIntegrator:
    """Integrates voiceover with HeyGen avatar"""
    
    def __init__(self):
        self.api_key = Config.HEYGEN_API_KEY
    
    def create_avatar_video(self, audio_url: str, avatar_id: str = "default") -> Dict:
        """Create video with HeyGen avatar and audio"""
        
        headers = {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json"
        }
        
        # Note: You'll need to upload the audio file to a publicly accessible URL
        # or use HeyGen's audio upload endpoint first
        
        data = {
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar_id,
                    "avatar_style": "normal"
                },
                "voice": {
                    "type": "audio",
                    "audio_url": audio_url
                },
                "background": {
                    "type": "color",
                    "value": "#FFFFFF"
                }
            }],
            "dimension": {
                "width": 1080,
                "height": 1920
            },
            "aspect_ratio": "9:16"
        }
        
        try:
            response = requests.post(
                Config.HEYGEN_CREATE_VIDEO_URL,
                json=data,
                headers=headers
            )
            response.raise_for_status()
            result = response.json()
            
            print(f"✓ Avatar video creation initiated")
            print(f"  Video ID: {result.get('video_id')}")
            
            return result
        except Exception as e:
            print(f"✗ Error creating avatar video: {str(e)}")
            return {"error": str(e)}
    
    def check_video_status(self, video_id: str) -> Dict:
        """Check the status of video generation"""
        
        headers = {
            "X-Api-Key": self.api_key
        }
        
        params = {
            "video_id": video_id
        }
        
        try:
            response = requests.get(
                Config.HEYGEN_STATUS_URL,
                params=params,
                headers=headers
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

class AdCampaignAgent:
    """Main orchestrator for the ad campaign generation workflow"""
    
    def __init__(self):
        self.scraper = ProductScraper()
        self.analyzer = ProductAnalyzer()
        self.voice_gen = ElevenLabsVoiceGenerator()
        self.heygen = HeyGenAvatarIntegrator()
    
    def run(self):
        """Execute the full workflow"""
        
        print("=" * 60)
        print("🎬 Product Ad Campaign Generator")
        print("=" * 60)
        
        # Step 1: Get URL from user
        url = input("\n📎 Enter the product or store URL: ").strip()
        
        if not url:
            print("❌ No URL provided. Exiting.")
            return
        
        print(f"\n🔍 Scraping data from: {url}")
        product_data = self.scraper.scrape_url(url)
        
        if "error" in product_data:
            print(f"❌ {product_data['error']}")
            return
        
        # Step 2: Handle store vs product selection
        selected_product = product_data
        
        if product_data.get("is_store") and product_data.get("products"):
            print(f"\n🏪 Store detected with {len(product_data['products'])} products:")
            for prod in product_data['products']:
                print(f"  {prod['id']}. {prod['name']}")
            
            choice = input("\n🔢 Select a product number (or press Enter to analyze the store): ").strip()
            
            if choice.isdigit() and 1 <= int(choice) <= len(product_data['products']):
                selected_product['title'] = product_data['products'][int(choice)-1]['name']
                print(f"\n✓ Selected: {selected_product['title']}")
        
        # Step 3: Analyze the product
        print(f"\n🔬 Analyzing product: {selected_product.get('title', 'Unknown')}")
        analysis = self.analyzer.analyze_product(selected_product)
        
        print("\n📊 Analysis Complete:")
        print(f"  Category: {analysis.get('category', 'N/A')}")
        print(f"  Target Audience: {str(analysis.get('target_audience', 'N/A'))}...")
        
        # Step 4: Generate ad scripts
        print("\n✍️  Generating 3 ad campaign scripts...")
        scripts = self.analyzer.generate_ad_scripts(selected_product, analysis)
        
        print(f"\n📝 Generated {len(scripts)} scripts:")
        for i, script in enumerate(scripts, 1):
            print(f"\n  SCRIPT {i}:")
            print(f"{script}")
        
        # Step 5: Select script for voice generation
        script_choice = input("\n🎙️  Which script to convert to voice? (1-3, default=1): ").strip()
        script_idx = int(script_choice) - 1 if script_choice.isdigit() else 0
        script_idx = max(0, min(script_idx, len(scripts) - 1))
        
        selected_script = scripts[script_idx]
        
        # Step 6: Generate voice
        print(f"\n🎵 Generating voice for Script {script_idx + 1}...")
        audio_file = self.voice_gen.generate_voice(selected_script, f"script_{script_idx+1}_voice.mp3")
        
        if not audio_file:
            print("❌ Voice generation failed. Exiting.")
            return
        
        # Step 7: Integrate with HeyGen avatar
        print("\n🤖 Integrating with HeyGen avatar...")
        print("⚠️  Note: You need to upload the audio file to a public URL first.")
        
        audio_url = input("Enter the public URL of the audio file (or press Enter to skip): ").strip()
        
        if audio_url:
            avatar_result = self.heygen.create_avatar_video(audio_url)
            
            if "video_id" in avatar_result:
                video_id = avatar_result["video_id"]
                print(f"\n✓ Video generation started!")
                print(f"  Video ID: {video_id}")
                
                # Check status
                print("\n⏳ Checking video status...")
                time.sleep(5)
                status = self.heygen.check_video_status(video_id)
                print(f"  Status: {status.get('status', 'Unknown')}")
                
                if status.get('video_url'):
                    print(f"  Video URL: {status['video_url']}")
        else:
            print("ℹ️  Skipped HeyGen integration. Audio file saved locally.")
        
        print("\n" + "=" * 60)
        print("✅ Campaign generation complete!")
        print("=" * 60)
        
        # Save results
        results = {
            "product": selected_product.get('title'),
            "analysis": analysis,
            "scripts": scripts,
            "audio_file": audio_file
        }
        
        with open('campaign_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        print("\n💾 Results saved to campaign_results.json")

def main():
    """Entry point"""
    
    # Check for required API keys
    required_keys = {
        "OPENAI_API_KEY": Config.OPENAI_API_KEY,
        "ELEVENLABS_API_KEY": Config.ELEVENLABS_API_KEY,
        "HEYGEN_API_KEY": Config.HEYGEN_API_KEY
    }
    
    missing_keys = [k for k, v in required_keys.items() if not v]
    
    if missing_keys:
        print("⚠️  Warning: Missing API keys:")
        for key in missing_keys:
            print(f"  - {key}")
        print("\nSet them as environment variables before running.")
        
        proceed = input("\nContinue anyway? (y/n): ").strip().lower()
        if proceed != 'y':
            return
    
    # Run the agent
    agent = AdCampaignAgent()
    agent.run()

if __name__ == "__main__":
    main()