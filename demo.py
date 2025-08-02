"""
GGen API Demo Script
Shows how to use the character generation API
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

class GGenAPIDemo:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.token = None
    
    def login(self, username, password):
        """Login and get JWT token"""
        print("🔑 Logging in...")
        response = self.session.post(f"{self.base_url}/api/token/", {
            "username": username,
            "password": password
        })
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access"]
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
            print("✅ Login successful!")
            return True
        else:
            print(f"❌ Login failed: {response.text}")
            return False
    
    def create_character(self, name, description, age=25, hair_color="brown", eye_color="blue"):
        """Create a new character"""
        print(f"👤 Creating character: {name}")
        
        character_data = {
            "name": name,
            "description": description,
            "age": age,
            "hair_color": hair_color,
            "eye_color": eye_color,
            "preferred_style": "photorealistic"
        }
        
        response = self.session.post(f"{self.base_url}/api/characters/create/", character_data)
        
        if response.status_code == 201:
            character = response.json()
            print(f"✅ Character created: {character['name']} (ID: {character['id']})")
            return character
        else:
            print(f"❌ Character creation failed: {response.text}")
            return None
    
    def list_characters(self):
        """List all user's characters"""
        print("📋 Fetching characters...")
        response = self.session.get(f"{self.base_url}/api/characters/")
        
        if response.status_code == 200:
            characters = response.json()
            print(f"✅ Found {len(characters)} characters:")
            for char in characters:
                print(f"   - {char['name']} (ID: {char['id']})")
            return characters
        else:
            print(f"❌ Failed to fetch characters: {response.text}")
            return []
    
    def generate_video(self, character_id, prompt, duration=3.0, fps=24, style="photorealistic"):
        """Request character video generation"""
        print(f"🎬 Requesting video generation...")
        
        video_data = {
            "character_id": character_id,
            "prompt": prompt,
            "style": style,
            "resolution": "1024x576",
            "duration": duration,
            "fps": fps,
            "motion_strength": 0.7,
            "camera_movement": "static"
        }
        
        response = self.session.post(f"{self.base_url}/api/generate/video/", video_data)
        
        if response.status_code == 201:
            request_data = response.json()
            print(f"✅ Video generation request created: {request_data['id']}")
            return request_data
        else:
            print(f"❌ Video generation request failed: {response.text}")
            return None
    
    def image_to_video(self, character_id, source_image_id, duration=3.0):
        """Convert an image to video"""
        print(f"🎥 Requesting image-to-video conversion...")
        
        conversion_data = {
            "character_id": character_id,
            "source_image_id": source_image_id,
            "prompt": "smooth motion, natural movement",
            "duration": duration,
            "fps": 24,
            "motion_strength": 0.6
        }
        
        response = self.session.post(f"{self.base_url}/api/generate/image-to-video/", conversion_data)
        
        if response.status_code == 201:
            request_data = response.json()
            print(f"✅ Image-to-video request created: {request_data['id']}")
            return request_data
        else:
            print(f"❌ Image-to-video request failed: {response.text}")
            return None
    
    def generate_dance_video(self, character_id, dance_style="modern dance", duration=10.0):
        """Generate a dance video"""
        print(f"💃 Requesting dance video generation...")
        
        dance_data = {
            "character_id": character_id,
            "dance_style": dance_style,
            "music_genre": "pop",
            "duration": duration,
            "fps": 30
        }
        
        response = self.session.post(f"{self.base_url}/api/generate/dance/", dance_data)
        
        if response.status_code == 201:
            request_data = response.json()
            print(f"✅ Dance video request created: {request_data['id']}")
            return request_data
        else:
            print(f"❌ Dance video request failed: {response.text}")
            return None
    
    def generate_talking_head(self, character_id, text_to_speak, source_image_id=None):
        """Generate a talking head video"""
        print(f"🗣️ Requesting talking head video...")
        
        talking_data = {
            "character_id": character_id,
            "text_to_speak": text_to_speak,
            "voice_style": "natural"
        }
        
        if source_image_id:
            talking_data["source_image_id"] = source_image_id
        
        response = self.session.post(f"{self.base_url}/api/generate/talking-head/", talking_data)
        
        if response.status_code == 201:
            request_data = response.json()
            print(f"✅ Talking head request created: {request_data['id']}")
            return request_data
        else:
            print(f"❌ Talking head request failed: {response.text}")
            return None
    
    def list_video_settings(self):
        """List available video settings presets"""
        print("🎬 Fetching video settings...")
        response = self.session.get(f"{self.base_url}/api/video-settings/")
        
        if response.status_code == 200:
            settings = response.json()
            print(f"✅ Available video settings ({len(settings)}):")
            for setting in settings:
                print(f"   - {setting['name']}: {setting['description']}")
                print(f"     Duration: {setting['default_duration']}s, FPS: {setting['default_fps']}")
            return settings
        else:
            print(f"❌ Failed to fetch video settings: {response.text}")
            return []
    
    def generate_image(self, character_id, prompt, style="photorealistic"):
        """Request character image generation"""
        print(f"🎨 Requesting image generation...")
        
        generation_data = {
            "character_id": character_id,
            "prompt": prompt,
            "style": style,
            "resolution": "1024x1024"
        }
        
        response = self.session.post(f"{self.base_url}/api/generate/", generation_data)
        
        if response.status_code == 201:
            request_data = response.json()
            print(f"✅ Generation request created: {request_data['id']}")
            return request_data
        else:
            print(f"❌ Generation request failed: {response.text}")
            return None
    
    def check_queue_status(self):
        """Check generation queue status"""
        print("⏳ Checking queue status...")
        response = self.session.get(f"{self.base_url}/api/queue/")
        
        if response.status_code == 200:
            queue_items = response.json()
            print(f"📊 Queue status ({len(queue_items)} items):")
            for item in queue_items:
                print(f"   - {item['character_name']}: {item['status']} ({item['progress_percentage']}%)")
            return queue_items
        else:
            print(f"❌ Failed to check queue: {response.text}")
            return []
    
    def get_server_status(self):
        """Get ComfyUI server status"""
        print("🖥️ Checking server status...")
        response = self.session.get(f"{self.base_url}/api/servers/status/")
        
        if response.status_code == 200:
            status = response.json()
            print(f"📈 Server Status:")
            print(f"   - Total servers: {status['total_servers']}")
            print(f"   - Online servers: {status['online_servers']}")
            print(f"   - Total queue size: {status['total_queue_size']}")
            return status
        else:
            print(f"❌ Failed to get server status: {response.text}")
            return None
    
    def list_styles(self):
        """List available generation styles"""
        print("🎭 Fetching available styles...")
        response = self.session.get(f"{self.base_url}/api/styles/")
        
        if response.status_code == 200:
            styles = response.json()
            print(f"✅ Available styles ({len(styles)}):")
            for style in styles:
                print(f"   - {style['name']}: {style['description']}")
            return styles
        else:
            print(f"❌ Failed to fetch styles: {response.text}")
            return []

