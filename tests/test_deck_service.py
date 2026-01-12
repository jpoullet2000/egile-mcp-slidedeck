"""Tests for deck service."""

import pytest
from egile_mcp_slidedeck.deck_service import DeckService


def test_deck_service_creation():
    """Test DeckService can be created."""
    service = DeckService()
    assert service is not None


def test_start_new_deck():
    """Test starting a new deck."""
    service = DeckService()
    result = service.start_new_deck("Test Deck", audience="ceo")
    
    assert result["success"] is True
    assert "deck_id" in result
    assert result["title"] == "Test Deck"
    assert result["audience"] == "ceo"


def test_add_slide_to_deck():
    """Test adding a slide to a deck."""
    service = DeckService()
    
    # Start deck
    deck_result = service.start_new_deck("Test Deck")
    deck_id = deck_result["deck_id"]
    
    # Add slide
    slide_result = service.add_slide_to_deck(
        deck_id=deck_id,
        content="Test content",
        slide_type="content"
    )
    
    assert slide_result["success"] is True
    assert slide_result["slide_number"] == 1


def test_export_empty_deck_fails():
    """Test that exporting empty deck fails."""
    service = DeckService()
    
    deck_result = service.start_new_deck("Empty Deck")
    deck_id = deck_result["deck_id"]
    
    export_result = service.export_deck(deck_id)
    
    assert export_result["success"] is False
    assert "empty" in export_result["error"].lower()


def test_list_decks():
    """Test listing decks."""
    service = DeckService()
    
    # Start a deck
    service.start_new_deck("Test Deck 1")
    
    # List decks
    result = service.list_decks()
    
    assert result["success"] is True
    assert result["count"] >= 1
