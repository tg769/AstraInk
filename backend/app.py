from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import config
from models import TattooBrief
from services import (
    generate_ai_response,
    generate_tattoo_image,
    save_reference_image,
    get_reference_image_url
)

app = Flask(__name__)

# Configure CORS
CORS(app, origins=[config.FRONTEND_URL])


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main conversation endpoint.
    
    Request body:
    {
        "messages": [{"role": "user"|"assistant", "content": "..."}],
        "selected_style": "optional",
        "reference_image_id": "optional"
    }
    
    Response:
    {
        "reply_type": "question" | "brief_ready",
        "assistant_message": "string",
        "tattoo_brief": {...} // only if brief_ready
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'messages' not in data:
            return jsonify({"error": "Missing messages in request"}), 400
        
        messages = data['messages']
        selected_style = data.get('selected_style')
        reference_image_id = data.get('reference_image_id')
        
        # Build conversation history
        conversation_history = []
        
        # Add context about selected style if provided
        if selected_style:
            style_note = f"Note: User has selected '{selected_style}' as their preferred style from the UI."
            conversation_history.append({
                "role": "system",
                "content": style_note
            })
        
        # Add context about reference image if provided
        if reference_image_id:
            ref_note = f"Note: User has uploaded a reference image (ID: {reference_image_id})."
            conversation_history.append({
                "role": "system",
                "content": ref_note
            })
        
        # Add user messages
        conversation_history.extend(messages)
        
        # Generate AI response
        response = generate_ai_response(conversation_history)
        
        # DEBUG: Log what the LLM returned
        print(f"🔍 LLM Response - reply_type: {response.get('reply_type')}")
        print(f"🔍 Has tattoo_brief: {bool(response.get('tattoo_brief'))}")
        if response.get('tattoo_brief'):
            print(f"🔍 Tattoo brief concept: {response.get('tattoo_brief', {}).get('concept', 'N/A')}")
        
        # FORCE FIX: If LLM returned a brief but didn't set reply_type correctly, fix it
        if response.get('tattoo_brief') and response.get('reply_type') != 'brief_ready':
            print(f"⚠️ FIXING: LLM returned brief but reply_type was '{response.get('reply_type')}' - forcing to 'brief_ready'")
            response['reply_type'] = 'brief_ready'
        
        # If brief is ready and reference image was used, update the brief
        if response.get('reply_type') == 'brief_ready' and reference_image_id:
            tattoo_brief = response.get('tattoo_brief', {})
            tattoo_brief['reference_image_used'] = True
            tattoo_brief['reference_image_id'] = reference_image_id
            response['tattoo_brief'] = tattoo_brief
        
        # SAFETY: Remove any JSON code blocks from assistant_message
        assistant_msg = response.get('assistant_message', '')
        if '```' in assistant_msg or '"reply_type"' in assistant_msg or '"tattoo_brief"' in assistant_msg:
            # LLM leaked JSON - extract just the friendly part
            lines = assistant_msg.split('\n')
            clean_lines = []
            in_code_block = False
            for line in lines:
                if '```' in line:
                    in_code_block = not in_code_block
                    continue
                if not in_code_block and not line.strip().startswith('"') and not line.strip().startswith('{') and not line.strip().startswith('}'):
                    clean_lines.append(line)
            response['assistant_message'] = '\n'.join(clean_lines).strip()
            
            # If we removed too much, use a default friendly message
            if len(response['assistant_message']) < 20 and response.get('reply_type') == 'brief_ready':
                brief = response.get('tattoo_brief', {})
                response['assistant_message'] = f"""Perfect! Here's your design summary:

✨ Style: {brief.get('style', 'Custom')}
📏 Size: {brief.get('size', 'Medium')}
📍 Placement: {brief.get('placement', 'TBD')}
🎨 Details: {brief.get('detail_level', 'Moderate')} detail, {brief.get('color', 'black only')}
✍️ Text: {brief.get('text_content', 'None') if brief.get('has_text') else 'None'}

Generating your design now..."""

        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"Error in /api/chat: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/generate-image', methods=['POST'])
def generate_image():
    """
    Generate tattoo image from brief.
    
    Request body:
    {
        "tattoo_brief": {...},
        "reference_image_id": "optional"
    }
    
    Response:
    {
        "image_url": "https://..."
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'tattoo_brief' not in data:
            return jsonify({"error": "Missing tattoo_brief in request"}), 400
        
        brief_data = data['tattoo_brief']
        reference_image_id = data.get('reference_image_id')
        
        # Convert to TattooBrief object
        tattoo_brief = TattooBrief.from_llm_json(brief_data)
        
        # Generate prompt
        prompt = tattoo_brief.to_prompt()
        
        print(f"Generated prompt: {prompt}")
        
        # Get reference image URL if provided
        reference_image_url = None
        if reference_image_id:
            try:
                reference_image_url = get_reference_image_url(reference_image_id)
                # Convert to full URL if needed
                if reference_image_url.startswith('/'):
                    reference_image_url = f"http://localhost:{config.BACKEND_PORT}{reference_image_url}"
            except FileNotFoundError:
                print(f"Warning: Reference image not found: {reference_image_id}")
        
        # Generate image
        image_url = generate_tattoo_image(prompt, reference_image_url)
        
        return jsonify({"image_url": image_url}), 200
        
    except Exception as e:
        print(f"Error in /api/generate-image: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/upload-reference', methods=['POST'])
def upload_reference():
    """
    Upload reference image.
    
    Response:
    {
        "reference_image_id": "string",
        "reference_image_url": "string"
    }
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        
        # Save the file
        reference_image_id, reference_image_url = save_reference_image(file)
        
        # Convert relative URL to full URL
        full_url = f"http://localhost:{config.BACKEND_PORT}{reference_image_url}"
        
        return jsonify({
            "reference_image_id": reference_image_id,
            "reference_image_url": full_url
        }), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        print(f"Error in /api/upload-reference: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/uploads/<path:filename>', methods=['GET'])
def serve_upload(filename):
    """Serve uploaded files."""
    return send_from_directory(config.UPLOAD_DIR, filename)


if __name__ == '__main__':
    print(f"Starting AstraInk backend on port {config.BACKEND_PORT}")
    print(f"CORS enabled for: {config.FRONTEND_URL}")
    print(f"Upload directory: {config.UPLOAD_DIR}")
    
    app.run(
        host='0.0.0.0',
        port=config.BACKEND_PORT,
        debug=True
    )
