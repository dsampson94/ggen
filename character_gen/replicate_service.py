"""
Replicate AI Image Generation Service
Handles character image generation using Replicate's Stable Diffusion API
"""
import os
import requests
import replicate
from django.conf import settings
from django.core.files.base import ContentFile
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)


class ReplicateService:
    """Service for generating AI images using Replicate API"""
    
    def __init__(self):
        self.api_token = os.getenv('REPLICATE_API_TOKEN')
        if self.api_token:
            self.client = replicate.Client(api_token=self.api_token)
        else:
            self.client = None
            logger.warning("REPLICATE_API_TOKEN not set. Image generation will not work.")
    
    def is_configured(self):
        """Check if Replicate is properly configured"""
        return self.client is not None
    
    def generate_character_image(self, prompt, negative_prompt=None, style="photorealistic"):
        """
        Generate an AI image for a character
        
        Args:
            prompt (str): Text description of the image to generate
            negative_prompt (str): Things to avoid in the image
            style (str): Art style (photorealistic, anime, cartoon, etc.)
        
        Returns:
            str: URL of the generated image
        """
        if not self.is_configured():
            raise ValueError("Replicate is not configured. Please set REPLICATE_API_TOKEN.")
        
        # Add style to prompt
        if style == "anime":
            prompt = f"{prompt}, anime style, high quality anime art"
        elif style == "photorealistic":
            prompt = f"{prompt}, photorealistic, high quality, 4k"
        elif style == "cartoon":
            prompt = f"{prompt}, cartoon style, vibrant colors"
        
        # Default negative prompt
        if not negative_prompt:
            negative_prompt = "ugly, distorted, low quality, blurry, deformed, bad anatomy"
        
        logger.info(f"Generating image with Replicate: {prompt}")
        
        try:
            # Using Stable Diffusion XL - Best quality
            output = self.client.run(
                "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
                input={
                    "prompt": prompt,
                    "negative_prompt": negative_prompt,
                    "width": 1024,
                    "height": 1024,
                    "num_outputs": 1,
                    "scheduler": "DPMSolverMultistep",
                    "num_inference_steps": 30,
                    "guidance_scale": 7.5,
                }
            )
            
            # Replicate returns a list of image URLs
            if output and len(output) > 0:
                image_url = output[0]
                logger.info(f"Image generated successfully: {image_url}")
                return image_url
            else:
                raise ValueError("No image was generated")
                
        except Exception as e:
            logger.error(f"Error generating image with Replicate: {str(e)}")
            raise
    
    def download_image(self, image_url):
        """
        Download an image from a URL
        
        Args:
            image_url (str): URL of the image to download
        
        Returns:
            ContentFile: Django file object
        """
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # Get filename from URL or generate one
            filename = os.path.basename(urlparse(image_url).path) or 'generated.png'
            
            # Create Django file object
            return ContentFile(response.content, name=filename)
            
        except Exception as e:
            logger.error(f"Error downloading image: {str(e)}")
            raise


# Global instance
replicate_service = ReplicateService()
