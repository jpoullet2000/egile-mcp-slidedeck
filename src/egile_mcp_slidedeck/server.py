"""MCP server for slide deck generation."""

import logging
from mcp.server.fastmcp import FastMCP
from egile_mcp_slidedeck.deck_service import DeckService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastMCP server
mcp = FastMCP("Slide Deck Generator")

# Initialize deck service
deck_service = DeckService()


@mcp.tool()
def start_deck(
    title: str,
    audience: str = "general",
    template: str = "corporate"
) -> str:
    """
    Start a new presentation deck. This must be called before adding slides.
    
    Creates a new PowerPoint presentation with the specified title and configuration.
    Returns a deck ID that should be used for subsequent operations.
    
    Args:
        title: The title of the presentation (required).
        audience: Target audience - "ceo", "cto", "engineer", or "general" (optional).
                 - "ceo": Executive-level, strategic, business-focused content
                 - "cto": Technical leadership, architecture-focused content
                 - "engineer": Deeply technical, implementation-focused content
                 - "general": Balanced professional content for mixed audiences
                 Default: "general"
        template: Presentation template - "corporate", "minimal", or "creative" (optional).
                 Default: "corporate"
    
    Returns:
        A formatted string with the new deck ID and configuration details.
    
    Example:
        start_deck(
            title="AI Platform Overview",
            audience="ceo",
            template="corporate"
        )
    """
    logger.info(f"start_deck called: title='{title}', audience={audience}, template={template}")
    
    # Validate inputs
    valid_audiences = ["ceo", "cto", "engineer", "general"]
    if audience not in valid_audiences:
        return f"❌ Error: Invalid audience '{audience}'. Must be one of: {', '.join(valid_audiences)}"
    
    valid_templates = ["corporate", "minimal", "creative"]
    if template not in valid_templates:
        return f"❌ Error: Invalid template '{template}'. Must be one of: {', '.join(valid_templates)}"
    
    result = deck_service.start_new_deck(title, audience, template)
    
    if not result["success"]:
        return f"❌ Error: {result['error']}"
    
    output = f"✅ New Deck Started Successfully!\n\n"
    output += f"📊 DECK INFORMATION:\n"
    output += f"{'-' * 60}\n"
    output += f"Deck ID: {result['deck_id']}\n"
    output += f"Title: {result['title']}\n"
    output += f"Audience: {result['audience']}\n"
    output += f"Template: {result['template']}\n"
    output += f"{'-' * 60}\n\n"
    output += f"💡 NEXT STEPS:\n"
    output += f"  - Use add_slide() to add slides to this deck\n"
    output += f"  - Use export_deck() when ready to generate the PowerPoint file\n"
    
    return output


@mcp.tool()
def add_slide(
    deck_id: str,
    content: str,
    slide_type: str = "content",
    audience: str = "",
    include_image: bool = False,
    image_prompt: str = "",
    temperature: float = 0.7
) -> str:
    """
    Add a slide to an existing presentation deck with AI-generated content.
    
    This tool uses AI to transform your content into professional slide format
    optimized for the target audience. Optionally includes AI-generated images.
    
    Args:
        deck_id: The ID of the deck to add the slide to (required).
        content: The topic or content for the slide (required).
                This will be transformed by AI into slide format.
        slide_type: Type of slide - "title", "content", "image", or "summary" (optional).
                   - "title": Title slide with main heading and subtitle
                   - "content": Standard content slide with bullet points
                   - "image": Image-focused slide with caption
                   - "summary": Summary slide with key takeaways
                   Default: "content"
        audience: Override the deck's default audience for this slide (optional).
                 If not provided, uses the deck's audience setting.
        include_image: Whether to include an AI-generated image on the slide (optional).
                      Default: False
        image_prompt: Prompt for AI image generation or URL to existing image (optional).
                     If starts with http:// or https://, treated as image URL.
                     Otherwise used as Stable Diffusion prompt.
                     Only used if include_image=True.
        temperature: AI creativity level from 0.0 to 1.0 (optional).
                    - 0.3: Technical, precise, factual (good for engineer/CTO slides)
                    - 0.7: Creative, engaging (good for CEO/general slides)
                    Default: 0.7
    
    Returns:
        A formatted string with the generated slide content and metadata.
    
    Example:
        add_slide(
            deck_id="abc-123-def",
            content="Our platform processes 1M transactions daily with 99.9% uptime",
            slide_type="content",
            audience="cto",
            include_image=True,
            image_prompt="modern cloud infrastructure dashboard"
        )
    """
    logger.info(
        f"add_slide called: deck_id={deck_id}, type={slide_type}, "
        f"audience={audience}, include_image={include_image}"
    )
    
    # Validate inputs
    valid_types = ["title", "content", "image", "summary"]
    if slide_type not in valid_types:
        return f"❌ Error: Invalid slide_type '{slide_type}'. Must be one of: {', '.join(valid_types)}"
    
    if audience:
        valid_audiences = ["ceo", "cto", "engineer", "general"]
        if audience not in valid_audiences:
            return f"❌ Error: Invalid audience '{audience}'. Must be one of: {', '.join(valid_audiences)}"
    
    if not content:
        return "❌ Error: No content provided. Please provide slide content."
    
    if include_image and not image_prompt:
        return "❌ Error: include_image=True but no image_prompt provided."
    
    result = deck_service.add_slide_to_deck(
        deck_id=deck_id,
        content=content,
        slide_type=slide_type,
        audience=audience if audience else None,
        include_image=include_image,
        image_prompt=image_prompt if image_prompt else None,
        temperature=temperature
    )
    
    if not result["success"]:
        return f"❌ Error: {result['error']}"
    
    output = f"✅ Slide Added Successfully!\n\n"
    output += f"📄 SLIDE CONTENT:\n"
    output += f"{'-' * 60}\n"
    output += f"Title: {result['title']}\n\n"
    output += f"Content:\n{result['content']}\n"
    output += f"{'-' * 60}\n\n"
    output += f"📊 METADATA:\n"
    output += f"  • Slide Number: {result['slide_number']}\n"
    output += f"  • Type: {result['type']}\n"
    output += f"  • Audience: {result['audience']}\n"
    output += f"  • Has Image: {result['has_image']}\n"
    
    if result['has_image']:
        output += f"  • Image Source: {result['image_source']}\n"
    
    output += f"\n💡 You can add more slides or use export_deck() to generate the PowerPoint file.\n"
    
    return output


