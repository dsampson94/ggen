"""
ComfyUI workflow templates for character generation
"""

def get_character_generation_workflow(character, prompt, negative_prompt="", style="photorealistic", resolution="1024x1024"):
    """Generate a basic character generation workflow for ComfyUI"""
    
    width, height = resolution.split('x')
    width, height = int(width), int(height)
    
    # Build character description from model
    character_prompt = build_character_prompt(character, prompt, style)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": get_checkpoint_for_style(style)
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "text": character_prompt,
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "3": {
            "inputs": {
                "text": build_negative_prompt(negative_prompt, style),
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "4": {
            "inputs": {
                "width": width,
                "height": height,
                "batch_size": 1
            },
            "class_type": "EmptyLatentImage"
        },
        "5": {
            "inputs": {
                "seed": -1,  # Random seed
                "steps": get_steps_for_style(style),
                "cfg": get_cfg_for_style(style),
                "sampler_name": get_sampler_for_style(style),
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0]
            },
            "class_type": "KSampler"
        },
        "6": {
            "inputs": {
                "samples": ["5", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "7": {
            "inputs": {
                "filename_prefix": f"character_{character.name}",
                "images": ["6", 0]
            },
            "class_type": "SaveImage"
        }
    }
    
    return workflow


def get_face_swap_workflow(character, reference_image, target_prompt, style="photorealistic"):
    """Generate a face swap workflow for ComfyUI"""
    
    character_prompt = build_character_prompt(character, target_prompt, style)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": get_checkpoint_for_style(style)
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "image": reference_image.image.url,
                "upload": "image"
            },
            "class_type": "LoadImage"
        },
        "3": {
            "inputs": {
                "text": character_prompt,
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "4": {
            "inputs": {
                "text": build_negative_prompt("", style),
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "5": {
            "inputs": {
                "pixels": ["2", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEEncode"
        },
        "6": {
            "inputs": {
                "seed": -1,
                "steps": get_steps_for_style(style),
                "cfg": get_cfg_for_style(style),
                "sampler_name": get_sampler_for_style(style),
                "scheduler": "karras",
                "denoise": 0.7,  # Partial denoise for face swap
                "model": ["1", 0],
                "positive": ["3", 0],
                "negative": ["4", 0],
                "latent_image": ["5", 0]
            },
            "class_type": "KSampler"
        },
        "7": {
            "inputs": {
                "samples": ["6", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "8": {
            "inputs": {
                "filename_prefix": f"faceswap_{character.name}",
                "images": ["7", 0]
            },
            "class_type": "SaveImage"
        }
    }
    
    return workflow


def get_video_generation_workflow(character, prompt, style="photorealistic", resolution="1024x576", duration=3.0, fps=24, motion_strength=0.7):
    """Generate a character video generation workflow for ComfyUI with Stable Video Diffusion"""
    
    width, height = resolution.split('x')
    width, height = int(width), int(height)
    
    # Build character description
    character_prompt = build_character_prompt(character, prompt, style)
    
    # Calculate number of frames
    num_frames = int(duration * fps)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": "svd.safetensors"  # Stable Video Diffusion model
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "text": character_prompt,
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "3": {
            "inputs": {
                "text": build_negative_prompt("", style) + ", static, still image, no movement",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "4": {
            "inputs": {
                "width": width,
                "height": height,
                "batch_size": 1
            },
            "class_type": "EmptyLatentImage"
        },
        "5": {
            "inputs": {
                "seed": -1,
                "steps": 25,
                "cfg": 7.0,
                "sampler_name": "euler",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0]
            },
            "class_type": "KSampler"
        },
        "6": {
            "inputs": {
                "samples": ["5", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "7": {
            "inputs": {
                "images": ["6", 0],
                "num_frames": num_frames,
                "motion_bucket_id": int(motion_strength * 255),
                "fps": fps,
                "augmentation_level": 0.0
            },
            "class_type": "SVD_img2vid_Conditioning"
        },
        "8": {
            "inputs": {
                "seed": -1,
                "steps": 20,
                "cfg": 2.5,
                "sampler_name": "euler",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["7", 0],
                "negative": ["7", 1],
                "latent_image": ["7", 2]
            },
            "class_type": "KSampler"
        },
        "9": {
            "inputs": {
                "samples": ["8", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "10": {
            "inputs": {
                "filename_prefix": f"video_{character.name}",
                "fps": fps,
                "quality": 95,
                "method": "h264",
                "images": ["9", 0]
            },
            "class_type": "VHS_VideoCombine"
        }
    }
    
    return workflow


def get_image_to_video_workflow(character, source_image, prompt, duration=3.0, fps=24, motion_strength=0.7):
    """Generate image-to-video workflow using Stable Video Diffusion"""
    
    # Calculate number of frames
    num_frames = int(duration * fps)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": "svd_xt.safetensors"  # Stable Video Diffusion XT model
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "image": source_image.file_url,
                "upload": "image"
            },
            "class_type": "LoadImage"
        },
        "3": {
            "inputs": {
                "text": f"{prompt}, smooth motion, natural movement",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "4": {
            "inputs": {
                "text": "static, still, no movement, blurry, low quality",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "5": {
            "inputs": {
                "images": ["2", 0],
                "num_frames": num_frames,
                "motion_bucket_id": int(motion_strength * 255),
                "fps": fps,
                "augmentation_level": 0.0
            },
            "class_type": "SVD_img2vid_Conditioning"
        },
        "6": {
            "inputs": {
                "seed": -1,
                "steps": 20,
                "cfg": 2.5,
                "sampler_name": "euler",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["5", 0],
                "negative": ["5", 1],
                "latent_image": ["5", 2]
            },
            "class_type": "KSampler"
        },
        "7": {
            "inputs": {
                "samples": ["6", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "8": {
            "inputs": {
                "filename_prefix": f"img2vid_{character.name}",
                "fps": fps,
                "quality": 95,
                "method": "h264",
                "images": ["7", 0]
            },
            "class_type": "VHS_VideoCombine"
        }
    }
    
    return workflow


def get_dance_video_workflow(character, dance_prompt, duration=10.0, fps=24):
    """Generate a dance video workflow with pose control"""
    
    width, height = 1024, 576
    num_frames = int(duration * fps)
    
    character_prompt = build_character_prompt(character, dance_prompt, character.preferred_style)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": get_checkpoint_for_style(character.preferred_style)
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "text": f"{character_prompt}, dancing, fluid movements, choreography, dynamic poses",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "3": {
            "inputs": {
                "text": build_negative_prompt("", character.preferred_style) + ", static, still, rigid, awkward",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "4": {
            "inputs": {
                "dance_style": dance_prompt,
                "num_frames": num_frames,
                "fps": fps,
                "seed": -1
            },
            "class_type": "DancePoseSequence"  # Custom node for dance poses
        },
        "5": {
            "inputs": {
                "width": width,
                "height": height,
                "batch_size": num_frames
            },
            "class_type": "EmptyLatentImage"
        },
        "6": {
            "inputs": {
                "seed": -1,
                "steps": 20,
                "cfg": 7.0,
                "sampler_name": "DPM++ 2M Karras",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["5", 0],
                "control_net": ["4", 0]
            },
            "class_type": "ControlNetApply"
        },
        "7": {
            "inputs": {
                "samples": ["6", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "8": {
            "inputs": {
                "filename_prefix": f"dance_{character.name}",
                "fps": fps,
                "quality": 95,
                "method": "h264",
                "images": ["7", 0]
            },
            "class_type": "VHS_VideoCombine"
        }
    }
    
    return workflow


def get_talking_head_workflow(character, source_image, text_to_speak, voice_style="natural"):
    """Generate a talking head video workflow with lip sync"""
    
    # Estimate duration based on text length
    words = text_to_speak.split()
    duration = len(words) * 0.5  # Rough estimate: 0.5 seconds per word
    fps = 30  # Higher FPS for smooth lip sync
    num_frames = int(duration * fps)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": "realisticVisionV60B1_v51VAE.safetensors"
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "image": source_image.file_url if source_image else "",
                "upload": "image"
            },
            "class_type": "LoadImage"
        },
        "3": {
            "inputs": {
                "text": text_to_speak,
                "voice_style": voice_style,
                "speed": 1.0
            },
            "class_type": "TextToSpeech"  # Custom node for TTS
        },
        "4": {
            "inputs": {
                "audio": ["3", 0],
                "num_frames": num_frames,
                "fps": fps
            },
            "class_type": "AudioToLipSync"  # Custom node for lip sync
        },
        "5": {
            "inputs": {
                "text": f"talking, speaking, {voice_style} expression, natural facial movements",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "6": {
            "inputs": {
                "text": "closed mouth, silent, static face, unnatural",
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "7": {
            "inputs": {
                "image": ["2", 0],
                "lip_sync_data": ["4", 0],
                "num_frames": num_frames
            },
            "class_type": "ApplyLipSync"  # Custom node to apply lip sync
        },
        "8": {
            "inputs": {
                "pixels": ["7", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEEncode"
        },
        "9": {
            "inputs": {
                "seed": -1,
                "steps": 15,
                "cfg": 5.0,
                "sampler_name": "DPM++ 2M Karras",
                "scheduler": "karras",
                "denoise": 0.3,  # Low denoise to preserve face
                "model": ["1", 0],
                "positive": ["5", 0],
                "negative": ["6", 0],
                "latent_image": ["8", 0]
            },
            "class_type": "KSampler"
        },
        "10": {
            "inputs": {
                "samples": ["9", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "11": {
            "inputs": {
                "filename_prefix": f"talking_{character.name}",
                "fps": fps,
                "quality": 95,
                "method": "h264",
                "audio": ["3", 0],
                "images": ["10", 0]
            },
            "class_type": "VHS_VideoCombine"
        }
    }
    
    return workflow


def get_inpainting_workflow(character, base_image, mask_image, prompt, style="photorealistic"):
    """Generate an inpainting workflow for ComfyUI"""
    
    character_prompt = build_character_prompt(character, prompt, style)
    
    workflow = {
        "1": {
            "inputs": {
                "ckpt_name": get_checkpoint_for_style(style)
            },
            "class_type": "CheckpointLoaderSimple"
        },
        "2": {
            "inputs": {
                "image": base_image.image.url,
                "upload": "image"
            },
            "class_type": "LoadImage"
        },
        "3": {
            "inputs": {
                "image": mask_image.image.url,
                "upload": "mask"
            },
            "class_type": "LoadImageMask"
        },
        "4": {
            "inputs": {
                "text": character_prompt,
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "5": {
            "inputs": {
                "text": build_negative_prompt("", style),
                "clip": ["1", 1]
            },
            "class_type": "CLIPTextEncode"
        },
        "6": {
            "inputs": {
                "pixels": ["2", 0],
                "mask": ["3", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEEncodeForInpaint"
        },
        "7": {
            "inputs": {
                "seed": -1,
                "steps": get_steps_for_style(style),
                "cfg": get_cfg_for_style(style),
                "sampler_name": get_sampler_for_style(style),
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["4", 0],
                "negative": ["5", 0],
                "latent_image": ["6", 0]
            },
            "class_type": "KSampler"
        },
        "8": {
            "inputs": {
                "samples": ["7", 0],
                "vae": ["1", 2]
            },
            "class_type": "VAEDecode"
        },
        "9": {
            "inputs": {
                "filename_prefix": f"inpaint_{character.name}",
                "images": ["8", 0]
            },
            "class_type": "SaveImage"
        }
    }
    
    return workflow


def build_character_prompt(character, scene_prompt, style):
    """Build a comprehensive prompt for the character"""
    prompt_parts = []
    
    # Style prefix
    if style == "photorealistic":
        prompt_parts.append("professional photography, highly detailed, 8k resolution")
    elif style == "anime":
        prompt_parts.append("anime style, detailed anime art, high quality")
    elif style == "artistic":
        prompt_parts.append("artistic portrait, painterly style, masterpiece")
    
    # Character description
    character_desc = []
    if character.age:
        character_desc.append(f"{character.age} year old")
    
    character_desc.append("woman" if not character.description else character.description)
    
    if character.hair_color:
        character_desc.append(f"{character.hair_color} hair")
    if character.eye_color:
        character_desc.append(f"{character.eye_color} eyes")
    if character.body_type:
        character_desc.append(character.body_type)
    
    prompt_parts.append(", ".join(character_desc))
    
    # Scene/action prompt
    if scene_prompt:
        prompt_parts.append(scene_prompt)
    
    # Clothing style
    if character.clothing_style:
        prompt_parts.append(f"wearing {character.clothing_style}")
    
    # Quality tags
    if style == "photorealistic":
        prompt_parts.append("realistic skin texture, natural lighting, sharp focus")
    elif style == "anime":
        prompt_parts.append("clean lineart, vibrant colors, detailed shading")
    
    return ", ".join(prompt_parts)


def build_negative_prompt(user_negative, style):
    """Build negative prompt based on style"""
    negative_parts = []
    
    # Common negatives
    negative_parts.extend([
        "blurry", "low quality", "pixelated", "distorted", "deformed",
        "bad anatomy", "extra limbs", "missing limbs", "bad hands",
        "watermark", "signature", "text"
    ])
    
    # Style-specific negatives
    if style == "photorealistic":
        negative_parts.extend([
            "cartoon", "anime", "drawing", "painting", "fake", "artificial",
            "plastic skin", "oversaturated"
        ])
    elif style == "anime":
        negative_parts.extend([
            "realistic", "photograph", "3d render", "western cartoon"
        ])
    
    # User provided negatives
    if user_negative:
        negative_parts.append(user_negative)
    
    return ", ".join(negative_parts)


def get_checkpoint_for_style(style):
    """Get the appropriate checkpoint for the style"""
    checkpoints = {
        "photorealistic": "realisticVisionV60B1_v51VAE.safetensors",
        "anime": "animePastelDream_softBakedVAE.safetensors", 
        "artistic": "dreamshaper_8.safetensors",
        "semi_realistic": "epicrealism_naturalSinRC1VAE.safetensors"
    }
    return checkpoints.get(style, checkpoints["photorealistic"])


def get_steps_for_style(style):
    """Get recommended steps for style"""
    steps = {
        "photorealistic": 50,
        "anime": 30,
        "artistic": 40,
        "semi_realistic": 35
    }
    return steps.get(style, 50)


def get_cfg_for_style(style):
    """Get recommended CFG scale for style"""
    cfg = {
        "photorealistic": 7.0,
        "anime": 8.0,
        "artistic": 6.5,
        "semi_realistic": 7.5
    }
    return cfg.get(style, 7.0)


def get_sampler_for_style(style):
    """Get recommended sampler for style"""
    samplers = {
        "photorealistic": "DPM++ 2M Karras",
        "anime": "DPM++ SDE Karras",
        "artistic": "Euler a",
        "semi_realistic": "DPM++ 2M Karras"
    }
    return samplers.get(style, "DPM++ 2M Karras")
