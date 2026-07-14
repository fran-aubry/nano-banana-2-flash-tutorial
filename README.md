# AI Video Studio: Multi-Model Synergy with Gemini

This project demonstrates how to build an Interactive AI Video Studio by combining the ultra-fast image generation of **Nano Banana 2 Lite** with the high-fidelity multimodal video generation of **Gemini Omni Flash**.

## Overview

Generating high-quality AI videos often involves trial and error. This project uses a two-stage pipeline to optimize both speed and cost:
1. **Asset Sourcing (Sandbox Phase)**: Rapidly prototype keyframes using `gemini-3.1-flash-lite-image` (Nano Banana 2 Lite).
2. **Video Generation (Production Phase)**: Animate the selected keyframe with `gemini-omni-flash-preview` (Gemini Omni Flash).

## Project Structure

- **`generate_image.py`**: Script to generate images from text prompts using Nano Banana 2 Lite. You can specify the `ratio` parameter for different aspect ratios.
- **`text_to_video.py`**: Script to generate videos directly from text prompts using Gemini Omni Flash.
- **`image_to_video.py`**: Script to generate videos from a reference image and a text prompt using Gemini Omni Flash.

## Prerequisites

- Python 3.10+
- Google Gemini API Key

## Setup

1. Clone this repository or download the source code.
2. Install the required dependencies:
   ```bash
   pip install google-genai pillow python-dotenv streamlit
   ```
3. Create a `.env` file in the root directory and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## Usage

### Image Generation
Generate a fast reference image using Nano Banana 2 Lite:
```bash
python generate_image.py
```

### Text-to-Video
Generate a video directly from a text prompt:
```bash
python text_to_video.py
```
*(Make sure a `videos/` folder exists or modify the path in the script, as it saves the video to `videos/video.mp4`)*

### Image-to-Video
Animate an existing reference image:
```bash
python image_to_video.py
```
*(Make sure `images/beetle.png` exists or modify the path to your own image in the script)*

### Streamlit AI Video Studio UI
To run the interactive web application, use Streamlit:
```bash
streamlit run app.py
```

## Key Features

- **Lightning Fast Iteration**: Generate images in ~4 seconds for a fraction of a cent.
- **Multimodal Video**: Supply images and text jointly to create complex video sequences.
- **Format Control**: Specify aspect ratios (e.g., `16:9`, `9:16`, `1:1`) across both models for multi-platform output.
