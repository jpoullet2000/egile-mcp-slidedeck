"""Content generation service using LLMs (XAI, Anthropic, OpenAI)."""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ContentGenerator:
    """Generate slide content using various LLM providers with fallback chain."""
    
    def __init__(self):
        """Initialize the content generator."""
        # LLM clients (lazy loaded)
        self._xai_client = None
        self._anthropic_client = None
        self._openai_client = None
        
        # Check which LLM APIs are available
        self._has_xai = bool(os.getenv("XAI_API_KEY"))
        self._has_anthropic = bool(os.getenv("ANTHROPIC_API_KEY"))
        self._has_openai = bool(os.getenv("OPENAI_API_KEY"))
        
        logger.info(
            f"Available LLM providers: XAI={self._has_xai}, "
            f"Anthropic={self._has_anthropic}, OpenAI={self._has_openai}"
        )
    
    def _get_xai_client(self):
        """Get or create XAI client."""
        if self._xai_client is None:
            try:
                from openai import OpenAI
                self._xai_client = OpenAI(
                    api_key=os.getenv("XAI_API_KEY"),
                    base_url=os.getenv("XAI_BASE_URL", "https://api.x.ai/v1")
                )
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")
        return self._xai_client
    
    def _get_anthropic_client(self):
        """Get or create Anthropic client."""
        if self._anthropic_client is None:
            try:
                from anthropic import Anthropic
                self._anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            except ImportError:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
        return self._anthropic_client
    
    def _get_openai_client(self):
        """Get or create OpenAI client."""
        if self._openai_client is None:
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")
        return self._openai_client
    
    def _build_llm_prompt(
        self,
        content: str,
        audience: str,
        slide_type: str
    ) -> str:
        """Build prompts tailored to different audiences."""
        
        audience_descriptions = {
            "ceo": (
                "executive-level, strategic, high-level. Focus on business impact, ROI, "
                "competitive advantage, and market opportunities. Use minimal technical jargon. "
                "Emphasize value proposition and bottom-line results."
            ),
            "cto": (
                "technical leadership, architecture-focused. Balance technical depth with "
                "strategic vision. Include technology stack, scalability, security, and "
                "technical trade-offs. Show how technology enables business goals."
            ),
            "engineer": (
                "deeply technical, implementation-focused. Include code examples, architecture "
                "diagrams, technical specifications, and implementation details. Be precise, "
                "detailed, and use appropriate technical terminology."
            ),
            "general": (
                "professional and engaging, balanced technical and business content. "
                "Accessible to mixed audiences while maintaining credibility."
            )
        }
        
        slide_type_guidance = {
            "title": "Create a compelling main title and optional subtitle. Be concise and impactful.",
            "content": "Create 3-5 clear bullet points. Each should be concise yet informative.",
            "image": "Create a descriptive title and 2-3 supporting points that complement the visual.",
            "summary": "Summarize key takeaways in 3-5 bullet points. Be concise and memorable."
        }
        
        audience_desc = audience_descriptions.get(audience, audience_descriptions["general"])
        type_guidance = slide_type_guidance.get(slide_type, slide_type_guidance["content"])
        
        prompt = f"""Create compelling slide content for a PowerPoint presentation.

INPUT CONTENT:
{content}

REQUIREMENTS:
- Audience: {audience_desc}
- Slide type: {slide_type}
- {type_guidance}
- Keep content concise and impactful (suitable for a single slide)
- Use bullet points for clarity
- Make it visually scannable
- Ensure key message is immediately clear

OUTPUT FORMAT:
Provide a slide title (1 line) followed by bullet points of content (3-5 points).
Format as:
Title: [Your compelling title here]

• [First bullet point]
• [Second bullet point]
• [Third bullet point]
[etc.]

Do not include any other formatting or explanations."""

        return prompt
    
    def _generate_with_xai(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate content using XAI (Grok)."""
        client = self._get_xai_client()
        
        response = client.chat.completions.create(
            model=os.getenv("XAI_MODEL", "grok-4-1-fast-reasoning"),
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert presentation designer who creates compelling slide content."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_tokens=400
        )
        
        content = response.choices[0].message.content.strip()
        return content
    
    def _generate_with_anthropic(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate content using Anthropic (Claude)."""
        client = self._get_anthropic_client()
        
        response = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"),
            max_tokens=400,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text.strip()
        return content
    
    def _generate_with_openai(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate content using OpenAI (GPT)."""
        client = self._get_openai_client()
        
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o"),
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert presentation designer who creates compelling slide content."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_tokens=400
        )
        
        content = response.choices[0].message.content.strip()
        return content
    
    def _generate_template_based(
        self,
        content: str,
        audience: str,
        slide_type: str
    ) -> str:
        """Generate basic content using templates (fallback when no LLM available)."""
        title = f"{content[:50]}..." if len(content) > 50 else content
        
        if slide_type == "title":
            return f"Title: {title}\n\n• Presentation Overview"
        
        # Simple bullet point extraction
        points = content.split(". ")[:5]
        bullets = "\n".join(f"• {point.strip()}" for point in points if point.strip())
        
        return f"Title: {title}\n\n{bullets}"
    
    def generate_slide_content(
        self,
        content: str,
        audience: str = "general",
        slide_type: str = "content",
        temperature: float = 0.7
    ) -> dict:
        """
        Generate slide content with LLM fallback chain.
        
        Args:
            content: The input content or topic for the slide
            audience: Target audience (ceo, cto, engineer, general)
            slide_type: Type of slide (title, content, image, summary)
            temperature: LLM temperature (0.3=technical, 0.7=creative)
            
        Returns:
            dict with 'title' and 'content' keys
        """
        try:
            # Build prompt
            prompt = self._build_llm_prompt(content, audience, slide_type)
            
            # Try XAI first (best for creative content)
            if self._has_xai:
                try:
                    logger.info("Generating content with XAI (Grok)")
                    result = self._generate_with_xai(prompt, temperature)
                    return self._parse_llm_response(result)
                except Exception as e:
                    logger.warning(f"XAI generation failed: {e}")
                    if not (self._has_anthropic or self._has_openai):
                        raise
            
            # Try Anthropic second (best for structured content)
            if self._has_anthropic:
                try:
                    logger.info("Generating content with Anthropic (Claude)")
                    result = self._generate_with_anthropic(prompt, temperature)
                    return self._parse_llm_response(result)
                except Exception as e:
                    logger.warning(f"Anthropic generation failed: {e}")
                    if not self._has_openai:
                        raise
            
            # Try OpenAI third (reliable fallback)
            if self._has_openai:
                try:
                    logger.info("Generating content with OpenAI (GPT)")
                    result = self._generate_with_openai(prompt, temperature)
                    return self._parse_llm_response(result)
                except Exception as e:
                    logger.warning(f"OpenAI generation failed: {e}")
                    raise
            
            # No API available - use template-based fallback
            logger.warning("No LLM API available, using template fallback")
            result = self._generate_template_based(content, audience, slide_type)
            return self._parse_llm_response(result)
            
        except Exception as e:
            logger.error(f"Content generation error: {e}")
            # Return basic fallback
            return {
                "title": content[:100],
                "content": f"• {content}"
            }
    
    def _parse_llm_response(self, response: str) -> dict:
        """Parse LLM response into title and content."""
        lines = response.strip().split("\n")
        
        title = "Untitled Slide"
        content_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract title
            if line.lower().startswith("title:"):
                title = line.split(":", 1)[1].strip()
            # Extract bullet points
            elif line.startswith("•") or line.startswith("-") or line.startswith("*"):
                content_lines.append(line)
            # Convert regular lines to bullets
            elif title != "Untitled Slide" and line:
                content_lines.append(f"• {line}")
        
        content = "\n".join(content_lines) if content_lines else f"• {response[:200]}"
        
        return {
            "title": title,
            "content": content
        }
