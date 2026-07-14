import io
from dotenv import load_dotenv
from google.genai import types
from PIL import Image
from google.genai import Client

# Load environment variables from the .env file
load_dotenv()

# Initialize the Gemini API client
client = Client()

def generate_image(client, prompt: str, ratio: str = "1:1") -> Image.Image | None:
    """
    Generates an AI image using the Nano Banana 2 Lite model via the Gemini API.
    """
    print(f"Generating AI image for prompt: '{prompt}'...")
    
    # 1. Call the Nano Banana 2 Lite model
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=[types.Modality.IMAGE],
            image_config=types.ImageConfig(aspect_ratio=ratio),
        ),
    )
    
    # 2. Extract and convert the generated image data
    if response and response.candidates:
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                # Load the bytes into a PIL Image and convert to RGB
                image = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                return image
                
    return None


if __name__ == "__main__":
        # Define our creative prompt for the AI model
        my_prompt = "A futuristic city skyline at sunset, cyberpunk style, highly detailed"
    
        # Generate the AI image
        result_image = generate_image(client, my_prompt)
        
        # Display the resulting image
        if result_image:
            print("AI Image generated successfully!")
            result_image.show()
        else:
            print("Failed to generate AI image.")

        client.close()