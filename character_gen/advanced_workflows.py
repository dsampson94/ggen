"""
Advanced ComfyUI Workflows for Character Consistency
===================================================
High-quality, consistent character generation workflows
"""

import json
from typing import Dict, List, Optional

def get_advanced_character_workflow(
    character,
    prompt: str,
    negative_prompt: str = "",
    style: str = "anime",
    resolution: str = "768x768",
    consistency_mode: str = "high",
    reference_strength: float = 0.8
) -> Dict:
    """
    Advanced workflow with multiple consistency mechanisms
    """
    
    base_workflow = {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {
                "ckpt_name": get_model_for_style(style)
            }
        },
        
        # Reference Image Loader
        "2": {
            "class_type": "LoadImage",
            "inputs": {
                "image": get_character_reference_image(character.id)
            }
        },
        
        # Face Analysis Node
        "3": {
            "class_type": "FaceAnalysis",
            "inputs": {
                "image": ["2", 0],
                "provider": "CPU"
            }
        },
        
        # IP-Adapter for Face Consistency
        "4": {
            "class_type": "IPAdapterModelLoader",
            "inputs": {
                "ipadapter_file": "ip-adapter-faceid_sd15.bin"
            }
        },
        
        "5": {
            "class_type": "IPAdapterApply",
            "inputs": {
                "ipadapter": ["4", 0],
                "model": ["1", 0],
                "image": ["2", 0],
                "weight": reference_strength,
                "weight_type": "ease in-out",
                "combine_embeds": "average",
                "start_at": 0.0,
                "end_at": 1.0,
                "faceid_v2": True,
                "insightface": ["3", 0]
            }
        },
        
        # Enhanced Prompt with Character-Specific Details
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": build_enhanced_prompt(character, prompt, style),
                "clip": ["1", 1]
            }
        },
        
        # Advanced Negative Prompt
        "7": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": build_enhanced_negative_prompt(character, negative_prompt, style),
                "clip": ["1", 1]
            }
        },
        
        # ControlNet for Pose Consistency (if reference pose available)
        "8": {
            "class_type": "ControlNetLoader",
            "inputs": {
                "control_net_name": "control_sd15_openpose.pth"
            }
        },
        
        "9": {
            "class_type": "OpenposePreprocessor",
            "inputs": {
                "image": ["2", 0],
                "detect_hand": "enable",
                "detect_body": "enable",
                "detect_face": "enable"
            }
        },
        
        "10": {
            "class_type": "ControlNetApply",
            "inputs": {
                "conditioning": ["6", 0],
                "control_net": ["8", 0],
                "image": ["9", 0],
                "strength": 0.6
            }
        },
        
        # High-Quality Sampler Configuration
        "11": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["5", 0],  # Model with IP-Adapter applied
                "positive": ["10", 0],  # ControlNet applied conditioning
                "negative": ["7", 0],
                "latent_image": get_empty_latent(resolution),
                "seed": get_character_seed(character.id),
                "steps": get_steps_for_quality(consistency_mode),
                "cfg": get_cfg_for_style(style),
                "sampler_name": "dpmpp_2m_sde_gpu",
                "scheduler": "karras",
                "denoise": 1.0
            }
        },
        
        # VAE Decode
        "12": {
            "class_type": "VAEDecode",
            "inputs": {
                "samples": ["11", 0],
                "vae": ["1", 2]
            }
        },
        
        # Quality Enhancement Pipeline
        "13": {
            "class_type": "UltimateSDUpscale",
            "inputs": {
                "image": ["12", 0],
                "model": ["1", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "vae": ["1", 2],
                "upscale_by": 2.0,
                "seed": get_character_seed(character.id),
                "steps": 20,
                "cfg": 8.0,
                "sampler_name": "dpmpp_2m_sde_gpu",
                "scheduler": "karras",
                "denoise": 0.4,
                "upscale_model": "RealESRGAN_x4plus_anime_6B.pth",
                "mode_type": "Linear",
                "tile_width": 512,
                "tile_height": 512,
                "mask_blur": 8,
                "tile_padding": 32
            }
        },
        
        # Face Restoration
        "14": {
            "class_type": "FaceRestore",
            "inputs": {
                "image": ["13", 0],
                "facedetection": "retinaface_resnet50",
                "model": "codeformer-v0.1.0.pth",
                "codeformer_fidelity": 0.7
            }
        },
        
        # Final Quality Check
        "15": {
            "class_type": "QualityAssessment",
            "inputs": {
                "image": ["14", 0],
                "reference_image": ["2", 0],
                "character_id": str(character.id),
                "min_face_similarity": 0.75,
                "min_quality_score": 0.6
            }
        },
        
        # Save Image
        "16": {
            "class_type": "SaveImage",
            "inputs": {
                "images": ["14", 0],
                "filename_prefix": f"character_{character.id}_"
            }
        }
    }
    
    return base_workflow