@mcp.tool()
def export_deck(
    deck_id: str,
    filename: str = ""
) -> str:
    """
    Export the completed presentation deck to PowerPoint (.pptx) format.
    
    Generates a professional PowerPoint file from all the slides added to the deck.
    The file will be saved in the configured output directory (default: ./presentations/).
    
    Args:
        deck_id: The ID of the deck to export (required).
        filename: Output filename (optional).
                 If not provided, a filename will be auto-generated based on the deck title.
                 .pptx extension will be added automatically if not present.
    
    Returns:
        A formatted string with the export results and file location.
    
    Example:
        export_deck(
            deck_id="abc-123-def",
            filename="ai_platform_overview.pptx"
        )
    """
    logger.info(f"export_deck called: deck_id={deck_id}, filename='{filename}'")
    
    result = deck_service.export_deck(
        deck_id=deck_id,
        filename=filename if filename else None
    )
    
    if not result["success"]:
        return f"❌ Error: {result['error']}"
    
    output = f"✅ POWERPOINT FILE CREATED SUCCESSFULLY!\n\n"
    output += f"📁 FILE LOCATION:\n"
    output += f"{'-' * 60}\n"
    output += f"📄 {result['output_path']}\n"
    output += f"{'-' * 60}\n\n"
    output += f"📊 FILE DETAILS:\n"
    output += f"  • Slide Count: {result['slide_count']} slides\n"
    
    if not result.get("dry_run") and result.get("file_size"):
        file_size_kb = result['file_size'] / 1024
        file_size_mb = result['file_size'] / (1024 * 1024)
        if file_size_mb >= 1:
            output += f"  • File Size: {file_size_mb:.2f} MB\n"
        else:
            output += f"  • File Size: {file_size_kb:.2f} KB\n"
    
    output += f"\n🎉 Your PowerPoint presentation has been saved!\n"
    output += f"   You can now open the .pptx file in PowerPoint, Google Slides,\n"
    output += f"   or any compatible presentation software.\n"
    
    if result.get("dry_run"):
        output += f"\n⚠️ DRY RUN MODE: File was not actually created.\n"
    
    return output


@mcp.tool()
def get_deck_info(deck_id: str) -> str:
    """
    Get information about a deck.
    
    Returns details about the deck including title, audience, slide count, and timestamps.
    
    Args:
        deck_id: The ID of the deck (required).
    
    Returns:
        A formatted string with deck information.
    """
    logger.info(f"get_deck_info called: deck_id={deck_id}")
    
    result = deck_service.get_deck_info(deck_id)
    
    if not result["success"]:
        return f"❌ Error: {result['error']}"
    
    import datetime
    
    created = datetime.datetime.fromtimestamp(result['created_at']).strftime('%Y-%m-%d %H:%M:%S')
    updated = datetime.datetime.fromtimestamp(result['updated_at']).strftime('%Y-%m-%d %H:%M:%S')
    
    output = f"📊 DECK INFORMATION:\n"
    output += f"{'-' * 60}\n"
    output += f"Deck ID: {result['deck_id']}\n"
    output += f"Title: {result['title']}\n"
    output += f"Audience: {result['audience']}\n"
    output += f"Template: {result['template']}\n"
    output += f"Slide Count: {result['slide_count']}\n"
    output += f"Created: {created}\n"
    output += f"Last Updated: {updated}\n"
    output += f"{'-' * 60}\n"
    
    return output


@mcp.tool()
def list_decks() -> str:
    """
    List all active decks in the current session.
    
    Returns information about all decks that have been created in this session.
    
    Returns:
        A formatted string listing all decks.
    """
    logger.info("list_decks called")
    
    result = deck_service.list_decks()
    
    if result['count'] == 0:
        return "No decks found. Use start_deck() to create a new deck."
    
    output = f"📚 ACTIVE DECKS ({result['count']}):\n"
    output += f"{'-' * 60}\n"
    
    for deck in result['decks']:
        import datetime
        created = datetime.datetime.fromtimestamp(deck['created_at']).strftime('%Y-%m-%d %H:%M')
        
        current = " [CURRENT]" if deck['deck_id'] == result['current_deck_id'] else ""
        output += f"\n{deck['title']}{current}\n"
        output += f"  ID: {deck['deck_id']}\n"
        output += f"  Audience: {deck['audience']}\n"
        output += f"  Slides: {deck['slide_count']}\n"
        output += f"  Created: {created}\n"
    
    output += f"\n{'-' * 60}\n"
    
    return output


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
