"""Image handling service for slide images (static, URLs, Stable Diffusion)."""

import os
import logging
import requests
from io import BytesIO
from PIL import Image
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ImageHandler:
    """Handle image generation and downloading for slides."""
    
    def __init__(self):
        """Initialize the image handler."""
        self._has_replicate = bool(os.getenv("REPLICATE_API_TOKEN"))
        self._has_stability = bool(os.getenv("STABILITY_API_KEY"))
        self.timeout = int(os.getenv("IMAGE_GENERATION_TIMEOUT", "60"))
        
        logger.info(
            f"Available image services: Replicate={self._has_replicate}, "
            f"Stability={self._has_stability}"
        )
    
    def get_image(
        self,
        image_source: str,
        generate_if_prompt: bool = True
    ) -> Optional[BytesIO]:
        """
        Get image from various sources.
        
        Args:
            image_source: File path, URL, or prompt for generation
            generate_if_prompt: If True and source is not URL/file, generate with AI
            
        Returns:
            BytesIO object containing image data, or None if failed
        """
        try:
            # Check if it's a URL
            if image_source.startswith(("http://", "https://")):
                logger.info(f"Downloading image from URL: {image_source}")
                return self.download_image(image_source)
            
            # Check if it's a local file
            if os.path.exists(image_source):
                logger.info(f"Loading image from file: {image_source}")
                return self.load_local_image(image_source)
            
            # Otherwise, treat as a prompt for generation
            if generate_if_prompt:
                logger.info(f"Generating image from prompt: {image_source}")
                return self.generate_image(image_source)
            
            logger.warning(f"Image source not found and generation disabled: {image_source}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting image: {e}")
            return None
    
    def download_image(self, url: str) -> Optional[BytesIO]:
        """Download image from URL with validation."""
        try:
            response = requests.get(url, timeout=self.timeout, stream=True)
            response.raise_for_status()
            
            # Validate it's actually an image
            image_stream = BytesIO(response.content)
            img = Image.open(image_stream)
            img.verify()  # Verify it's a valid image
            
            # Reset stream position
            image_stream.seek(0)
            
            # Reopen to get actual image (verify closes the file)
            image_stream = BytesIO(response.content)
            img = Image.open(image_stream)
            
            # Convert to RGB if necessary (PPTX works best with RGB)
            if img.mode not in ('RGB', 'RGBA'):
                img = img.convert('RGB')
            
            # Save to BytesIO
            output = BytesIO()
            img.save(output, format='PNG')
            output.seek(0)
            
            logger.info(f"Successfully downloaded image: {img.size}")
            return output
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to download image from {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Failed to process downloaded image: {e}")
            return None
    
    def load_local_image(self, file_path: str) -> Optional[BytesIO]:
        """Load image from local file."""
        try:
            img = Image.open(file_path)
            
            # Convert to RGB if necessary
            if img.mode not in ('RGB', 'RGBA'):
                img = img.convert('RGB')
            
            # Save to BytesIO
            output = BytesIO()
            img.save(output, format='PNG')
            output.seek(0)
            
            logger.info(f"Successfully loaded local image: {img.size}")
            return output
            
        except Exception as e:
            logger.error(f"Failed to load local image from {file_path}: {e}")
            return None
    
    def generate_image(self, prompt: str) -> Optional[BytesIO]:
        """
        Generate image using AI (Replicate or Stability AI).
        
        Args:
            prompt: Text description of desired image
            
        Returns:
            BytesIO containing generated image, or None if failed
        """
        # Try Replicate first (easier and faster)
        if self._has_replicate:
            try:
                return self._generate_with_replicate(prompt)
            except Exception as e:
                logger.warning(f"Replicate generation failed: {e}")
                if not self._has_stability:
                    raise
        
        # Try Stability AI
        if self._has_stability:
            try:
                return self._generate_with_stability(prompt)
            except Exception as e:
                logger.warning(f"Stability AI generation failed: {e}")
                raise
        
        logger.warning("No image generation API available")
        return None
    
    def _generate_with_replicate(self, prompt: str) -> Optional[BytesIO]:
        """Generate image using Replicate API."""
        try:
            import replicate
            
            # Use SDXL model for high-quality images
            output = replicate.run(
                "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
                input={
                    "prompt": prompt,
                    "width": 1024,
                    "height": 768,
                    "num_outputs": 1
                }
            )
            
            # Output is a list of URLs
            if output and len(output) > 0:
                image_url = output[0]
                logger.info(f"Generated image URL: {image_url}")
                return self.download_image(image_url)
            
            logger.error("Replicate returned no images")
            return None
            
        except ImportError:
            raise ImportError("replicate package not installed. Run: pip install replicate")
        except Exception as e:
            logger.error(f"Replicate generation error: {e}")
            raise
    
    def _generate_with_stability(self, prompt: str) -> Optional[BytesIO]:
        """Generate image using Stability AI API."""
        try:
            import base64
            
            api_key = os.getenv("STABILITY_API_KEY")
            url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            payload = {
                "text_prompts": [{"text": prompt}],
                "cfg_scale": 7,
                "height": 768,
                "width": 1024,
                "samples": 1,
                "steps": 30
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if "artifacts" in data and len(data["artifacts"]) > 0:
                image_data = data["artifacts"][0]["base64"]
                image_bytes = base64.b64decode(image_data)
                
                # Validate and convert
                image_stream = BytesIO(image_bytes)
                img = Image.open(image_stream)
                
                # Convert to RGB if necessary
                if img.mode not in ('RGB', 'RGBA'):
                    img = img.convert('RGB')
                
                output = BytesIO()
                img.save(output, format='PNG')
                output.seek(0)
                
                logger.info(f"Generated image with Stability AI: {img.size}")
                return output
            
            logger.error("Stability AI returned no images")
            return None
            
        except Exception as e:
            logger.error(f"Stability AI generation error: {e}")
            raise
    
    def enhance_prompt_for_presentation(self, prompt: str, audience: str = "general") -> str:
        """
        Enhance user prompt with presentation-specific guidance.
        
        Args:
            prompt: User's image prompt
            audience: Target audience
            
        Returns:
            Enhanced prompt optimized for presentations
        """
        style_guides = {
            "ceo": "professional, clean, corporate style, business photography",
            "cto": "modern technology, digital, architecture diagram style, technical illustration",
            "engineer": "technical diagram, code visualization, system architecture, detailed",
            "general": "professional, clean, modern, business-appropriate"
        }
        
        style = style_guides.get(audience, style_guides["general"])
        
        enhanced = f"{prompt}, {style}, high quality, suitable for professional presentation, "
        enhanced += "no text, no watermarks, 16:9 aspect ratio suitable"
        
        return enhanced
