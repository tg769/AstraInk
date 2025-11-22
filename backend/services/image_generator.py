import requests
import time
from typing import Optional
import config


def generate_tattoo_image(prompt: str, reference_image_url: Optional[str] = None) -> str:
    """
    Generate tattoo image using FLUX.1 via Replicate API.
    
    Args:
        prompt: Detailed prompt for image generation
        reference_image_url: Optional reference image URL
        
    Returns:
        URL of generated image
    """
    # Check if FLUX is configured
    if not config.FLUX_API_URL or not config.FLUX_API_KEY:
        print("⚠️ FLUX API not configured, returning placeholder")
        return "https://via.placeholder.com/1024x1024.png?text=Tattoo+Design+Placeholder"
    
    try:
        headers = {
            "Authorization": f"Bearer {config.FLUX_API_KEY}",
            "Content-Type": "application/json",
            "Prefer": "wait"
        }
        
        # Create prediction using Replicate API
        payload = {
            "version": "5599ed30703defd1d160a25a63321b4dec97101d98b4674bcc56e41f62f35637",
            "input": {
                "prompt": prompt,
                "num_outputs": 1,
                "aspect_ratio": "1:1",
                "output_format": "png",
                "output_quality": 90
            }
        }
        
        if reference_image_url:
            payload["input"]["image"] = reference_image_url
            payload["input"]["prompt_strength"] = 0.8
        
        print(f"🎨 Generating image with FLUX.1...")
        
        # Create prediction
        response = requests.post(
            config.FLUX_API_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        prediction = response.json()
        
        # If using Prefer: wait, the response might already have output
        if prediction.get("status") == "succeeded" and prediction.get("output"):
            image_url = prediction["output"][0] if isinstance(prediction["output"], list) else prediction["output"]
            print(f"✅ Image generated successfully!")
            return image_url
        
        # Otherwise, poll for completion
        prediction_id = prediction.get("id")
        if not prediction_id:
            raise Exception("No prediction ID returned")
        
        get_url = f"https://api.replicate.com/v1/predictions/{prediction_id}"
        max_attempts = 60
        
        for attempt in range(max_attempts):
            time.sleep(2)
            status_response = requests.get(get_url, headers=headers)
            status_response.raise_for_status()
            result = status_response.json()
            
            status = result.get("status")
            print(f"⏳ Status: {status} ({attempt + 1}/{max_attempts})")
            
            if status == "succeeded":
                output = result.get("output")
                if output:
                    image_url = output[0] if isinstance(output, list) else output
                    print(f"✅ Image generated successfully!")
                    return image_url
                else:
                    raise Exception("No output in successful prediction")
            elif status == "failed":
                error = result.get("error", "Unknown error")
                raise Exception(f"Generation failed: {error}")
            elif status in ["canceled", "cancelled"]:
                raise Exception("Generation was canceled")
        
        raise Exception("Generation timeout - took too long")
        
    except requests.exceptions.RequestException as e:
        error_msg = str(e)
        print(f"❌ FLUX API error: {error_msg}")
        if "402" in error_msg or "Payment Required" in error_msg:
            print("⚠️ Replicate account needs credits. Add payment method at https://replicate.com/account/billing")
            raise Exception("Replicate API requires payment. Please add credits to your account.")
        return "https://via.placeholder.com/1024x1024.png?text=API+Error"
    except Exception as e:
        print(f"❌ Image generation error: {str(e)}")
        raise e
