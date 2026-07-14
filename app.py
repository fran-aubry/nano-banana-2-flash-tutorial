"""
Streamlit AI Video Studio tutorial application using the Gemini API.
Learn how to build a Python web app for AI video generation and conversational video editing
with Google GenAI, Gemini Omni Flash, and Gemini 3.1 Flash Lite.
"""
import base64
import io
import os
from dotenv import load_dotenv
from google import genai
from PIL import Image
import streamlit as st

import gemini_api
import utils

# Load environment variables
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Video Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- State Initialization ---
if "asset_blocks" not in st.session_state:
  st.session_state.asset_blocks = [{
      "id": 0,
      "image": None,
      "prompt": "",
      "source": None,
      "aspect_ratio": "1:1",
  }]
if "selected_asset_index" not in st.session_state:
  st.session_state.selected_asset_index = None
if "generated_video_bytes" not in st.session_state:
  st.session_state.generated_video_bytes = None
if "video_interaction" not in st.session_state:
  st.session_state.video_interaction = None

# --- Custom CSS for Styling ---
st.markdown(
    """
<style>
    .stButton>button { width: 100%; border-radius: 8px; font-weight: bold; }
    .st-emotion-cache-1v0mbdj > img { border-radius: 10px; }
    h1, h2, h3 { font-family: 'Inter', sans-serif; }
    .status-connected { color: #4CAF50; font-weight: bold; }
    .status-disconnected { color: #F44336; font-weight: bold; }
    /* Primary button green styling */
    div[data-testid="stBaseButton-primary"] button {
        background-color: #10B981 !important;
        border-color: #10B981 !important;
        color: white !important;
    }
    div[data-testid="stBaseButton-primary"] button:hover {
        background-color: #059669 !important;
        border-color: #059669 !important;
        color: white !important;
    }
    div[data-testid="stBaseButton-primary"] button:active {
        background-color: #047857 !important;
        border-color: #047857 !important;
        color: white !important;
    }
    /* Limit the video player and its container to a maximum width of 500px */
    div[data-testid="stVideo"] {
        max-width: 500px !important;
    }
    video {
        max-width: 500px !important;
        height: auto !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# --- Sidebar ---
with st.sidebar:
  st.title("⚙️ Settings & Status")

  env_api_key = os.getenv("GEMINI_API_KEY", "")
  st.markdown("### API Configuration")
  user_api_key = st.text_input(
      "Gemini API Key",
      value=env_api_key,
      type="password",
      help="Paste your API key here if it isn't set in your .env file.",
  )

  # Initialize client if key is available
  client = None
  if user_api_key:
    try:
      client = genai.Client(api_key=user_api_key)
      st.markdown(
          "<p class='status-connected'>✅ API Client Connected</p>",
          unsafe_allow_html=True,
      )
    except Exception as e:
      st.markdown(
          "<p class='status-disconnected'>❌ Connection Failed</p>",
          unsafe_allow_html=True,
      )
      st.error(f"Error initializing client: {str(e)}")
  else:
    st.markdown(
        "<p class='status-disconnected'>⚠️ API Key Required</p>",
        unsafe_allow_html=True,
    )

  st.divider()
  st.markdown("### 📊 Model Specs")
  st.markdown(
      "**Nano Banana 2 Lite**<br>`gemini-3.1-flash-lite-image`<br>Latency:"
      " ~4s<br>Cost: $0.034/img",
      unsafe_allow_html=True,
  )
  st.markdown(
      "<br>**Gemini Omni Flash**<br>`gemini-omni-flash-preview`<br>Cost:"
      " $0.10/sec",
      unsafe_allow_html=True,
  )

  st.divider()
  if st.button("Reset Session State", type="secondary"):
    st.session_state.asset_blocks = [{
        "id": 0,
        "image": None,
        "prompt": "",
        "source": None,
        "aspect_ratio": "1:1",
    }]
    st.session_state.selected_asset_index = None
    st.session_state.generated_video_bytes = None
    st.session_state.video_interaction = None
    st.rerun()

# --- Main Content ---
st.title("🎬 AI Video Studio")
st.markdown(
    "Upload product images or generate stylized concept assets on the fly, and"
    " turn them into high-quality videos using **Gemini Omni"
    " Flash**."
)
st.divider()

# --- Step 1: Asset Sourcing ---
st.header("Step 1: Asset Sourcing")


def image_to_base64(img):
  buffered = io.BytesIO()
  img.save(buffered, format="PNG")
  return base64.b64encode(buffered.getvalue()).decode()


cols_per_row = 3
num_blocks = len(st.session_state.asset_blocks)
total_slots = num_blocks + 1

for row_idx in range((total_slots + cols_per_row - 1) // cols_per_row):
  cols = st.columns(cols_per_row)
  for col_idx in range(cols_per_row):
    slot_idx = row_idx * cols_per_row + col_idx

    with cols[col_idx]:
      if slot_idx < num_blocks:
        block = st.session_state.asset_blocks[slot_idx]

        if block["image"]:
          img_b64 = image_to_base64(block["image"])
          st.markdown(
              f"""
                        <div style="border: 2px solid #ddd; border-radius: 8px; height: 300px; display: flex; align-items: center; justify-content: center; background-color: #fafafa; overflow: hidden; margin-bottom: 10px;">
                            <img src="data:image/png;base64,{img_b64}" style="width: 100%; height: 100%; object-fit: contain;">
                        </div>
                        """,
              unsafe_allow_html=True,
          )
        else:
          st.markdown(
              """
                        <div style="border: 2px solid #ddd; border-radius: 8px; height: 300px; display: flex; align-items: center; justify-content: center; background-color: #fafafa; margin-bottom: 10px;">
                            <h4 style="color: #666; margin: 0;">Image preview</h4>
                        </div>
                        """,
              unsafe_allow_html=True,
          )

        uploaded_file = st.file_uploader(
            "Select File",
            type=["png", "jpg", "jpeg"],
            label_visibility="collapsed",
            key=f"upload_{block['id']}",
        )
        if uploaded_file and (
            f"last_upload_{block['id']}" not in st.session_state
            or st.session_state[f"last_upload_{block['id']}"]
            != uploaded_file.file_id
        ):
          try:
            img = Image.open(uploaded_file).convert("RGB")
            st.session_state.asset_blocks[slot_idx]["image"] = img
            st.session_state.asset_blocks[slot_idx]["source"] = "uploaded"
            st.session_state[f"last_upload_{block['id']}"] = (
                uploaded_file.file_id
            )
            st.rerun()
          except Exception as e:
            st.error(f"Failed to process image: {e}")

        prompt_val = st.text_area(
            "Prompt",
            value=block["prompt"],
            placeholder="Prompt...",
            label_visibility="collapsed",
            key=f"prompt_{block['id']}",
        )
        if prompt_val != block["prompt"]:
          st.session_state.asset_blocks[slot_idx]["prompt"] = prompt_val

        # Image Aspect Ratio Selector
        aspect_ratio_options = ["1:1", "3:2", "2:3", "4:3", "3:4", "5:4", "4:5", "16:9", "9:16", "21:9", "1:4", "4:1", "1:8", "8:1"]
        current_aspect = block.get("aspect_ratio", "1:1")
        if current_aspect not in aspect_ratio_options:
          current_aspect = "1:1"
        aspect_idx = aspect_ratio_options.index(current_aspect)
        
        aspect_val = st.selectbox(
            "Aspect Ratio",
            options=aspect_ratio_options,
            index=aspect_idx,
            key=f"aspect_{block['id']}",
        )
        if aspect_val != block.get("aspect_ratio"):
          st.session_state.asset_blocks[slot_idx]["aspect_ratio"] = aspect_val

        button_label = "EDIT" if block["image"] is not None else "GENERATE"
        if st.button(
            button_label,
            use_container_width=True,
            type="secondary",
            key=f"gen_{block['id']}",
        ):
          if not client:
            st.error("API Key required.")
          elif not prompt_val.strip():
            st.warning("Provide a prompt.")
          else:
            with st.spinner(f"{button_label.capitalize()}ing..."):
              try:
                if block["image"] is not None:
                  img = gemini_api.edit_image(
                      client,
                      block["image"],
                      prompt_val,
                      aspect_ratio=st.session_state.asset_blocks[slot_idx].get("aspect_ratio", "1:1")
                  )
                else:
                  img = gemini_api.generate_image(
                      client, 
                      prompt_val, 
                      aspect_ratio=st.session_state.asset_blocks[slot_idx].get("aspect_ratio", "1:1")
                  )
                if img:
                  utils.save_image(img, block['id'])
                  st.session_state.asset_blocks[slot_idx]["image"] = img
                  st.session_state.asset_blocks[slot_idx]["source"] = (
                      "generated"
                  )
                  st.rerun()
                else:
                  st.error("No image returned.")
              except Exception as e:
                st.error(f"Error: {e}")

        # Delete button to remove this image
        if st.button(
            "🗑️ Delete Image",
            key=f"del_{block['id']}",
            type="secondary",
            use_container_width=True,
        ):
          st.session_state.asset_blocks.pop(slot_idx)
          st.rerun()

      elif slot_idx == num_blocks:
        if st.button(
            "➕ Add New Image", key="add_block", use_container_width=True
        ):
          new_id = (
              max([b["id"] for b in st.session_state.asset_blocks]) + 1
              if st.session_state.asset_blocks
              else 0
          )
          st.session_state.asset_blocks.append({
              "id": new_id,
              "image": None,
              "prompt": "",
              "source": None,
              "aspect_ratio": "1:1",
          })
          st.rerun()
      else:
        pass

valid_images = [
    b["image"] for b in st.session_state.asset_blocks if b["image"] is not None
]
if not valid_images:
  st.warning(
      "Please provide at least one valid image above to"
      " anchor the video generation."
  )

st.divider()

# --- Step 2: Video Generation ---
st.header("Step 2: Video Generation")
st.markdown("Bring your selected asset to life using **Gemini Omni Flash**.")

animation_prompt = st.text_area(
    "Animation & Camera Prompt",
    value="",
)

aspect_ratio = st.selectbox("Aspect Ratio", options=["16:9", "9:16"], index=0)

video_button_label = "Edit Video" if st.session_state.generated_video_bytes is not None else "Generate Video"

if st.button(
    video_button_label, type="primary", use_container_width=True
):
  if not client:
    st.error("Please provide a valid Gemini API Key in the sidebar.")
  elif not valid_images and video_button_label == "Generate Video":
    st.error("You must have at least one image first.")
  elif not animation_prompt.strip():
    st.error("Please provide an animation prompt.")
  else:
    with st.spinner(
        f"{video_button_label}... This takes a few moments."
    ):
      try:
        if video_button_label == "Edit Video" and st.session_state.video_interaction:
            # We assume interaction object has a name attribute for previous_interaction_id
            interaction_id = getattr(st.session_state.video_interaction, 'name', None)
            if not interaction_id:
                # Fallback to id if name is not present
                interaction_id = getattr(st.session_state.video_interaction, 'id', None)
            interaction = gemini_api.edit_video(
                client, animation_prompt, interaction_id
            )
        else:
            interaction = gemini_api.generate_video(
                client, valid_images, animation_prompt, aspect_ratio
            )

        # 4. Decode the inline base64 video output
        if (
            interaction
            and hasattr(interaction, "output_video")
            and interaction.output_video
        ):
          video_bytes = base64.b64decode(interaction.output_video.data)
          utils.save_video(video_bytes, is_edit=(video_button_label == "Edit Video"))
          st.session_state.generated_video_bytes = video_bytes
          st.session_state.video_interaction = interaction
          st.success("Video successfully generated!")
          st.rerun()
        else:
          st.error("No video was returned from the Interactions API.")
      except Exception as e:
        st.error(f"Error {video_button_label.lower()}: {e}")

# Display Video
if st.session_state.generated_video_bytes:
  st.video(st.session_state.generated_video_bytes)