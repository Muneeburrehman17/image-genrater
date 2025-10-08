import streamlit as st
import requests
from PIL import Image
import io

st.set_page_config(page_title="AI Image Generator", page_icon="🎨", layout="wide")

st.title("🎨 AI Image Generator")
st.write("Enter a text prompt to generate an AI image")

# Input for text prompt
prompt = st.text_input("Enter your image prompt:", placeholder="A beautiful sunset over mountains")

# Generate button
if st.button("Generate Image", type="primary"):
    if prompt:
        with st.spinner("Generating image..."):
            try:
                # Using Hugging Face API for image generation
                API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
                
                # You need to get your API token from huggingface.co
                headers = {"Authorization": "Bearer YOUR_HUGGINGFACE_TOKEN"}
                
                def query(payload):
                    response = requests.post(API_URL, headers=headers, json=payload)
                    return response.content
                
                image_bytes = query({"inputs": prompt})
                image = Image.open(io.BytesIO(image_bytes))
                
                # Display the generated image
                st.image(image, caption=f"Generated image for: {prompt}", use_column_width=True)
                
                # Download button
                img_buffer = io.BytesIO()
                image.save(img_buffer, format='PNG')
                st.download_button(
                    label="Download Image",
                    data=img_buffer.getvalue(),
                    file_name=f"generated_image_{prompt[:20]}.png",
                    mime="image/png"
                )
                
            except Exception as e:
                st.error(f"Error generating image: {str(e)}")
                st.info("Please make sure you have added your Hugging Face API token")
    else:
        st.warning("Please enter a prompt first!")

# Instructions
with st.expander("How to use"):
    st.write("""
    1. Get a free API token from huggingface.co
    2. Replace 'YOUR_HUGGINGFACE_TOKEN' in the code with your actual token
    3. Enter a descriptive text prompt
    4. Click 'Generate Image' button
    5. Download your generated image
    """)