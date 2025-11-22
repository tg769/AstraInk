from dataclasses import dataclass
from typing import Optional


@dataclass
class TattooBrief:
    concept: str
    meaning: str
    style: str
    size: str
    orientation: str
    placement: str
    detail_level: str
    color: str
    has_text: bool
    text_content: str
    text_style: str
    extra_elements: str
    avoid: str
    reference_image_used: bool
    reference_image_id: Optional[str]

    @classmethod
    def from_llm_json(cls, data: dict) -> "TattooBrief":
        """Create TattooBrief from LLM JSON response."""
        return cls(
            concept=data.get("concept", ""),
            meaning=data.get("meaning", ""),
            style=data.get("style", ""),
            size=data.get("size", ""),
            orientation=data.get("orientation", ""),
            placement=data.get("placement", ""),
            detail_level=data.get("detail_level", ""),
            color=data.get("color", ""),
            has_text=data.get("has_text", False),
            text_content=data.get("text_content", ""),
            text_style=data.get("text_style", ""),
            extra_elements=data.get("extra_elements", ""),
            avoid=data.get("avoid", ""),
            reference_image_used=data.get("reference_image_used", False),
            reference_image_id=data.get("reference_image_id"),
        )

    def to_prompt(self) -> str:
        """Generate a detailed prompt for FLUX.1 image generation."""
        prompt_parts = []

        # Base concept
        prompt_parts.append(f"A {self.style} tattoo design of {self.concept}.")

        # Detail level and color
        detail_descriptors = {
            "low": "minimal, simple, clean",
            "mid": "moderate detail, balanced",
            "high": "highly detailed, intricate"
        }
        detail_desc = detail_descriptors.get(self.detail_level, "moderate detail")
        prompt_parts.append(f"Style: {detail_desc}.")

        # Color specification
        if self.color == "black_only":
            prompt_parts.append("Pure black ink only, solid black.")
        elif self.color == "black_and_grey":
            prompt_parts.append("Black and grey shading, no color.")
        elif self.color == "color":
            prompt_parts.append("Full color tattoo design.")

        # Size and orientation
        prompt_parts.append(f"Size: approximately {self.size}.")
        prompt_parts.append(f"Orientation: {self.orientation}.")

        # Text elements - CRITICAL for accurate rendering
        if self.has_text and self.text_content:
            # Make text requirements very explicit and prominent
            prompt_parts.append(f"MUST INCLUDE VISIBLE TEXT: The word '{self.text_content}' must be clearly readable in {self.text_style} style lettering.")
            prompt_parts.append(f"The text '{self.text_content}' should be a prominent part of the design, integrated naturally.")

        # Extra elements
        if self.extra_elements:
            prompt_parts.append(f"Include elements: {self.extra_elements}.")

        # Placement context (helps with design flow)
        prompt_parts.append(f"Designed for {self.placement} placement.")

        # Things to avoid
        if self.avoid:
            prompt_parts.append(f"AVOID: {self.avoid}.")

        # Final quality specifications
        prompt_parts.append("High quality tattoo stencil design, clean lines, professional tattoo art.")
        prompt_parts.append("White background, black tattoo design, suitable for stencil transfer.")

        return " ".join(prompt_parts)
