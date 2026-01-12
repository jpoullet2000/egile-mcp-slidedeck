"""PowerPoint generation service using python-pptx."""

import os
import logging
from typing import Optional, List, Dict, Any
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class PPTXGenerator:
    """Generate PowerPoint presentations from slide data."""
    
    # Slide dimensions (standard 16:9)
    SLIDE_WIDTH = Inches(10)
    SLIDE_HEIGHT = Inches(5.625)
    
    # Common positions and sizes
    TITLE_TOP = Inches(0.5)
    TITLE_HEIGHT = Inches(1.0)
    CONTENT_TOP = Inches(1.7)
    CONTENT_HEIGHT = Inches(3.5)
    
    # Margins
    MARGIN_LEFT = Inches(0.5)
    MARGIN_RIGHT = Inches(0.5)
    CONTENT_WIDTH = SLIDE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT
    
    # Image positions
    IMAGE_POSITIONS = {
        "full": {"left": 0, "top": 0, "width": 10, "height": 5.625},
        "right_half": {"left": 5.2, "top": 1.7, "width": 4.3, "height": 3.5},
        "center": {"left": 2.5, "top": 2.0, "width": 5.0, "height": 3.0},
        "top_banner": {"left": 0, "top": 0, "width": 10, "height": 2.0},
    }
    
    def __init__(self):
        """Initialize the PPTX generator."""
        self.output_dir = os.getenv("OUTPUT_DIR", "./presentations")
        os.makedirs(self.output_dir, exist_ok=True)
        logger.info(f"PPTXGenerator initialized with output_dir: {os.path.abspath(self.output_dir)}")
    
    def create_presentation(
        self,
        title: str,
        slides: List[Dict[str, Any]],
        template: str = "corporate"
    ) -> Presentation:
        """
        Create a PowerPoint presentation from slide data.
        
        Args:
            title: Presentation title
            slides: List of slide dictionaries
            template: Template name (corporate, minimal, creative)
            
        Returns:
            Presentation object
        """
        prs = Presentation()
        prs.slide_width = self.SLIDE_WIDTH
        prs.slide_height = self.SLIDE_HEIGHT
        
        logger.info(f"Creating presentation '{title}' with {len(slides)} slides")
        
        for idx, slide_data in enumerate(slides):
            self._add_slide(prs, slide_data, idx, template)
        
        return prs
    
    def _add_slide(
        self,
        prs: Presentation,
        slide_data: Dict[str, Any],
        index: int,
        template: str
    ) -> None:
        """Add a single slide to the presentation."""
        slide_type = slide_data.get("type", "content")
        slide_title = slide_data.get("title", f"Slide {index + 1}")
        content = slide_data.get("content", "")
        image_data = slide_data.get("image_data")
        
        logger.info(f"Adding slide {index + 1}: {slide_title} (type: {slide_type})")
        
        if slide_type == "title":
            self._add_title_slide(prs, slide_title, content, template)
        elif slide_type == "image" and image_data:
            self._add_image_slide(prs, slide_title, content, image_data, template)
        else:
            self._add_content_slide(prs, slide_title, content, image_data, template)
    
    def _add_title_slide(
        self,
        prs: Presentation,
        title: str,
        subtitle: str,
        template: str
    ) -> None:
        """Add a title slide."""
        slide_layout = prs.slide_layouts[0]  # Title slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        # Set title
        title_shape = slide.shapes.title
        title_shape.text = title
        
        # Format title
        title_frame = title_shape.text_frame
        title_frame.paragraphs[0].font.size = Pt(44)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
        
        # Set subtitle if available
        if len(slide.placeholders) > 1:
            subtitle_shape = slide.placeholders[1]
            subtitle_shape.text = subtitle.replace("• ", "").replace("\n• ", "\n")
            
            # Format subtitle
            subtitle_frame = subtitle_shape.text_frame
            for paragraph in subtitle_frame.paragraphs:
                paragraph.font.size = Pt(24)
                paragraph.font.color.rgb = RGBColor(89, 89, 89)  # Gray
    
    def _add_content_slide(
        self,
        prs: Presentation,
        title: str,
        content: str,
        image_data: Optional[BytesIO],
        template: str
    ) -> None:
        """Add a content slide with optional image."""
        if image_data:
            # Use blank layout for custom positioning
            slide_layout = prs.slide_layouts[6]  # Blank layout
            slide = prs.slides.add_slide(slide_layout)
            
            # Add title manually
            title_shape = slide.shapes.add_textbox(
                self.MARGIN_LEFT,
                self.TITLE_TOP,
                self.CONTENT_WIDTH,
                self.TITLE_HEIGHT
            )
            title_frame = title_shape.text_frame
            title_frame.text = title
            title_frame.paragraphs[0].font.size = Pt(32)
            title_frame.paragraphs[0].font.bold = True
            title_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
            
            # Add content on left half
            content_width = Inches(4.5)
            content_shape = slide.shapes.add_textbox(
                self.MARGIN_LEFT,
                self.CONTENT_TOP,
                content_width,
                self.CONTENT_HEIGHT
            )
            self._format_content(content_shape, content)
            
            # Add image on right half
            img_pos = self.IMAGE_POSITIONS["right_half"]
            try:
                slide.shapes.add_picture(
                    image_data,
                    Inches(img_pos["left"]),
                    Inches(img_pos["top"]),
                    width=Inches(img_pos["width"]),
                    height=Inches(img_pos["height"])
                )
            except Exception as e:
                logger.error(f"Failed to add image to slide: {e}")
        else:
            # Standard content layout
            slide_layout = prs.slide_layouts[1]  # Title and content layout
            slide = prs.slides.add_slide(slide_layout)
            
            # Set title
            title_shape = slide.shapes.title
            title_shape.text = title
            title_shape.text_frame.paragraphs[0].font.size = Pt(32)
            title_shape.text_frame.paragraphs[0].font.bold = True
            title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
            
            # Set content
            if len(slide.placeholders) > 1:
                content_shape = slide.placeholders[1]
                self._format_content(content_shape, content)
    
    def _add_image_slide(
        self,
        prs: Presentation,
        title: str,
        content: str,
        image_data: BytesIO,
        template: str
    ) -> None:
        """Add an image-focused slide."""
        slide_layout = prs.slide_layouts[6]  # Blank layout
        slide = prs.slides.add_slide(slide_layout)
        
        # Add title
        title_shape = slide.shapes.add_textbox(
            self.MARGIN_LEFT,
            self.TITLE_TOP,
            self.CONTENT_WIDTH,
            Inches(0.7)
        )
        title_frame = title_shape.text_frame
        title_frame.text = title
        title_frame.paragraphs[0].font.size = Pt(28)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
        
        # Add large centered image
        img_pos = self.IMAGE_POSITIONS["center"]
        try:
            slide.shapes.add_picture(
                image_data,
                Inches(img_pos["left"]),
                Inches(img_pos["top"]),
                width=Inches(img_pos["width"])
            )
        except Exception as e:
            logger.error(f"Failed to add image to slide: {e}")
        
        # Add caption/content if provided
        if content:
            caption_shape = slide.shapes.add_textbox(
                self.MARGIN_LEFT,
                Inches(5.0),
                self.CONTENT_WIDTH,
                Inches(0.5)
            )
            caption_frame = caption_shape.text_frame
            caption_frame.text = content.replace("• ", "").replace("\n", " | ")
            caption_frame.paragraphs[0].font.size = Pt(14)
            caption_frame.paragraphs[0].font.color.rgb = RGBColor(89, 89, 89)
            caption_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    def _format_content(self, shape, content: str) -> None:
        """Format content text with bullet points."""
        text_frame = shape.text_frame
        text_frame.clear()
        text_frame.word_wrap = True
        
        # Split content into lines
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        
        for idx, line in enumerate(lines):
            # Remove bullet characters if present
            clean_line = line.lstrip("•-* ").strip()
            
            if idx == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            p.text = clean_line
            p.level = 0
            p.font.size = Pt(18)
            p.font.color.rgb = RGBColor(64, 64, 64)
            p.space_before = Pt(6)
            p.space_after = Pt(6)
    
    def save_presentation(
        self,
        prs: Presentation,
        filename: str
    ) -> str:
        """
        Save presentation to file.
        
        Args:
            prs: Presentation object
            filename: Output filename
            
        Returns:
            Full path to saved file
        """
        if not filename.endswith(".pptx"):
            filename += ".pptx"
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        output_path = os.path.join(self.output_dir, filename)
        
        # Ensure full path directory exists (in case filename has subdirectories)
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        
        # Save the presentation
        prs.save(output_path)
        logger.info(f"Saved presentation to {output_path}")
        
        # Return absolute path for clarity
        return os.path.abspath(output_path)
