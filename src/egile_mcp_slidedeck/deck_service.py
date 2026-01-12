"""Deck management service for state tracking across slides."""

import os
import time
import uuid
import logging
from typing import Dict, List, Optional, Any
from io import BytesIO
from dotenv import load_dotenv

from egile_mcp_slidedeck.content_generator import ContentGenerator
from egile_mcp_slidedeck.image_handler import ImageHandler
from egile_mcp_slidedeck.pptx_generator import PPTXGenerator

load_dotenv()

logger = logging.getLogger(__name__)


class DeckService:
    """Service for managing deck state and slide operations."""
    
    def __init__(self):
        """Initialize the deck service."""
        self.content_generator = ContentGenerator()
        self.image_handler = ImageHandler()
        self.pptx_generator = PPTXGenerator()
        
        self._current_deck_id: Optional[str] = None
        self._decks: Dict[str, Dict[str, Any]] = {}
        
        self.dry_run = os.getenv("DRY_RUN_MODE", "false").lower() == "true"
        
        logger.info(f"DeckService initialized (dry_run={self.dry_run})")
    
    def start_new_deck(
        self,
        title: str,
        audience: str = "general",
        template: str = "corporate"
    ) -> dict:
        """
        Initialize a new deck.
        
        Args:
            title: Deck title
            audience: Target audience (ceo, cto, engineer, general)
            template: Template name (corporate, minimal, creative)
            
        Returns:
            dict with success status and deck_id
        """
        try:
            deck_id = str(uuid.uuid4())
            self._current_deck_id = deck_id
            
            self._decks[deck_id] = {
                "id": deck_id,
                "title": title,
                "audience": audience,
                "template": template,
                "slides": [],
                "created_at": time.time(),
                "updated_at": time.time()
            }
            
            logger.info(f"Started new deck: {deck_id} - '{title}' (audience: {audience})")
            
            return {
                "success": True,
                "deck_id": deck_id,
                "title": title,
                "audience": audience,
                "template": template
            }
            
        except Exception as e:
            logger.error(f"Error starting deck: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_slide_to_deck(
        self,
        deck_id: str,
        content: str,
        slide_type: str = "content",
        audience: Optional[str] = None,
        include_image: bool = False,
        image_prompt: Optional[str] = None,
        temperature: float = 0.7
    ) -> dict:
        """
        Add a slide to the deck.
        
        Args:
            deck_id: Target deck ID
            content: Content or topic for the slide
            slide_type: Type of slide (title, content, image, summary)
            audience: Override audience for this slide
            include_image: Whether to include an image
            image_prompt: Prompt for image generation or URL
            temperature: LLM temperature for content generation
            
        Returns:
            dict with success status and slide data
        """
        try:
            if deck_id not in self._decks:
                return {
                    "success": False,
                    "error": f"Deck {deck_id} not found"
                }
            
            deck = self._decks[deck_id]
            effective_audience = audience or deck["audience"]
            
            logger.info(
                f"Adding slide to deck {deck_id}: type={slide_type}, "
                f"audience={effective_audience}, include_image={include_image}"
            )
            
            # Generate content
            if self.dry_run:
                slide_content = {
                    "title": f"[DRY RUN] {content[:50]}",
                    "content": f"• {content}\n• Generated in dry run mode"
                }
            else:
                slide_content = self.content_generator.generate_slide_content(
                    content=content,
                    audience=effective_audience,
                    slide_type=slide_type,
                    temperature=temperature
                )
            
            # Handle image
            image_data = None
            image_source = None
            
            if include_image and image_prompt:
                if self.dry_run:
                    logger.info("[DRY RUN] Would generate/download image")
                    image_source = image_prompt
                else:
                    # Enhance prompt for presentations
                    enhanced_prompt = self.image_handler.enhance_prompt_for_presentation(
                        image_prompt,
                        effective_audience
                    )
                    
                    image_data = self.image_handler.get_image(
                        enhanced_prompt,
                        generate_if_prompt=True
                    )
                    
                    if image_data:
                        image_source = image_prompt
                        logger.info("Successfully generated/downloaded image")
                    else:
                        logger.warning("Failed to get image, proceeding without it")
            
            # Create slide record
            slide_record = {
                "type": slide_type,
                "title": slide_content["title"],
                "content": slide_content["content"],
                "audience": effective_audience,
                "has_image": image_data is not None,
                "image_source": image_source,
                "image_data": image_data,
                "created_at": time.time()
            }
            
            deck["slides"].append(slide_record)
            deck["updated_at"] = time.time()
            
            logger.info(f"Added slide {len(deck['slides'])} to deck {deck_id}")
            
            return {
                "success": True,
                "deck_id": deck_id,
                "slide_number": len(deck["slides"]),
                "title": slide_content["title"],
                "content": slide_content["content"],
                "type": slide_type,
                "audience": effective_audience,
                "has_image": image_data is not None,
                "image_source": image_source
            }
            
        except Exception as e:
            logger.error(f"Error adding slide to deck: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_deck_info(self, deck_id: str) -> dict:
        """Get deck information."""
        if deck_id not in self._decks:
            return {
                "success": False,
                "error": f"Deck {deck_id} not found"
            }
        
        deck = self._decks[deck_id]
        
        return {
            "success": True,
            "deck_id": deck_id,
            "title": deck["title"],
            "audience": deck["audience"],
            "template": deck["template"],
            "slide_count": len(deck["slides"]),
            "created_at": deck["created_at"],
            "updated_at": deck["updated_at"]
        }
    
    def export_deck(
        self,
        deck_id: str,
        filename: Optional[str] = None
    ) -> dict:
        """
        Export deck to PowerPoint file.
        
        Args:
            deck_id: Deck to export
            filename: Output filename (optional)
            
        Returns:
            dict with success status and file path
        """
        try:
            if deck_id not in self._decks:
                return {
                    "success": False,
                    "error": f"Deck {deck_id} not found"
                }
            
            deck = self._decks[deck_id]
            
            if not deck["slides"]:
                return {
                    "success": False,
                    "error": "Cannot export empty deck. Add slides first."
                }
            
            # Generate filename if not provided
            if not filename:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                safe_title = "".join(c for c in deck["title"] if c.isalnum() or c in (' ', '-', '_'))
                safe_title = safe_title.replace(' ', '_')[:50]
                filename = f"{safe_title}_{timestamp}.pptx"
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would export deck to {filename}")
                return {
                    "success": True,
                    "deck_id": deck_id,
                    "output_path": f"[DRY RUN] {filename}",
                    "slide_count": len(deck["slides"]),
                    "dry_run": True
                }
            
            # Create presentation
            prs = self.pptx_generator.create_presentation(
                title=deck["title"],
                slides=deck["slides"],
                template=deck["template"]
            )
            
            # Save to file
            output_path = self.pptx_generator.save_presentation(prs, filename)
            
            logger.info(f"Successfully exported deck {deck_id} to {output_path}")
            
            return {
                "success": True,
                "deck_id": deck_id,
                "output_path": output_path,
                "slide_count": len(deck["slides"]),
                "file_size": os.path.getsize(output_path) if os.path.exists(output_path) else 0
            }
            
        except Exception as e:
            logger.error(f"Error exporting deck: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_decks(self) -> dict:
        """List all active decks."""
        decks = []
        for deck_id, deck in self._decks.items():
            decks.append({
                "deck_id": deck_id,
                "title": deck["title"],
                "audience": deck["audience"],
                "slide_count": len(deck["slides"]),
                "created_at": deck["created_at"]
            })
        
        return {
            "success": True,
            "count": len(decks),
            "decks": decks,
            "current_deck_id": self._current_deck_id
        }
