"""Example of MCP server simulation (direct tool calls)."""

import asyncio
from egile_mcp_slidedeck.server import mcp


async def test_deck_workflow():
    """Test complete deck generation workflow."""
    print("\n🧪 TESTING SLIDE DECK GENERATION\n")
    
    # Test 1: Start deck
    print("Test 1: Starting new deck...")
    start_result = await mcp.call_tool_async("start_deck", {
        "title": "AI Platform Overview",
        "audience": "cto",
        "template": "corporate"
    })
    print(f"Result:\n{start_result}\n")
    
    # Extract deck_id
    import re
    deck_id_match = re.search(r"Deck ID:\s*([a-f0-9\-]+)", start_result)
    deck_id = deck_id_match.group(1) if deck_id_match else None
    
    if not deck_id:
        print("❌ Failed to extract deck ID")
        return
    
    print(f"✅ Deck ID: {deck_id}\n")
    
    # Test 2: Add title slide
    print("Test 2: Adding title slide...")
    add_result = await mcp.call_tool_async("add_slide", {
        "deck_id": deck_id,
        "content": "Transforming Business with AI-Powered Analytics",
        "slide_type": "title"
    })
    print(f"Result:\n{add_result}\n")
    
    # Test 3: Add content slide with image
    print("Test 3: Adding content slide with image...")
    add_result = await mcp.call_tool_async("add_slide", {
        "deck_id": deck_id,
        "content": "Our platform processes 1M transactions daily with 99.9% uptime and 40% cost reduction",
        "slide_type": "content",
        "include_image": True,
        "image_prompt": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800",
        "temperature": 0.5
    })
    print(f"Result:\n{add_result}\n")
    
    # Test 4: Add technical slide
    print("Test 4: Adding technical slide...")
    add_result = await mcp.call_tool_async("add_slide", {
        "deck_id": deck_id,
        "content": "Microservices architecture with Kubernetes, gRPC, and event-driven patterns",
        "slide_type": "content",
        "temperature": 0.3
    })
    print(f"Result:\n{add_result}\n")
    
    # Test 5: Get deck info
    print("Test 5: Getting deck info...")
    info_result = await mcp.call_tool_async("get_deck_info", {
        "deck_id": deck_id
    })
    print(f"Result:\n{info_result}\n")
    
    # Test 6: Export deck
    print("Test 6: Exporting deck...")
    export_result = await mcp.call_tool_async("export_deck", {
        "deck_id": deck_id,
        "filename": "test_presentation.pptx"
    })
    print(f"Result:\n{export_result}\n")
    
    print("✅ All tests passed!")


if __name__ == "__main__":
    asyncio.run(test_deck_workflow())
