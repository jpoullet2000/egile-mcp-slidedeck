"""Example usage of the egile-mcp-slidedeck MCP server."""

import asyncio
from egile_mcp_slidedeck.deck_service import DeckService


async def main():
    """Demonstrate slide deck generation."""
    print("\n" + "=" * 60)
    print("SLIDE DECK GENERATION EXAMPLE")
    print("=" * 60 + "\n")
    
    # Initialize service
    service = DeckService()
    
    # Example 1: CEO-focused presentation
    print("Creating CEO-focused presentation...")
    result = service.start_new_deck(
        title="Q1 2026 AI Platform Results",
        audience="ceo",
        template="corporate"
    )
    
    if result["success"]:
        deck_id = result["deck_id"]
        print(f"✅ Deck created: {deck_id}\n")
        
        # Add title slide
        print("Adding title slide...")
        service.add_slide_to_deck(
            deck_id=deck_id,
            content="Transforming Business with AI-Powered Analytics",
            slide_type="title"
        )
        
        # Add content slide with key metrics
        print("Adding metrics slide...")
        service.add_slide_to_deck(
            deck_id=deck_id,
            content="Our platform achieved 99.9% uptime, processed 1M daily transactions, and reduced operational costs by 40%",
            slide_type="content",
            temperature=0.5  # Balanced for data
        )
        
        # Add slide with image
        print("Adding vision slide with image...")
        service.add_slide_to_deck(
            deck_id=deck_id,
            content="Our vision is to democratize AI for every business, making advanced analytics accessible and affordable",
            slide_type="content",
            include_image=True,
            image_prompt="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800"  # Example URL
        )
        
        # Add summary
        print("Adding summary slide...")
        service.add_slide_to_deck(
            deck_id=deck_id,
            content="Key takeaways: Record growth, market expansion, innovation leadership",
            slide_type="summary"
        )
        
        # Export
        print("\nExporting presentation...")
        export_result = service.export_deck(deck_id, "ceo_example.pptx")
        
        if export_result["success"]:
            print(f"✅ Presentation exported to: {export_result['output_path']}")
            print(f"   Slides: {export_result['slide_count']}")
        else:
            print(f"❌ Export failed: {export_result['error']}")
    
    # Example 2: Engineer-focused presentation
    print("\n" + "=" * 60)
    print("Creating Engineer-focused presentation...")
    result2 = service.start_new_deck(
        title="Platform Architecture Deep Dive",
        audience="engineer",
        template="minimal"
    )
    
    if result2["success"]:
        deck_id2 = result2["deck_id"]
        
        service.add_slide_to_deck(
            deck_id=deck_id2,
            content="Microservices architecture with event-driven communication using Kafka and gRPC",
            slide_type="content",
            temperature=0.3  # Technical precision
        )
        
        service.add_slide_to_deck(
            deck_id=deck_id2,
            content="Kubernetes deployment with auto-scaling, health checks, and rolling updates",
            slide_type="content",
            include_image=True,
            image_prompt="kubernetes cluster architecture diagram"
        )
        
        export_result2 = service.export_deck(deck_id2, "engineer_example.pptx")
        if export_result2["success"]:
            print(f"✅ Presentation exported to: {export_result2['output_path']}")
    
    print("\n" + "=" * 60)
    print("EXAMPLES COMPLETE")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
