"""
VGirl Platform - Character Consistency Enhancement System
========================================================
Ensures users get back their "girls" consistently and convincingly
"""

from django.db import models
from django.core.files.base import ContentFile
import numpy as np
import cv2
import face_recognition
from PIL import Image
import hashlib
import json

class CharacterConsistencyManager:
    """
    Manages character consistency across all generations
    """
    
    def __init__(self, character):
        self.character = character
        self.reference_embeddings = self.load_reference_embeddings()
        self.style_preferences = self.load_style_preferences()
    
    def ensure_consistency(self, generated_image_path):
        """
        Ensure generated image matches character consistency standards
        Returns: (is_consistent: bool, similarity_score: float, issues: list)
        """
        
        # Load generated image
        generated_image = face_recognition.load_image_file(generated_image_path)
        
        # Extract face embedding from generated image
        face_locations = face_recognition.face_locations(generated_image)
        if not face_locations:
            return False, 0.0, ["No face detected in generated image"]
        
        face_encodings = face_recognition.face_encodings(generated_image, face_locations)
        if not face_encodings:
            return False, 0.0, ["Could not extract face features"]
        
        generated_encoding = face_encodings[0]
        
        # Compare with reference encodings
        similarities = []
        for ref_encoding in self.reference_embeddings:
            similarity = 1 - face_recognition.face_distance([ref_encoding], generated_encoding)[0]
            similarities.append(similarity)
        
        if not similarities:
            return False, 0.0, ["No reference embeddings available"]
        
        avg_similarity = np.mean(similarities)
        max_similarity = np.max(similarities)
        
        # Check consistency thresholds
        is_consistent = True
        issues = []
        
        # Face similarity check
        if max_similarity < 0.6:
            is_consistent = False
            issues.append(f"Face similarity too low: {max_similarity:.2f}")
        
        # Additional quality checks
        quality_issues = self.check_image_quality(generated_image)
        if quality_issues:
            is_consistent = False
            issues.extend(quality_issues)
        
        # Color consistency check
        color_issues = self.check_color_consistency(generated_image)
        if color_issues:
            issues.extend(color_issues)
        
        return is_consistent, max_similarity, issues
    
    def check_image_quality(self, image):
        """Check technical image quality"""
        issues = []
        
        # Convert to PIL for analysis
        pil_image = Image.fromarray(image)
        width, height = pil_image.size
        
        # Resolution check
        if width < 512 or height < 512:
            issues.append(f"Resolution too low: {width}x{height}")
        
        # Blur detection
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blur_score < 100:
            issues.append(f"Image too blurry: score {blur_score:.1f}")
        
        # Brightness check
        brightness = np.mean(gray)
        if brightness < 50:
            issues.append("Image too dark")
        elif brightness > 200:
            issues.append("Image too bright")
        
        return issues
    
    def check_color_consistency(self, image):
        """Check if colors match character description"""
        issues = []
        
        # Extract dominant colors
        pil_image = Image.fromarray(image)
        # This would analyze hair color, eye color, etc.
        # Implementation depends on your color analysis library
        
        return issues
    
    def load_reference_embeddings(self):
        """Load stored face embeddings for this character"""
        embeddings = []
        
        # Get reference images
        reference_images = self.character.images.filter(
            image_type='reference',
            is_primary_reference=True
        )
        
        for img in reference_images:
            if hasattr(img, 'face_embedding') and img.face_embedding:
                # Load stored embedding
                embedding = np.frombuffer(img.face_embedding, dtype=np.float64)
                embeddings.append(embedding)
        
        return embeddings
    
    def save_face_embedding(self, image_path, character_image_obj):
        """Extract and save face embedding from image"""
        try:
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image)
            
            if face_locations:
                face_encodings = face_recognition.face_encodings(image, face_locations)
                if face_encodings:
                    embedding = face_encodings[0]
                    # Store as binary data
                    character_image_obj.face_embedding = embedding.tobytes()
                    character_image_obj.face_detected = True
                    character_image_obj.save()
                    return True
        except Exception as e:
            print(f"Error saving face embedding: {e}")
        
        return False
    
    def load_style_preferences(self):
        """Load user's style preferences for this character"""
        # This would load from a UserStylePreferences model
        return {
            'preferred_styles': ['anime', 'artistic'],
            'color_preferences': {
                'saturation': 'high',
                'contrast': 'medium'
            },
            'quality_threshold': 0.7
        }

# Enhanced Character Image model with consistency features
class EnhancedCharacterImage(models.Model):
    """Extended CharacterImage with consistency tracking"""
    
    character = models.ForeignKey('Character', on_delete=models.CASCADE, related_name='enhanced_images')
    image = models.ImageField(upload_to='characters/')
    
    # Consistency tracking
    face_embedding = models.BinaryField(null=True, blank=True)
    face_detected = models.BooleanField(default=False)
    similarity_score = models.FloatField(null=True, blank=True)
    quality_score = models.FloatField(null=True, blank=True)
    consistency_issues = models.JSONField(default=list)
    
    # Reference management
    is_primary_reference = models.BooleanField(default=False)
    reference_priority = models.IntegerField(default=0)
    
    # Generation metadata
    generation_prompt = models.TextField(blank=True)
    generation_settings = models.JSONField(default=dict)
    comfyui_workflow_id = models.CharField(max_length=100, blank=True)
    
    # Quality metrics
    user_rating = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 6)])
    automated_quality_score = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-reference_priority', '-created_at']

