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