def build_enhanced_prompt(character, user_prompt: str, style: str) -> str:
    """Build character-specific enhanced prompt"""
    
    # Character-specific details
    character_traits = {
        'hair_color': character.hair_color,
        'eye_color': character.eye_color,
        'age': f"{character.age} years old",
        'personality': character.personality_type
    }
    
    # Style-specific quality tokens
    style_tokens = {
        'anime': "masterpiece, best quality, extremely detailed, beautiful anime girl, perfect face, detailed eyes, smooth skin",
        'realistic': "photorealistic, professional photography, perfect lighting, detailed skin texture, beautiful woman",
        'artistic': "digital art, concept art, highly detailed, beautiful illustration, perfect anatomy"
    }
    
    # Personality-based appearance modifiers
    personality_modifiers = {
        'shy': "gentle expression, soft eyes, innocent look, delicate features",
        'flirty': "seductive gaze, confident smile, alluring pose, charming expression",
        'mysterious': "enigmatic expression, intense eyes, elegant pose, sophisticated look",
        'bubbly': "bright smile, cheerful expression, energetic pose, sparkling eyes",
        'intellectual': "thoughtful expression, intelligent gaze, composed pose, elegant features",
        'caring': "warm smile, kind eyes, nurturing expression, gentle pose",
        'adventurous': "confident expression, determined look, dynamic pose, bright eyes",
        'sassy': "confident smirk, playful expression, bold pose, striking features"
    }
    
    # Build enhanced prompt
    enhanced_prompt = f"""
    {style_tokens.get(style, '')},
    {user_prompt},
    {character.hair_color} hair, {character.eye_color} eyes,
    {character_traits['age']},
    {personality_modifiers.get(character.personality_type, '')},
    perfect proportions, detailed facial features, high resolution,
    consistent character design, professional quality
    """
    
    return enhanced_prompt.strip()

def build_enhanced_negative_prompt(character, user_negative: str, style: str) -> str:
    """Build comprehensive negative prompt"""
    
    base_negative = """
    low quality, worst quality, normal quality, lowres, bad anatomy, bad hands, 
    bad proportions, blurry, cropped, deformed, disconnected limbs, out of frame, 
    out of focus, dehydrated, disfigured, duplicate, error, extra arms, extra fingers, 
    extra hands, extra legs, fused fingers, gross proportions, long neck, 
    malformed limbs, missing arms, missing fingers, missing hands, missing legs, 
    mutation, mutated, mutated hands, poorly drawn hands, poorly drawn face, 
    signature, text, too many fingers, watermark, username
    """
    
    # Style-specific negatives
    style_negatives = {
        'anime': "3d, realistic, western cartoon, ugly face, masculine features",
        'realistic': "anime, cartoon, drawing, painting, sketch, 3d render",
        'artistic': "photograph, realistic, 3d, low effort, sketch"
    }
    
    # Character consistency negatives
    consistency_negatives = f"""
    different hair color, different eye color, different face, different person,
    inconsistent character, wrong age, masculine features, different art style
    """
    
    # Combine all negatives
    full_negative = f"""
    {base_negative},
    {style_negatives.get(style, '')},
    {consistency_negatives},
    {user_negative}
    """
    
    return full_negative.strip()

