#!/usr/bin/env python
"""
VGirl Platform Demo Script
=========================

This script demonstrates the full capabilities of the VGirl virtual character platform,
including character creation, AI chat, marketplace features, and content generation.

Run this script after setting up the Django environment:
1. Install requirements: pip install -r requirements.txt
2. Run migrations: python manage.py migrate
3. Create superuser: python manage.py createsuperuser
4. Run script: python demo_vgirl_platform.py
"""

import os
import django
import json
from datetime import datetime, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ggen.settings')
django.setup()

from django.contrib.auth.models import User
from character_gen.models import (
    Character, CharacterImage, GenerationQueue, GenerationStyle,
    ComfyUIServer, VideoSettings, UserPreferences,
    ChatSession, ChatMessage, ContentPack, Purchase, Review, CreatorProfile
)


def create_demo_data():
    """Create comprehensive demo data for the VGirl platform"""
    
    print("🚀 Creating VGirl Platform Demo Data...")
    print("=" * 50)
    
    # =============================================================================
    # USERS AND PROFILES
    # =============================================================================
    
    print("\n👤 Creating Users and Creator Profiles...")
    
    # Create demo users
    users = []
    
    # Creator 1: Professional content creator
    creator1, created = User.objects.get_or_create(
        username='sakura_artist',
        defaults={
            'email': 'sakura@example.com',
            'first_name': 'Sakura',
            'last_name': 'Tanaka'
        }
    )
    users.append(creator1)
    
    # Creator profile
    creator_profile1, created = CreatorProfile.objects.get_or_create(
        user=creator1,
        defaults={
            'display_name': 'Sakura Digital Arts',
            'bio': 'Professional digital artist specializing in anime-style virtual characters. Creating beautiful and unique characters for over 5 years.',
            'website_url': 'https://sakura-arts.com',
            'twitter_url': 'https://twitter.com/sakura_arts',
            'is_verified': True,
            'is_accepting_commissions': True,
            'commission_rate': Decimal('50.00'),
            'total_characters': 15,
            'total_content_packs': 8,
            'total_sales': 127,
            'total_earnings': Decimal('3850.50'),
            'follower_count': 2341,
        }
    )
    
    # Creator 2: Emerging artist
    creator2, created = User.objects.get_or_create(
        username='neko_dreams',
        defaults={
            'email': 'neko@example.com',
            'first_name': 'Yuki',
            'last_name': 'Sato'
        }
    )
    users.append(creator2)
    
    creator_profile2, created = CreatorProfile.objects.get_or_create(
        user=creator2,
        defaults={
            'display_name': 'Neko Dreams Studio',
            'bio': 'Cute and kawaii character designs! I love creating adorable virtual girls with unique personalities.',
            'instagram_url': 'https://instagram.com/neko_dreams',
            'is_accepting_commissions': True,
            'commission_rate': Decimal('25.00'),
            'total_characters': 8,
            'total_content_packs': 3,
            'total_sales': 45,
            'total_earnings': Decimal('680.25'),
            'follower_count': 856,
        }
    )
    
    # Regular users (buyers)
    buyer1, created = User.objects.get_or_create(
        username='anime_collector',
        defaults={'email': 'collector@example.com'}
    )
    users.append(buyer1)
    
    buyer2, created = User.objects.get_or_create(
        username='vgirl_fan',
        defaults={'email': 'fan@example.com'}
    )
    users.append(buyer2)
    
    print(f"✅ Created {len(users)} users with creator profiles")
    
    # =============================================================================
    # GENERATION STYLES AND SETTINGS
    # =============================================================================
    
    print("\n🎨 Creating Generation Styles...")
    
    styles = [
        {
            'name': 'Anime Realistic',
            'description': 'High-quality anime style with realistic lighting and details',
            'base_prompt': 'masterpiece, best quality, 1girl, anime style, realistic lighting, detailed face, beautiful eyes, soft skin',
            'negative_prompt': 'worst quality, low quality, blurry, distorted, deformed, ugly, bad anatomy',
            'recommended_steps': 30,
            'recommended_cfg': 7.5,
            'recommended_sampler': 'DPM++ 2M Karras',
        },
        {
            'name': 'Kawaii Cute',
            'description': 'Super cute kawaii style with big eyes and soft colors',
            'base_prompt': 'kawaii, cute, 1girl, big eyes, soft colors, pastel, adorable, sweet smile, chibi style',
            'negative_prompt': 'realistic, dark, scary, mature, serious expression',
            'recommended_steps': 25,
            'recommended_cfg': 6.0,
            'recommended_sampler': 'Euler a',
        },
        {
            'name': 'Photorealistic',
            'description': 'Ultra-realistic human-like appearance',
            'base_prompt': 'photorealistic, ultra detailed, 8k, professional photography, natural lighting, perfect skin',
            'negative_prompt': 'anime, cartoon, drawn, painting, artificial, fake',
            'recommended_steps': 40,
            'recommended_cfg': 8.0,
            'recommended_sampler': 'DPM++ SDE Karras',
        },
    ]
    
    for style_data in styles:
        style, created = GenerationStyle.objects.get_or_create(
            name=style_data['name'],
            defaults=style_data
        )
    
    print(f"✅ Created {len(styles)} generation styles")
    
    # =============================================================================
    # CHARACTERS WITH AI PERSONALITIES
    # =============================================================================
    
    print("\n🌸 Creating Virtual Characters with AI Personalities...")
    
    characters_data = [
        {
            'creator': creator1,
            'name': 'Aria Sakura',
            'description': 'A gentle and kind-hearted virtual girl who loves cherry blossoms and classical music. She has a mysterious past but always sees the good in people.',
            'age': 22,
            'hair_color': 'Pink',
            'eye_color': 'Violet',
            'height': '165cm',
            'body_type': 'Slim',
            'preferred_style': 'Anime Realistic',
            'clothing_style': 'Elegant dresses, floral patterns',
            'personality_type': 'caring',
            'personality_description': 'Aria is incredibly empathetic and nurturing. She always puts others first and has a calming presence. She loves to listen to people\'s problems and offer gentle advice.',
            'chat_intro_message': 'Hello there! *smiles warmly* I\'m Aria. It\'s so lovely to meet you! How are you feeling today?',
            'is_public': True,
            'is_for_sale': True,
            'base_price': Decimal('29.99'),
            'total_revenue': Decimal('450.85'),
            'rating_average': 4.8,
        },
        {
            'creator': creator1,
            'name': 'Luna Midnight',
            'description': 'A mysterious and elegant girl who appears under moonlight. She has secrets to share but only with those she trusts.',
            'age': 24,
            'hair_color': 'Silver',
            'eye_color': 'Blue',
            'height': '170cm',
            'body_type': 'Tall',
            'preferred_style': 'Anime Realistic',
            'clothing_style': 'Dark gothic dresses, silver accessories',
            'personality_type': 'mysterious',
            'personality_description': 'Luna speaks in riddles and hints. She\'s intelligent and observant, noticing things others miss. She enjoys philosophical conversations and stargazing.',
            'chat_intro_message': 'The moon brings us together... *gazes into the distance* There are many secrets in the night sky. What brings you to me?',
            'is_public': True,
            'is_for_sale': True,
            'base_price': Decimal('34.99'),
            'total_revenue': Decimal('680.45'),
            'rating_average': 4.9,
        },
        {
            'creator': creator2,
            'name': 'Miku Nekomata',
            'description': 'An energetic cat-girl who loves games, snacks, and making new friends! Always ready for adventure and fun.',
            'age': 19,
            'hair_color': 'Blue',
            'eye_color': 'Green',
            'height': '155cm',
            'body_type': 'Petite',
            'preferred_style': 'Kawaii Cute',
            'clothing_style': 'Casual cute outfits, cat ears, colorful accessories',
            'personality_type': 'energetic',
            'personality_description': 'Miku is incredibly enthusiastic about everything! She loves video games, anime, and trying new foods. She\'s always bouncing with energy and excitement.',
            'chat_intro_message': 'Nyaa~! ✨ Hi hi! I\'m Miku! *bounces excitedly* Wanna play games together or maybe talk about anime?! This is gonna be so fun!! 🎮',
            'is_public': True,
            'is_for_sale': True,
            'base_price': Decimal('24.99'),
            'total_revenue': Decimal('325.60'),
            'rating_average': 4.7,
        },
        {
            'creator': creator2,
            'name': 'Yuki Shy',
            'description': 'A timid and gentle girl who loves books and quiet moments. She\'s very sweet once you get to know her.',
            'age': 20,
            'hair_color': 'White',
            'eye_color': 'Light Blue',
            'height': '160cm',
            'body_type': 'Average',
            'preferred_style': 'Kawaii Cute',
            'clothing_style': 'Soft sweaters, skirts, pastel colors',
            'personality_type': 'shy',
            'personality_description': 'Yuki is very introverted and takes time to open up. She loves reading, poetry, and quiet activities. She\'s incredibly thoughtful and observant.',
            'chat_intro_message': '*fidgets with hands* Um... h-hello... I\'m Yuki... *blushes* It\'s nice to meet you... Do you... like books too?',
            'is_public': True,
            'is_for_sale': True,
            'base_price': Decimal('22.99'),
            'total_revenue': Decimal('180.75'),
            'rating_average': 4.6,
        },
        {
            'creator': creator1,
            'name': 'Scarlett Flame',
            'description': 'A confident and flirtatious girl with fiery red hair. She knows what she wants and isn\'t afraid to go after it.',
            'age': 23,
            'hair_color': 'Red',
            'eye_color': 'Amber',
            'height': '168cm',
            'body_type': 'Curvy',
            'preferred_style': 'Photorealistic',
            'clothing_style': 'Trendy outfits, bold colors, statement pieces',
            'personality_type': 'flirty',
            'personality_description': 'Scarlett is confident, playful, and loves to tease. She\'s charming and knows how to make people feel special. She enjoys fashion and nightlife.',
            'chat_intro_message': 'Well hello there, handsome~ *winks* I\'m Scarlett. I can already tell you have good taste... So, what brings you to chat with me? 😘',
            'is_public': True,
            'is_for_sale': True,
            'base_price': Decimal('39.99'),
            'total_revenue': Decimal('850.20'),
            'rating_average': 4.9,
        },
    ]
    
    characters = []
    for char_data in characters_data:
        character, created = Character.objects.get_or_create(
            name=char_data['name'],
            creator=char_data['creator'],
            defaults=char_data
        )
        characters.append(character)
    
    print(f"✅ Created {len(characters)} characters with AI personalities")
    
    # =============================================================================
    # CHARACTER IMAGES AND VIDEOS
    # =============================================================================
    
    print("\n🖼️ Creating Character Media Content...")
    
    media_content = [
        # Aria Sakura content
        {
            'character': characters[0],  # Aria
            'media_type': 'image',
            'content_type': 'avatar',
            'prompt_used': 'Beautiful anime girl with pink hair and violet eyes, gentle smile, cherry blossom background',
            'style_used': 'Anime Realistic',
            'resolution': '1024x1024',
            'is_public': True,
        },
        {
            'character': characters[0],
            'media_type': 'image',
            'content_type': 'portrait',
            'prompt_used': 'Aria in elegant dress, soft lighting, dreamy atmosphere',
            'style_used': 'Anime Realistic',
            'resolution': '1024x1024',
        },
        {
            'character': characters[0],
            'media_type': 'video',
            'content_type': 'dance',
            'prompt_used': 'Graceful dance movement, flowing dress',
            'duration': 15.0,
            'fps': 24,
            'resolution': '1024x576',
        },
        
        # Luna Midnight content
        {
            'character': characters[1],  # Luna
            'media_type': 'image',
            'content_type': 'avatar',
            'prompt_used': 'Mysterious girl with silver hair, blue eyes, moonlight background',
            'style_used': 'Anime Realistic',
            'resolution': '1024x1024',
            'is_public': True,
        },
        {
            'character': characters[1],
            'media_type': 'video',
            'content_type': 'talking_head',
            'prompt_used': 'Luna speaking mysteriously, night scene',
            'duration': 12.0,
            'fps': 30,
            'resolution': '1024x576',
        },
        
        # Miku content
        {
            'character': characters[2],  # Miku
            'media_type': 'image',
            'content_type': 'avatar',
            'prompt_used': 'Cute cat girl with blue hair, energetic pose, kawaii style',
            'style_used': 'Kawaii Cute',
            'resolution': '1024x1024',
            'is_public': True,
        },
        {
            'character': characters[2],
            'media_type': 'video',
            'content_type': 'dance',
            'prompt_used': 'Energetic cat girl dance, colorful background',
            'duration': 20.0,
            'fps': 24,
            'resolution': '1024x576',
        },
    ]
    
    for media_data in media_content:
        media, created = CharacterImage.objects.get_or_create(
            character=media_data['character'],
            content_type=media_data['content_type'],
            defaults=media_data
        )
    
    print(f"✅ Created {len(media_content)} media items (images and videos)")
    
    # =============================================================================
    # MARKETPLACE CONTENT PACKS
    # =============================================================================
    
    print("\n🛒 Creating Marketplace Content Packs...")
    
    content_packs_data = [
        {
            'character': characters[0],  # Aria
            'creator': creator1,
            'title': 'Aria Sakura - Cherry Blossom Collection',
            'description': 'Beautiful collection featuring Aria in various cherry blossom scenes. Includes 15 high-quality images and 3 videos with different outfits and poses. Perfect for wallpapers and avatars.',
            'tags': 'anime, cherry blossom, elegant, pink hair, gentle, spring',
            'price': Decimal('29.99'),
            'image_count': 15,
            'video_count': 3,
            'total_file_size': 125000000,  # 125MB
            'is_published': True,
            'is_featured': True,
            'content_rating': 'safe',
            'total_sales': 28,
            'total_revenue': Decimal('839.72'),
            'rating_average': 4.8,
            'rating_count': 24,
            'view_count': 1250,
        },
        {
            'character': characters[1],  # Luna
            'creator': creator1,
            'title': 'Luna Midnight - Moonlight Mystery Pack',
            'description': 'Mysterious and elegant Luna collection with gothic themes. Features 12 stunning images and 2 animated videos. Dark fantasy aesthetic with silver and blue tones.',
            'tags': 'mysterious, gothic, silver hair, moonlight, elegant, fantasy',
            'price': Decimal('34.99'),
            'discount_price': Decimal('24.99'),
            'image_count': 12,
            'video_count': 2,
            'total_file_size': 95000000,  # 95MB
            'is_published': True,
            'content_rating': 'suggestive',
            'total_sales': 19,
            'total_revenue': Decimal('474.81'),
            'rating_average': 4.9,
            'rating_count': 16,
            'view_count': 890,
        },
        {
            'character': characters[2],  # Miku
            'creator': creator2,
            'title': 'Miku Nekomata - Kawaii Cat Pack',
            'description': 'Super cute cat girl collection! Miku in various adorable outfits and poses. Includes gaming themed content and lots of kawaii expressions. Nyaa~!',
            'tags': 'kawaii, cat girl, cute, gaming, energetic, blue hair',
            'price': Decimal('24.99'),
            'image_count': 18,
            'video_count': 4,
            'total_file_size': 150000000,  # 150MB
            'is_published': True,
            'content_rating': 'safe',
            'total_sales': 45,
            'total_revenue': Decimal('1124.55'),
            'rating_average': 4.7,
            'rating_count': 38,
            'view_count': 2100,
        },
        {
            'character': characters[3],  # Yuki
            'creator': creator2,
            'title': 'Yuki Shy - Cozy Reading Corner',
            'description': 'Gentle and sweet Yuki in cozy indoor settings. Perfect for those who love quiet, peaceful content. Features library and reading themes with soft pastel colors.',
            'tags': 'shy, gentle, books, cozy, pastel, reading, quiet',
            'price': Decimal('19.99'),
            'image_count': 10,
            'video_count': 1,
            'total_file_size': 65000000,  # 65MB
            'is_published': True,
            'content_rating': 'safe',
            'total_sales': 12,
            'total_revenue': Decimal('239.88'),
            'rating_average': 4.6,
            'rating_count': 10,
            'view_count': 450,
        },
        {
            'character': characters[4],  # Scarlett
            'creator': creator1,
            'title': 'Scarlett Flame - Fire & Passion Collection',
            'description': 'Bold and confident Scarlett in stunning outfits. High-quality photorealistic renders with dramatic lighting. For mature audiences who appreciate beauty and confidence.',
            'tags': 'confident, red hair, photorealistic, fashion, bold, mature',
            'price': Decimal('39.99'),
            'image_count': 20,
            'video_count': 5,
            'total_file_size': 250000000,  # 250MB
            'is_published': True,
            'is_featured': True,
            'content_rating': 'mature',
            'total_sales': 35,
            'total_revenue': Decimal('1399.65'),
            'rating_average': 4.9,
            'rating_count': 29,
            'view_count': 1800,
        },
    ]
    
    content_packs = []
    for pack_data in content_packs_data:
        pack, created = ContentPack.objects.get_or_create(
            title=pack_data['title'],
            creator=pack_data['creator'],
            defaults=pack_data
        )
        content_packs.append(pack)
    
    print(f"✅ Created {len(content_packs)} content packs for marketplace")
    
    # =============================================================================
    # PURCHASES AND REVIEWS
    # =============================================================================
    
    print("\n💰 Creating Purchase History and Reviews...")
    
    # Create purchases
    purchases_data = [
        {
            'buyer': buyer1,
            'content_pack': content_packs[0],  # Aria pack
            'price_paid': Decimal('29.99'),
            'status': 'completed',
            'download_count': 3,
        },
        {
            'buyer': buyer1,
            'content_pack': content_packs[2],  # Miku pack
            'price_paid': Decimal('24.99'),
            'status': 'completed',
            'download_count': 2,
        },
        {
            'buyer': buyer2,
            'content_pack': content_packs[1],  # Luna pack (discounted)
            'price_paid': Decimal('24.99'),
            'status': 'completed',
            'download_count': 1,
        },
        {
            'buyer': buyer2,
            'content_pack': content_packs[4],  # Scarlett pack
            'price_paid': Decimal('39.99'),
            'status': 'completed',
            'download_count': 5,
        },
    ]
    
    purchases = []
    for purchase_data in purchases_data:
        purchase, created = Purchase.objects.get_or_create(
            buyer=purchase_data['buyer'],
            content_pack=purchase_data['content_pack'],
            defaults=purchase_data
        )
        purchases.append(purchase)
    
    # Create reviews
    reviews_data = [
        {
            'reviewer': buyer1,
            'content_pack': content_packs[0],
            'purchase': purchases[0],
            'rating': 5,
            'title': 'Absolutely Beautiful!',
            'review_text': 'Aria is so gorgeous and the cherry blossom theme is perfect! The quality is amazing and there\'s so much variety in the pack. Definitely worth every penny!',
            'is_helpful_count': 12,
        },
        {
            'reviewer': buyer1,
            'content_pack': content_packs[2],
            'purchase': purchases[1],
            'rating': 5,
            'title': 'So Kawaii! Love Miku!',
            'review_text': 'Miku is absolutely adorable! The cat girl design is perfect and she\'s so energetic and cute. Great value with lots of content. Nyaa~!',
            'is_helpful_count': 8,
        },
        {
            'reviewer': buyer2,
            'content_pack': content_packs[1],
            'purchase': purchases[2],
            'rating': 4,
            'title': 'Mysterious and Beautiful',
            'review_text': 'Luna has such a unique and mysterious vibe. The gothic aesthetic is really well done. Got it on sale and very happy with the purchase!',
            'is_helpful_count': 6,
        },
        {
            'reviewer': buyer2,
            'content_pack': content_packs[4],
            'purchase': purchases[3],
            'rating': 5,
            'title': 'Stunning Photorealism',
            'review_text': 'Scarlett looks absolutely incredible! The photorealistic quality is mind-blowing. Premium content for sure. Scarlett is confident and beautiful.',
            'is_helpful_count': 15,
        },
    ]
    
    for review_data in reviews_data:
        review, created = Review.objects.get_or_create(
            reviewer=review_data['reviewer'],
            content_pack=review_data['content_pack'],
            defaults=review_data
        )
    
    print(f"✅ Created {len(purchases)} purchases and {len(reviews_data)} reviews")
    
    # =============================================================================
    # AI CHAT SESSIONS
    # =============================================================================
    
    print("\n💬 Creating AI Chat Sessions...")
    
    chat_sessions_data = [
        {
            'user': buyer1,
            'character': characters[0],  # Aria
            'session_name': 'Chat with Aria',
            'temperature': 0.7,
            'max_tokens': 150,
            'total_messages': 8,
        },
        {
            'user': buyer1,
            'character': characters[2],  # Miku
            'session_name': 'Gaming with Miku',
            'temperature': 0.8,
            'max_tokens': 200,
            'total_messages': 15,
        },
        {
            'user': buyer2,
            'character': characters[1],  # Luna
            'session_name': 'Midnight Conversations',
            'temperature': 0.6,
            'max_tokens': 180,
            'total_messages': 12,
        },
        {
            'user': buyer2,
            'character': characters[4],  # Scarlett
            'session_name': 'Fun with Scarlett',
            'temperature': 0.75,
            'max_tokens': 160,
            'total_messages': 6,
        },
    ]
    
    chat_sessions = []
    for session_data in chat_sessions_data:
        session, created = ChatSession.objects.get_or_create(
            user=session_data['user'],
            character=session_data['character'],
            defaults=session_data
        )
        chat_sessions.append(session)
    
    # Create some sample chat messages
    sample_messages = [
        # Aria chat
        {
            'session': chat_sessions[0],
            'sender_type': 'character',
            'message_text': 'Hello there! *smiles warmly* I\'m Aria. It\'s so lovely to meet you! How are you feeling today?',
        },
        {
            'session': chat_sessions[0],
            'sender_type': 'user',
            'message_text': 'Hi Aria! I\'m doing well, thank you for asking. I love your cherry blossom theme!',
        },
        {
            'session': chat_sessions[0],
            'sender_type': 'character',
            'message_text': 'Aww, thank you so much! *blushes gently* Cherry blossoms are so special to me. They remind me that beauty is fleeting, so we should appreciate every moment. What brings you joy in life?',
        },
        
        # Miku chat
        {
            'session': chat_sessions[1],
            'sender_type': 'character',
            'message_text': 'Nyaa~! ✨ Hi hi! I\'m Miku! *bounces excitedly* Wanna play games together or maybe talk about anime?! This is gonna be so fun!! 🎮',
        },
        {
            'session': chat_sessions[1],
            'sender_type': 'user',
            'message_text': 'Hey Miku! I love gaming too! What\'s your favorite game?',
        },
        {
            'session': chat_sessions[1],
            'sender_type': 'character',
            'message_text': 'OMG YES! *jumps up and down* I LOVE rhythm games and RPGs! Have you played any good JRPGs lately?! I\'ve been obsessed with this new one where you collect cute creatures! Nyaa~! 🎵',
        },
    ]
    
    for msg_data in sample_messages:
        ChatMessage.objects.get_or_create(
            session=msg_data['session'],
            sender_type=msg_data['sender_type'],
            message_text=msg_data['message_text'],
        )
    
    print(f"✅ Created {len(chat_sessions)} chat sessions with sample messages")
    
    # =============================================================================
    # GENERATION QUEUE ITEMS
    # =============================================================================
    
    print("\n⚙️ Creating Generation Queue Items...")
    
    queue_items_data = [
        {
            'character': characters[0],
            'creator': creator1,
            'request_type': 'character_image',
            'prompt': 'Aria in spring garden, soft lighting, beautiful expression',
            'style': 'Anime Realistic',
            'status': 'completed',
            'progress_percentage': 100,
        },
        {
            'character': characters[2],
            'creator': creator2,
            'request_type': 'dance_video',
            'prompt': 'Miku dancing energetically, cat ears bouncing',
            'style': 'Kawaii Cute',
            'status': 'processing',
            'progress_percentage': 65,
        },
        {
            'character': characters[1],
            'creator': creator1,
            'request_type': 'talking_head',
            'prompt': 'Luna speaking mysteriously under moonlight',
            'style': 'Anime Realistic',
            'status': 'queued',
            'progress_percentage': 0,
        },
    ]
    
    for queue_data in queue_items_data:
        GenerationQueue.objects.get_or_create(
            character=queue_data['character'],
            creator=queue_data['creator'],
            request_type=queue_data['request_type'],
            defaults=queue_data
        )
    
    print(f"✅ Created {len(queue_items_data)} generation queue items")
    
    # =============================================================================
    # SYSTEM SETTINGS
    # =============================================================================
    
    print("\n⚙️ Creating System Settings...")
    
    # ComfyUI Server
    server, created = ComfyUIServer.objects.get_or_create(
        name='main-server',
        defaults={
            'url': 'http://localhost:8188',
            'is_online': True,
            'current_queue_size': 2,
            'max_queue_size': 10,
            'supports_video': True,
            'gpu_memory': '12GB',
            'description': 'Main ComfyUI server for character generation',
        }
    )
    
    # Video Settings
    video_settings_data = [
        {
            'name': 'High Quality Dance',
            'description': 'High quality dance video generation',
            'default_duration': 15.0,
            'default_fps': 24,
            'default_resolution': '1024x576',
            'default_motion_strength': 0.8,
        },
        {
            'name': 'Talking Head',
            'description': 'Character talking head video',
            'default_duration': 10.0,
            'default_fps': 30,
            'default_resolution': '1024x576',
            'default_motion_strength': 0.3,
        },
    ]
    
    for vs_data in video_settings_data:
        VideoSettings.objects.get_or_create(
            name=vs_data['name'],
            defaults=vs_data
        )
    
    print(f"✅ Created system settings and configurations")
    
    # =============================================================================
    # SUMMARY
    # =============================================================================
    
    print("\n" + "=" * 50)
    print("🎉 VGirl Platform Demo Data Created Successfully!")
    print("=" * 50)
    
    print(f"""
📊 PLATFORM STATISTICS:
├── 👤 Users: {User.objects.count()}
├── 🎨 Creator Profiles: {CreatorProfile.objects.count()}
├── 🌸 Characters: {Character.objects.count()}
├── 🖼️  Media Items: {CharacterImage.objects.count()}
├── 📦 Content Packs: {ContentPack.objects.count()}
├── 💰 Purchases: {Purchase.objects.count()}
├── ⭐ Reviews: {Review.objects.count()}
├── 💬 Chat Sessions: {ChatSession.objects.count()}
├── 📝 Chat Messages: {ChatMessage.objects.count()}
├── ⚙️  Generation Queue: {GenerationQueue.objects.count()}
└── 🎨 Generation Styles: {GenerationStyle.objects.count()}

🚀 NEXT STEPS:
1. Start Django server: python manage.py runserver
2. Access API documentation: http://localhost:8000/api/docs/
3. Test chat functionality: WebSocket at ws://localhost:8000/ws/chat/<session_id>/
4. Browse marketplace: GET /api/marketplace/
5. Create chat session: POST /api/chat/sessions/create/

💡 FEATURES DEMONSTRATED:
✅ Character Creation with AI Personalities
✅ Marketplace with Content Packs
✅ Purchase System with Reviews
✅ AI Chat System (WebSocket ready)
✅ Image & Video Generation Queue
✅ Creator Profiles & Analytics
✅ Multi-user Platform Architecture

The VGirl platform is ready for Next.js frontend integration! 🎨✨
    """)


if __name__ == '__main__':
    create_demo_data()
