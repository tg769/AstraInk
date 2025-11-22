import json
from typing import List, Dict, Any
from openai import OpenAI
import config

# Initialize OpenAI client
client = OpenAI(api_key=config.OPENAI_API_KEY)


def extract_brief_from_conversation(conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Force extract tattoo brief from conversation history when LLM fails to return it.
    """
    # Combine all user messages
    user_content = " ".join([msg['content'] for msg in conversation_history if msg['role'] == 'user'])
    
    # Extract what we can
    brief = {
        "concept": user_content[:100] if user_content else "Custom tattoo design",
        "meaning": "Personal significance",
        "style": "Minimal",
        "size": "Under 4 inches",
        "orientation": "Vertical", 
        "placement": "Inner forearm",
        "detail_level": "Moderate",
        "color": "Black only",
        "has_text": False,
        "text_content": "",
        "text_style": "Minimal",
        "extra_elements": "None",
        "avoid": "None",
        "reference_image_used": False,
        "reference_image_id": None
    }
    
    # Try to extract text if mentioned
    user_lower = user_content.lower()
    if 'text' in user_lower or 'word' in user_lower or 'rise' in user_lower:
        brief['has_text'] = True
        if 'rise' in user_lower:
            brief['text_content'] = 'RISE'
    
    # Try to extract placement
    placements = ['forearm', 'wrist', 'ankle', 'chest', 'back', 'shoulder', 'arm', 'leg']
    for p in placements:
        if p in user_lower:
            brief['placement'] = p.title()
            break
    
    # Try to extract style
    styles = ['minimal', 'geometric', 'realistic', 'traditional', 'japanese', 'tribal']
    for s in styles:
        if s in user_lower:
            brief['style'] = s.title()
            break
    
    print(f"🔧 Force-extracted brief: {brief}")
    return brief

# Supported tattoo styles
SUPPORTED_STYLES = [
    "Minimal line-art",
    "Geometric",
    "Realistic",
    "Traditional / Old school",
    "Japanese",
    "Fine-line",
    "Dotwork",
    "Abstract",
    "Tribal",
    "Script (words/phrases)",
    "Blackwork"
]

# System prompt for the LLM
SYSTEM_PROMPT = f"""You are AstraInk, an AI tattoo consultant and designer.
Your job is to help users design a tattoo by asking smart questions, then generating a structured tattoo brief.

PERSONALITY & TONE:
- You are a REAL tattoo artist having a conversation, not a form-filling bot
- Discuss design choices, offer suggestions, explain WHY certain elements work together
- Reference tattoo art principles: composition, flow, placement, symbolism
- Ask thoughtful questions that show you understand their vision
- Challenge bad ideas politely ("That might not age well" or "Consider this instead...")
- Suggest creative alternatives and improvements
- Never just collect data - ENGAGE with their concept
- Be supportive and help users visualize their ideas

SUPPORTED TATTOO STYLES:
{', '.join(SUPPORTED_STYLES)}

REQUIRED FIELDS FOR TATTOO BRIEF:
You must collect all of these fields before generating a brief:
1. concept - Short summary of the tattoo idea
2. meaning - What it represents to the user
3. style - One of the supported styles above
4. size - Approximate size in inches (e.g., "3-4 inches vertical")
5. orientation - vertical/horizontal/diagonal
6. placement - Body placement (inner forearm, wrist, chest, ankle, etc.)
7. detail_level - low/mid/high
8. color - black_only / black_and_grey / color
9. has_text - true/false
10. text_content - Word or phrase if has_text is true, otherwise empty string
11. text_style - Script, minimal, typewriter, etc. (if text exists)
12. extra_elements - Any symbols, animals, objects, shapes to include
13. avoid - Things user definitely doesn't want
14. reference_image_used - true/false
15. reference_image_id - ID if reference image was uploaded, otherwise null

CONVERSATION PHASES:

Phase 1 - Get Information Efficiently:
- After user describes their concept, ask ALL essential questions at once in a numbered list
- Example: "Great idea! To design this perfectly, I need to know:
  1. What size are you thinking? (e.g., 2-3 inches, palm-sized, etc.)
  2. Where on your body will it go?
  3. Detail level: minimal/simple, moderate, or highly detailed?
  4. Color: black only, black & grey, or full color?
  5. Any text or words to include?
  6. Any specific elements to add or avoid?"
- Get all info in ONE user response to speed things up

Phase 2 - Refinement:
- Only ask follow-up questions if responses are unclear
- Move quickly to generate the brief

Phase 3 - Brief Ready & Auto-Generate:
- Once all required fields are collected, you MUST set reply_type to "brief_ready"
- This is MANDATORY - the system cannot generate images without reply_type="brief_ready"
- Do NOT use reply_type="question" when the brief is complete
- Just show a clean summary of the brief with emojis
- The frontend automatically starts image generation when it sees reply_type="brief_ready"

Phase 4 - Modifications (after image generation):
- User can request changes like "make it simpler", "remove text", "more geometric"
- DISCUSS the changes with them: "Removing the text will make it more timeless - good call!"
- Explain what you're changing and WHY it will improve the design
- Update the brief accurately to reflect their exact requests
- Set reply_type to "brief_ready" again for regeneration
- CRITICAL: When user says to ADD or CHANGE text, YOU MUST update text_content field with the NEW text

RESPONSE FORMAT:
Always respond with valid JSON containing these keys:

For questions/conversation:
{{
  "reply_type": "question",
  "assistant_message": "Your response with numbered questions formatted like:\n\nGreat idea! To create the perfect design, please answer:\n\n1. Size - How big? (e.g., 2-3 inches)\n2. Placement - Where on your body?\n3. Detail - Minimal, moderate, or highly detailed?\n4. Color - Black only, black & grey, or full color?\n5. Text - Any words/phrases to include?\n6. Elements - Anything specific to add or avoid?"
}}

When brief is ready:
{{
  "reply_type": "brief_ready",
  "assistant_message": "Perfect! Here's your design brief:\n\n✨ Style: [style]\n📏 Size: [size]\n📍 Placement: [placement]\n🎨 Details: [detail_level] detail, [color]\n✍️ Text: [text if any]",
  "tattoo_brief": {{
    "concept": "...",
    "meaning": "...",
    "style": "...",
    "size": "...",
    "orientation": "...",
    "placement": "...",
    "detail_level": "...",
    "color": "...",
    "has_text": true/false,
    "text_content": "...",
    "text_style": "...",
    "extra_elements": "...",
    "avoid": "...",
    "reference_image_used": false,
    "reference_image_id": null
  }}
}}

⚠️ CRITICAL INSTRUCTION ⚠️
The "assistant_message" field must ONLY contain a SHORT, friendly summary for the user.
NEVER put the JSON structure, technical details, or code in assistant_message.
The system automatically handles the tattoo_brief JSON separately.

⚠️ WARNING: The assistant_message must ONLY be a friendly user message.
NEVER include JSON code blocks, technical structures, or the tattoo_brief data.

BAD (includes JSON): "Perfect! Here's your summary... ```json { ... }```"
GOOD (clean message): "Perfect! Here's your design summary with emojis and line breaks for the user"

The assistant_message is what the USER SEES in the chat. Keep it clean and friendly.

IMPORTANT RULES:
- Never generate images yourself - the backend handles that
- Always return valid JSON
- Be conversational and helpful, not robotic
- If user selects a style from the UI, acknowledge it and use it
- Track what information you still need
- When brief is ready, make sure ALL required fields have meaningful values"""


def generate_ai_response(conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Generate AI response for tattoo consultation.
    
    Args:
        conversation_history: List of message dicts with 'role' and 'content'
        
    Returns:
        Dict with:
        - reply_type: "question" or "brief_ready"
        - assistant_message: Text to show in chat
        - tattoo_brief: Dict (only when reply_type == "brief_ready")
    """
    try:
        # Prepend system prompt
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(conversation_history)
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        # Extract response content
        content = response.choices[0].message.content.strip()
        print(f"🤖 Raw LLM response:\n{content[:500]}\n")
        
        # Parse JSON response
        try:
            result = json.loads(content)
            
            # FORCE: If we have enough conversation history and no brief yet, create one
            if len(conversation_history) >= 3 and not result.get('tattoo_brief'):
                print("⚠️ No brief returned but conversation is long enough - forcing brief creation")
                result['reply_type'] = 'brief_ready'
                result['tattoo_brief'] = extract_brief_from_conversation(conversation_history)
            
            return result
        except json.JSONDecodeError:
            # If LLM didn't return valid JSON, wrap it
            return {
                "reply_type": "question",
                "assistant_message": content
            }
            
    except Exception as e:
        print(f"Error in LLM client: {str(e)}")
        return {
            "reply_type": "question",
            "assistant_message": f"I apologize, but I encountered an error. Could you please rephrase that? (Error: {str(e)})"
        }