def get_character_reference_image(character_id: str) -> str:
    """Get the best reference image for character consistency"""
    # This would query your database for the highest-rated reference image
    # For now, return a placeholder path
    return f"reference_images/character_{character_id}_best.png"

def get_character_seed(character_id: str) -> int:
    """Get consistent seed for character (optional for variety)"""
    # Use character ID hash for consistent but unique seed
    import hashlib
    return int(hashlib.md5(character_id.encode()).hexdigest()[:8], 16)

def get_model_for_style(style: str) -> str:
    """Get the best model for each style"""
    models = {
        'anime': "animagineXLV3_v30.safetensors",
        'realistic': "realvisxlV40.safetensors", 
        'artistic': "sdXL_v10VAEFix.safetensors",
        'cyberpunk': "cyberrealistic_v33.safetensors"
    }
    return models.get(style, models['anime'])

def get_steps_for_quality(consistency_mode: str) -> int:
    """Get sampling steps based on quality mode"""
    steps_map = {
        'draft': 20,
        'normal': 30,
        'high': 50,
        'ultra': 80
    }
    return steps_map.get(consistency_mode, 30)

def get_cfg_for_style(style: str) -> float:
    """Get optimal CFG scale for style"""
    cfg_map = {
        'anime': 7.0,
        'realistic': 5.0,
        'artistic': 8.0
    }
    return cfg_map.get(style, 7.0)

def get_empty_latent(resolution: str) -> Dict:
    """Generate empty latent based on resolution"""
    width, height = map(int, resolution.split('x'))
    return {
        "class_type": "EmptyLatentImage",
        "inputs": {
            "width": width,
            "height": height,
            "batch_size": 1
        }
    }

# Advanced face swap workflow for maximum consistency
def get_face_swap_workflow(character, target_image, reference_image, strength: float = 0.9) -> Dict:
    """Ultra-consistent face swap workflow"""
    
    return {
        "1": {
            "class_type": "LoadImage",
            "inputs": {
                "image": reference_image
            }
        },
        
        "2": {
            "class_type": "LoadImage", 
            "inputs": {
                "image": target_image
            }
        },
        
        # Multiple face analysis methods for robustness
        "3": {
            "class_type": "FaceAnalysis",
            "inputs": {
                "image": ["1", 0],
                "provider": "CUDA"
            }
        },
        
        "4": {
            "class_type": "FaceSwap",
            "inputs": {
                "source_image": ["1", 0],
                "target_image": ["2", 0],
                "source_faces_index": [0],
                "face_model": "inswapper_128.onnx",
                "face_restore_model": "codeformer-v0.1.0.pth",
                "face_restore_visibility": 1.0,
                "codeformer_weight": 0.8,
                "detect_gender_source": "no",
                "detect_gender_input": "no",
                "input_faces_index": [0],
                "console_log_level": 1
            }
        },
        
        # Quality enhancement
        "5": {
            "class_type": "FaceRestore",
            "inputs": {
                "image": ["4", 0],
                "model": "GFPGAN-v1.4.pth",
                "fidelity": 0.7
            }
        },
        
        "6": {
            "class_type": "SaveImage",
            "inputs": {
                "images": ["5", 0],
                "filename_prefix": f"faceswap_{character.id}_"
            }
        }
    }

print("Advanced ComfyUI workflows created for maximum character consistency!")
print("Features included:")
print("- IP-Adapter face consistency")
print("- ControlNet pose matching") 
print("- Multi-stage quality enhancement")
print("- Character-specific prompting")
print("- Automatic quality assessment")
print("- Face restoration pipeline")