# Advanced generation queue with quality control
class QualityControlledGeneration(models.Model):
    """Generation queue with built-in quality control"""
    
    character = models.ForeignKey('Character', on_delete=models.CASCADE)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    
    # Generation parameters
    prompt = models.TextField()
    negative_prompt = models.TextField(blank=True)
    style = models.CharField(max_length=50, default='anime')
    resolution = models.CharField(max_length=20, default='768x768')
    quality_mode = models.CharField(max_length=20, default='high')
    
    # Consistency requirements
    min_similarity_score = models.FloatField(default=0.6)
    max_attempts = models.IntegerField(default=3)
    current_attempt = models.IntegerField(default=0)
    
    # Status tracking
    status = models.CharField(max_length=20, default='pending')
    generated_images = models.ManyToManyField(EnhancedCharacterImage, blank=True)
    best_image = models.ForeignKey(EnhancedCharacterImage, null=True, blank=True, 
                                  on_delete=models.SET_NULL, related_name='best_for_request')
    
    # Quality results
    consistency_passed = models.BooleanField(null=True)
    final_similarity_score = models.FloatField(null=True)
    quality_issues = models.JSONField(default=list)
    
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

def ensure_character_consistency_pipeline():
    """
    Complete pipeline for ensuring character consistency
    """
    
    CONSISTENCY_PIPELINE = """
    🔄 CHARACTER CONSISTENCY PIPELINE
    =================================
    
    1. REFERENCE IMAGE SETUP
       ├── Upload 3-5 high-quality reference images
       ├── Extract face embeddings from each reference
       ├── Store embeddings in database
       ├── Rank references by quality score
       └── Set primary reference image
    
    2. GENERATION WITH CONSISTENCY
       ├── Use IP-Adapter with primary reference
       ├── Apply character-specific prompt enhancements
       ├── Generate with optimal settings for consistency
       ├── Extract face embedding from result
       └── Compare similarity to reference embeddings
    
    3. QUALITY CONTROL LOOP
       ├── Check face similarity score (> 0.6 threshold)
       ├── Verify image quality metrics
       ├── Validate color consistency
       ├── If failed: retry with adjusted parameters
       └── If passed: save as successful generation
    
    4. CONTINUOUS IMPROVEMENT
       ├── Track user ratings for each generation
       ├── Update reference embeddings with best images
       ├── Learn user's style preferences
       ├── Optimize prompts based on successful generations
       └── Adjust quality thresholds per character
    
    5. FALLBACK STRATEGIES
       ├── If similarity too low: increase IP-Adapter strength
       ├── If quality poor: increase sampling steps
       ├── If colors wrong: adjust prompt emphasizing colors
       ├── If face distorted: use face restoration models
       └── If all fails: use face swap on best attempt
    """
    
    return CONSISTENCY_PIPELINE

# Implementation in your Celery tasks
def enhanced_generation_task(request_id):
    """
    Enhanced generation task with consistency checks
    """
    request = QualityControlledGeneration.objects.get(id=request_id)
    character = request.character
    
    # Initialize consistency manager
    consistency_manager = CharacterConsistencyManager(character)
    
    while request.current_attempt < request.max_attempts:
        request.current_attempt += 1
        
        # Generate image with enhanced workflow
        generated_image_path = generate_with_consistency(request, consistency_manager)
        
        if generated_image_path:
            # Check consistency
            is_consistent, similarity_score, issues = consistency_manager.ensure_consistency(
                generated_image_path
            )
            
            # Save result
            character_image = EnhancedCharacterImage.objects.create(
                character=character,
                image=generated_image_path,
                similarity_score=similarity_score,
                consistency_issues=issues,
                generation_prompt=request.prompt,
                generation_settings={
                    'style': request.style,
                    'resolution': request.resolution,
                    'attempt': request.current_attempt
                }
            )
            
            request.generated_images.add(character_image)
            
            if is_consistent and similarity_score >= request.min_similarity_score:
                # Success!
                request.status = 'completed'
                request.consistency_passed = True
                request.final_similarity_score = similarity_score
                request.best_image = character_image
                request.save()
                
                # Update reference embeddings if this is exceptionally good
                if similarity_score > 0.85:
                    consistency_manager.save_face_embedding(
                        generated_image_path, character_image
                    )
                
                return character_image
            
            elif request.current_attempt >= request.max_attempts:
                # Max attempts reached, use best available
                best_image = request.generated_images.order_by('-similarity_score').first()
                request.status = 'completed'
                request.consistency_passed = False
                request.best_image = best_image
                request.quality_issues = issues
                request.save()
                
                return best_image
        
        # Adjust parameters for next attempt
        adjust_generation_parameters(request, request.current_attempt)
    
    # If we get here, all attempts failed
    request.status = 'failed'
    request.save()
    return None

print("Character Consistency System Implementation Guide:")
print(ensure_character_consistency_pipeline())
print("\nKey Features:")
print("- Face embedding comparison for consistency")  
print("- Multi-attempt generation with quality control")
print("- Automated quality assessment")
print("- Continuous learning from user feedback")
print("- Fallback strategies for difficult cases")
print("- Reference image management system")
