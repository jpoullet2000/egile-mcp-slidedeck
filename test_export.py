"""Quick test to verify PowerPoint export functionality."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from egile_mcp_slidedeck.deck_service import DeckService

def test_export():
    """Test deck export to verify file creation."""
    print("=" * 60)
    print("Testing PowerPoint Export Functionality")
    print("=" * 60)
    
    # Initialize service
    print("\n1. Initializing DeckService...")
    service = DeckService()
    
    # Start a new deck
    print("\n2. Creating new deck...")
    result = service.start_new_deck(
        title="Test Presentation",
        audience="general",
        template="corporate"
    )
    
    if not result["success"]:
        print(f"❌ Failed to start deck: {result.get('error')}")
        return False
    
    deck_id = result["deck_id"]
    print(f"✅ Deck created with ID: {deck_id}")
    
    # Add a title slide
    print("\n3. Adding title slide...")
    result = service.add_slide_to_deck(
        deck_id=deck_id,
        content="Welcome to our test presentation",
        slide_type="title",
        temperature=0.5
    )
    
    if not result["success"]:
        print(f"❌ Failed to add title slide: {result.get('error')}")
        return False
    
    print(f"✅ Title slide added: {result['title']}")
    
    # Add a content slide
    print("\n4. Adding content slide...")
    result = service.add_slide_to_deck(
        deck_id=deck_id,
        content="This is a test of the PowerPoint export functionality",
        slide_type="content",
        temperature=0.5
    )
    
    if not result["success"]:
        print(f"❌ Failed to add content slide: {result.get('error')}")
        return False
    
    print(f"✅ Content slide added: {result['title']}")
    
    # Export the deck
    print("\n5. Exporting deck to PowerPoint...")
    result = service.export_deck(
        deck_id=deck_id,
        filename="test_export.pptx"
    )
    
    if not result["success"]:
        print(f"❌ Failed to export deck: {result.get('error')}")
        return False
    
    output_path = result["output_path"]
    print(f"✅ Deck exported to: {output_path}")
    
    # Verify file exists
    print("\n6. Verifying file exists...")
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"✅ File exists! Size: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
        print(f"   Absolute path: {os.path.abspath(output_path)}")
        
        # Try to open and verify it's a valid PPTX
        try:
            from pptx import Presentation
            prs = Presentation(output_path)
            slide_count = len(prs.slides)
            print(f"✅ Valid PowerPoint file with {slide_count} slides")
            return True
        except Exception as e:
            print(f"⚠️  File exists but may be corrupted: {e}")
            return False
    else:
        print(f"❌ File does not exist at: {output_path}")
        print(f"   Current working directory: {os.getcwd()}")
        print(f"   Checking presentations directory...")
        
        # Check if presentations directory exists
        pres_dir = "./presentations"
        if os.path.exists(pres_dir):
            print(f"   Presentations directory exists at: {os.path.abspath(pres_dir)}")
            files = os.listdir(pres_dir)
            if files:
                print(f"   Files in directory: {files}")
            else:
                print(f"   Directory is empty!")
        else:
            print(f"   Presentations directory does not exist!")
        
        return False

if __name__ == "__main__":
    print("\n")
    success = test_export()
    print("\n" + "=" * 60)
    if success:
        print("✅ TEST PASSED: PowerPoint export is working!")
    else:
        print("❌ TEST FAILED: PowerPoint export is not working!")
    print("=" * 60)
    print("\n")
    
    sys.exit(0 if success else 1)
