import streamlit as st
import requests
from PIL import Image, ImageEnhance, ImageFilter
import io
import time
import json

# Custom CSS
st.markdown("""
<style>
.main-header {font-size: 3rem; text-align: center; color: #FF6B6B; margin-bottom: 2rem;}
.sub-header {font-size: 1.2rem; text-align: center; color: #4ECDC4; margin-bottom: 2rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🎨 Advanced AI Image Generator</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Create stunning AI-generated images with advanced controls</p>', unsafe_allow_html=True)

# Sidebar for advanced options
with st.sidebar:
    st.header("🛠️ Advanced Settings")
    
    # Model selection
    model_options = {
        "Stable Diffusion XL": "stabilityai/stable-diffusion-xl-base-1.0",
        "Stable Diffusion 2.1": "stabilityai/stable-diffusion-2-1",
        "Dreamlike Photoreal": "dreamlike-art/dreamlike-photoreal-2.0"
    }
    selected_model = st.selectbox("🤖 AI Model", list(model_options.keys()))
    
    # Style presets
    style_presets = {
        "None": "",
        "Photorealistic": ", photorealistic, high quality, detailed",
        "Digital Art": ", digital art, concept art, trending on artstation",
        "Oil Painting": ", oil painting, classical art style",
        "Anime Style": ", anime style, manga, japanese art",
        "Cyberpunk": ", cyberpunk, neon lights, futuristic",
        "Fantasy": ", fantasy art, magical, ethereal"
    }
    selected_style = st.selectbox("🎨 Art Style", list(style_presets.keys()))
    
    # Image dimensions
    dimensions = st.selectbox("📐 Image Size", ["512x512", "768x768", "1024x1024"])
    
    # Quality settings
    quality = st.slider("✨ Quality Enhancement", 0, 100, 50)
    
    # Negative prompt
    negative_prompt = st.text_area("🚫 Negative Prompt", placeholder="blurry, low quality, distorted")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Prompt input with suggestions
    st.subheader("💭 Your Creative Prompt")
    prompt = st.text_area("Describe your image:", height=100, placeholder="A majestic dragon soaring through storm clouds")
    
    # Quick prompt suggestions
    st.write("💡 **Quick Ideas:**")
    suggestions = [
        "Cyberpunk city at night", "Magical forest with glowing mushrooms", 
        "Steampunk robot portrait", "Abstract cosmic landscape"
    ]
    
    cols = st.columns(4)
    for i, suggestion in enumerate(suggestions):
        if cols[i].button(suggestion, key=f"suggest_{i}"):
            prompt = suggestion
            st.rerun()

with col2:
    st.subheader("🎯 Generation Controls")
    
    # API Token input
    api_token = st.text_input("🔑 HuggingFace Token", type="password", help="Get from huggingface.co")
    
    # Generate button
    generate_btn = st.button("🚀 Generate Image", type="primary", use_container_width=True)
    
    # Batch generation
    batch_count = st.number_input("📊 Generate Multiple", 1, 4, 1)

# Image generation logic
if generate_btn:
    if not prompt:
        st.warning("Please enter a prompt!")
    elif not api_token:
        st.warning("Please enter your HuggingFace API token!")
    else:
        # Construct full prompt
        full_prompt = prompt + style_presets[selected_style]
        if negative_prompt:
            full_prompt += f" | Negative: {negative_prompt}"
        
        API_URL = f"https://api-inference.huggingface.co/models/{model_options[selected_model]}"
        headers = {"Authorization": f"Bearer {api_token}"}
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        generated_images = []
        
        for i in range(batch_count):
            status_text.text(f"Generating image {i+1}/{batch_count}...")
            progress_bar.progress((i) / batch_count)
            
            try:
                payload = {"inputs": full_prompt}
                response = requests.post(API_URL, headers=headers, json=payload)
                
                if response.status_code == 200:
                    image = Image.open(io.BytesIO(response.content))
                    
                    # Apply quality enhancements
                    if quality > 50:
                        enhancer = ImageEnhance.Sharpness(image)
                        image = enhancer.enhance(1 + (quality-50)/100)
                        enhancer = ImageEnhance.Contrast(image)
                        image = enhancer.enhance(1 + (quality-50)/200)
                    
                    generated_images.append((image, full_prompt))
                else:
                    st.error(f"API Error: {response.status_code}")
                    break
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
                break
            
            time.sleep(1)  # Rate limiting
        
        progress_bar.progress(1.0)
        status_text.text("✅ Generation complete!")
        
        # Display results
        if generated_images:
            st.subheader("🖼️ Generated Images")
            
            if len(generated_images) == 1:
                image, used_prompt = generated_images[0]
                st.image(image, caption=f"Prompt: {used_prompt}", use_column_width=True)
                
                # Download and edit options
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    img_buffer = io.BytesIO()
                    image.save(img_buffer, format='PNG')
                    st.download_button("💾 Download PNG", img_buffer.getvalue(), 
                                     f"ai_image_{int(time.time())}.png", "image/png")
                
                with col2:
                    img_buffer_jpg = io.BytesIO()
                    image.convert('RGB').save(img_buffer_jpg, format='JPEG', quality=95)
                    st.download_button("💾 Download JPG", img_buffer_jpg.getvalue(), 
                                     f"ai_image_{int(time.time())}.jpg", "image/jpeg")
                
                with col3:
                    if st.button("🔄 Regenerate"):
                        st.rerun()
            
            else:
                # Grid layout for multiple images
                cols = st.columns(2)
                for i, (image, used_prompt) in enumerate(generated_images):
                    with cols[i % 2]:
                        st.image(image, caption=f"Variation {i+1}", use_column_width=True)
                        
                        img_buffer = io.BytesIO()
                        image.save(img_buffer, format='PNG')
                        st.download_button(f"💾 Download {i+1}", img_buffer.getvalue(), 
                                         f"ai_image_{i+1}_{int(time.time())}.png", "image/png", key=f"dl_{i}")

# Image history and gallery
if 'image_history' not in st.session_state:
    st.session_state.image_history = []

# Footer with tips
st.markdown("---")
st.subheader("💡 Pro Tips")
tips_cols = st.columns(3)

with tips_cols[0]:
    st.write("**🎨 Better Prompts:**")
    st.write("- Be specific and detailed")
    st.write("- Include art style keywords")
    st.write("- Mention lighting and mood")

with tips_cols[1]:
    st.write("**⚙️ Settings:**")
    st.write("- Try different models")
    st.write("- Use negative prompts")
    st.write("- Adjust quality slider")

with tips_cols[2]:
    st.write("**🚀 Advanced:**")
    st.write("- Generate multiple variations")
    st.write("- Combine different styles")
    st.write("- Experiment with dimensions")