def main():
    """Demo main function"""
    print("🎯 GGen API Demo")
    print("=" * 40)
    print("This demo shows how to use the character generation API")
    print("Make sure the Django server is running: python manage.py runserver")
    print()
    
    # Initialize API client
    api = GGenAPIDemo()
    
    # Get login credentials
    print("Please provide your admin credentials:")
    username = input("Username: ")
    password = input("Password: ")
    
    # Login
    if not api.login(username, password):
        return
    
    print("\n" + "=" * 40)
    
    # List existing characters
    characters = api.list_characters()
    
    # Create a new character if none exist
    if not characters:
        print("\n📝 No characters found. Let's create one!")
        name = input("Character name (default: Emma): ") or "Emma"
        description = input("Description (default: Beautiful young woman): ") or "Beautiful young woman"
        
        character = api.create_character(
            name=name,
            description=description,
            age=25,
            hair_color="blonde",
            eye_color="blue"
        )
        
        if character:
            characters = [character]
    
    if characters:
        character = characters[0]
        print(f"\n🎨 Using character: {character['name']}")
        
        # List available styles and video settings
        api.list_styles()
        api.list_video_settings()
        
        print("\n" + "=" * 50)
        print("🎯 GENERATION OPTIONS")
        print("=" * 50)
        print("1. Generate Image")
        print("2. Generate Video")
        print("3. Generate Dance Video")
        print("4. Generate Talking Head Video")
        print("5. Image-to-Video (requires existing image)")
        
        choice = input("\nSelect generation type (1-5, default: 1): ") or "1"
        
        if choice == "1":
            # Generate image
            prompt = input("Enter generation prompt (default: portrait, smiling): ") or "portrait, smiling"
            style = input("Enter style (default: photorealistic): ") or "photorealistic"
            
            generation_request = api.generate_image(
                character_id=character['id'],
                prompt=prompt,
                style=style
            )
            
        elif choice == "2":
            # Generate video
            prompt = input("Enter video prompt (default: portrait, gentle movement): ") or "portrait, gentle movement"
            duration = float(input("Enter duration in seconds (default: 3.0): ") or "3.0")
            style = input("Enter style (default: photorealistic): ") or "photorealistic"
            
            generation_request = api.generate_video(
                character_id=character['id'],
                prompt=prompt,
                duration=duration,
                style=style
            )
            
        elif choice == "3":
            # Generate dance video
            dance_style = input("Enter dance style (default: modern dance): ") or "modern dance"
            duration = float(input("Enter duration in seconds (default: 10.0): ") or "10.0")
            
            generation_request = api.generate_dance_video(
                character_id=character['id'],
                dance_style=dance_style,
                duration=duration
            )
            
        elif choice == "4":
            # Generate talking head
            text_to_speak = input("Enter text to speak: ")
            if not text_to_speak:
                text_to_speak = "Hello! I'm a character generated by the GGen API. This is an example of text-to-speech video generation."
            
            generation_request = api.generate_talking_head(
                character_id=character['id'],
                text_to_speak=text_to_speak
            )
            
        elif choice == "5":
            # Image-to-video
            print("Note: This requires an existing character image.")
            print("For demo purposes, creating a mock request...")
            
            generation_request = api.image_to_video(
                character_id=character['id'],
                source_image_id="00000000-0000-0000-0000-000000000000",  # Mock ID
                duration=3.0
            )
        
        else:
            print("Invalid choice, generating image by default...")
            generation_request = api.generate_image(
                character_id=character['id'],
                prompt="portrait, smiling",
                style="photorealistic"
            )
        
        if generation_request:
            print(f"\n⏳ Generation queued. Request ID: {generation_request['id']}")
            print("Note: Without ComfyUI servers configured, requests will remain in 'pending' status")
            print("Video generation requires Stable Video Diffusion or similar models loaded in ComfyUI")
    
    # Check server status
    print("\n" + "=" * 40)
    api.get_server_status()
    
    # Check queue status
    print("\n" + "=" * 40)
    api.check_queue_status()
    
    print("\n🎉 Demo complete!")
    print("Visit http://localhost:8000/ for the interactive API documentation")

if __name__ == "__main__":
    main()
