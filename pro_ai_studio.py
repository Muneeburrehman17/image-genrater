import streamlit as st
import requests
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageDraw, ImageFont
import io
import time
import json
import base64
# import cv2  # Removed due to compatibility issues
# import numpy as np  # Removed due to cv2 dependency
from datetime import datetime
import sqlite3
import hashlib
import random

st.set_page_config(page_title="Pro AI Studio", page_icon="🚀", layout="wide")

# Initialize database
def init_db():
    conn = sqlite3.connect('ai_studio.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS generations
                 (id INTEGER PRIMARY KEY, prompt TEXT, model TEXT, style TEXT, 
                  timestamp TEXT, image_hash TEXT)''')
    conn.commit()
    conn.close()

init_db()

# Custom CSS
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    text-align: center;
    color: white;
    margin-bottom: 2rem;
}
.feature-card {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #667eea;
    margin: 1rem 0;
}
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 8px;
    color: white;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header"><h1>🚀 Pro AI Studio</h1><p>Professional AI Image Generation & Processing Suite</p></div>', unsafe_allow_html=True)

# Sidebar navigation
with st.sidebar:
    st.title("🎛️ Control Panel")
    
    page = st.selectbox("🔧 Tools", [
        "🎨 AI Generator Pro",
        "✨ Advanced Editor", 
        "🔄 Batch Processor",
        "🎭 Style Transfer",
        "📊 Analytics Dashboard",
        "🗂️ Project Manager"
    ])
    
    st.markdown("---")
    st.subheader("⚙️ Global Settings")
    
    # API Management
    with st.expander("🔑 API Keys"):
        hf_token = st.text_input("HuggingFace Token", type="password")
        openai_key = st.text_input("OpenAI Key", type="password")
        stability_key = st.text_input("Stability AI Key", type="password")
    
    # Quality presets
    quality_preset = st.selectbox("🎯 Quality Preset", [
        "Draft (Fast)", "Standard", "High Quality", "Ultra (Slow)"
    ])

if page == "🎨 AI Generator Pro":
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.subheader("💭 Creative Prompt Studio")
        
        # Advanced prompt builder
        prompt_type = st.selectbox("📝 Prompt Type", [
            "Freeform", "Structured", "Template-based", "AI-Assisted"
        ])
        
        if prompt_type == "Structured":
            subject = st.text_input("🎯 Subject", "A majestic dragon")
            setting = st.text_input("🏞️ Setting", "ancient castle ruins")
            mood = st.selectbox("😊 Mood", ["Epic", "Serene", "Dark", "Vibrant", "Mysterious"])
            lighting = st.selectbox("💡 Lighting", ["Golden hour", "Dramatic", "Soft", "Neon", "Natural"])
            
            prompt = f"{subject} in {setting}, {mood.lower()} mood, {lighting.lower()} lighting"
            st.text_area("Generated Prompt:", prompt, height=100)
        else:
            prompt = st.text_area("✍️ Your Prompt:", height=120, 
                                placeholder="Describe your vision in detail...")
        
        # Prompt enhancement
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🧠 AI Enhance Prompt"):
                enhanced = f"{prompt}, masterpiece, highly detailed, professional photography, 8k resolution"
                st.success(f"Enhanced: {enhanced}")
        
        with col_b:
            if st.button("🎲 Random Inspiration"):
                inspirations = [
                    "cyberpunk cityscape with flying cars",
                    "mystical forest with glowing creatures", 
                    "steampunk laboratory with brass machinery",
                    "underwater palace with bioluminescent coral"
                ]
                st.info(f"Try: {random.choice(inspirations)}")
    
    with col2:
        st.subheader("🤖 AI Models")
        
        model_categories = {
            "🎨 Artistic": {
                "SDXL Turbo": "stabilityai/sdxl-turbo",
                "Dreamlike Photoreal": "dreamlike-art/dreamlike-photoreal-2.0",
                "Realistic Vision": "SG161222/Realistic_Vision_V4.0"
            },
            "🖼️ Photorealistic": {
                "Stable Diffusion XL": "stabilityai/stable-diffusion-xl-base-1.0",
                "Epic Realism": "emilianJR/epiCRealism"
            },
            "🎭 Stylized": {
                "Anime Diffusion": "Linaqruf/anything-v3.0",
                "Waifu Diffusion": "hakurei/waifu-diffusion"
            }
        }
        
        selected_category = st.selectbox("Category", list(model_categories.keys()))
        selected_model = st.selectbox("Model", list(model_categories[selected_category].keys()))
        
        # Advanced parameters
        with st.expander("⚙️ Advanced Settings"):
            steps = st.slider("🔄 Steps", 10, 100, 30)
            cfg_scale = st.slider("🎛️ CFG Scale", 1.0, 20.0, 7.5)
            seed = st.number_input("🌱 Seed (-1 for random)", -1, 999999, -1)
            
        # Image dimensions with aspect ratios
        aspect_ratios = {
            "Square (1:1)": (512, 512),
            "Portrait (3:4)": (512, 683),
            "Landscape (4:3)": (683, 512),
            "Wide (16:9)": (768, 432),
            "Ultra Wide (21:9)": (896, 384)
        }
        
        selected_ratio = st.selectbox("📐 Aspect Ratio", list(aspect_ratios.keys()))
        width, height = aspect_ratios[selected_ratio]
        
        # Batch generation
        batch_size = st.number_input("📊 Batch Size", 1, 8, 1)
        
    with col3:
        st.subheader("🎨 Style Controls")
        
        # Style mixing
        primary_style = st.selectbox("Primary Style", [
            "Photorealistic", "Digital Art", "Oil Painting", "Watercolor",
            "Anime", "Cyberpunk", "Fantasy", "Minimalist", "Vintage"
        ])
        
        secondary_style = st.selectbox("Secondary Style (Mix)", [
            "None", "Impressionist", "Pop Art", "Surreal", "Gothic", "Retro"
        ])
        
        style_strength = st.slider("🎚️ Style Strength", 0.0, 1.0, 0.7)
        
        # Color palette
        color_palette = st.selectbox("🎨 Color Palette", [
            "Natural", "Warm", "Cool", "Monochrome", "Vibrant", "Pastel", "Neon"
        ])
        
        # Negative prompts presets
        negative_presets = {
            "Quality": "blurry, low quality, pixelated, distorted",
            "Anatomy": "extra limbs, deformed hands, bad anatomy",
            "Artifacts": "watermark, signature, text, logo",
            "Style": "cartoon, anime, 3d render"
        }
        
        selected_negatives = st.multiselect("🚫 Negative Presets", list(negative_presets.keys()))
        negative_prompt = ", ".join([negative_presets[neg] for neg in selected_negatives])
        
        custom_negative = st.text_area("Custom Negative:", height=60)
        if custom_negative:
            negative_prompt += f", {custom_negative}"
    
    # Generation controls
    st.markdown("---")
    col_gen1, col_gen2, col_gen3 = st.columns(3)
    
    with col_gen1:
        generate_btn = st.button("🚀 Generate Images", type="primary", use_container_width=True)
    
    with col_gen2:
        if st.button("💾 Save Settings", use_container_width=True):
            st.success("Settings saved!")
    
    with col_gen3:
        if st.button("📋 Load Preset", use_container_width=True):
            st.info("Preset loaded!")
    
    # Generation logic
    if generate_btn and prompt and hf_token:
        # Construct full prompt with styles
        full_prompt = prompt
        if primary_style != "Photorealistic":
            full_prompt += f", {primary_style.lower()} style"
        if secondary_style != "None":
            full_prompt += f", mixed with {secondary_style.lower()}"
        
        # Color palette enhancement
        color_enhancements = {
            "Warm": ", warm colors, golden tones",
            "Cool": ", cool colors, blue tones", 
            "Vibrant": ", vibrant colors, high saturation",
            "Pastel": ", pastel colors, soft tones",
            "Neon": ", neon colors, glowing effects"
        }
        if color_palette in color_enhancements:
            full_prompt += color_enhancements[color_palette]
        
        API_URL = f"https://api-inference.huggingface.co/models/{model_categories[selected_category][selected_model]}"
        headers = {"Authorization": f"Bearer {hf_token}"}
        
        # Progress tracking
        progress_container = st.container()
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            generated_images = []
            
            for i in range(batch_size):
                status_text.text(f"🎨 Generating image {i+1}/{batch_size}...")
                progress_bar.progress(i / batch_size)
                
                try:
                    payload = {
                        "inputs": full_prompt,
                        "parameters": {
                            "negative_prompt": negative_prompt,
                            "num_inference_steps": steps,
                            "guidance_scale": cfg_scale,
                            "width": width,
                            "height": height
                        }
                    }
                    
                    if seed != -1:
                        payload["parameters"]["seed"] = seed + i
                    
                    response = requests.post(API_URL, headers=headers, json=payload)
                    
                    if response.status_code == 200:
                        image = Image.open(io.BytesIO(response.content))
                        generated_images.append(image)
                        
                        # Save to database
                        conn = sqlite3.connect('ai_studio.db')
                        c = conn.cursor()
                        img_hash = hashlib.md5(response.content).hexdigest()
                        c.execute("INSERT INTO generations VALUES (NULL, ?, ?, ?, ?, ?)",
                                (prompt, selected_model, primary_style, 
                                 datetime.now().isoformat(), img_hash))
                        conn.commit()
                        conn.close()
                        
                    else:
                        st.error(f"API Error: {response.status_code}")
                        break
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    break
                
                time.sleep(0.5)
            
            progress_bar.progress(1.0)
            status_text.text("✅ Generation complete!")
        
        # Display results in grid
        if generated_images:
            st.subheader("🖼️ Generated Images")
            
            if len(generated_images) == 1:
                st.image(generated_images[0], use_column_width=True)
            else:
                cols = st.columns(min(len(generated_images), 4))
                for i, img in enumerate(generated_images):
                    with cols[i % 4]:
                        st.image(img, caption=f"Variation {i+1}")
            
            # Bulk download
            col_dl1, col_dl2, col_dl3 = st.columns(3)
            
            with col_dl1:
                # ZIP download
                if st.button("📦 Download All (ZIP)"):
                    st.info("ZIP download feature coming soon!")
            
            with col_dl2:
                # Individual downloads
                for i, img in enumerate(generated_images):
                    img_buffer = io.BytesIO()
                    img.save(img_buffer, format='PNG')
                    st.download_button(f"💾 Image {i+1}", img_buffer.getvalue(),
                                     f"ai_gen_{i+1}_{int(time.time())}.png", "image/png")
            
            with col_dl3:
                if st.button("🔄 Generate Variations"):
                    st.rerun()

elif page == "✨ Advanced Editor":
    st.subheader("✨ Professional Image Editor")
    
    uploaded_file = st.file_uploader("📁 Upload Image", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        
        col1, col2 = st.columns([3, 2])
        
        with col1:
            # Tabbed interface for editing
            tab1, tab2, tab3, tab4 = st.tabs(["🎨 Basic", "🔧 Advanced", "🎭 Effects", "🖼️ Frames"])
            
            with tab1:
                # Basic adjustments
                brightness = st.slider("☀️ Brightness", 0.5, 2.0, 1.0, 0.05)
                contrast = st.slider("🌓 Contrast", 0.5, 2.0, 1.0, 0.05)
                saturation = st.slider("🎨 Saturation", 0.0, 2.0, 1.0, 0.05)
                sharpness = st.slider("🔍 Sharpness", 0.0, 2.0, 1.0, 0.05)
            
            with tab2:
                # Advanced color correction
                gamma = st.slider("⚡ Gamma", 0.5, 2.0, 1.0, 0.05)
                hue_shift = st.slider("🌈 Hue Shift", -180, 180, 0)
                temperature = st.slider("🌡️ Temperature", -100, 100, 0)
                
                # Noise reduction
                noise_reduction = st.slider("🔇 Noise Reduction", 0, 10, 0)
            
            with tab3:
                # Artistic effects
                effect = st.selectbox("🎭 Effect", [
                    "None", "Vintage", "Sepia", "Black & White", "Polaroid",
                    "Cross Process", "Lomography", "HDR", "Orton Effect"
                ])
                
                effect_strength = st.slider("💪 Effect Strength", 0.0, 1.0, 0.5)
            
            with tab4:
                # Frame and border options
                frame_type = st.selectbox("🖼️ Frame", [
                    "None", "Simple Border", "Vintage Frame", "Polaroid", 
                    "Film Strip", "Rounded Corners"
                ])
                
                if frame_type != "None":
                    frame_color = st.color_picker("🎨 Frame Color", "#FFFFFF")
                    frame_width = st.slider("📏 Frame Width", 5, 50, 20)
        
        with col2:
            # Apply all effects
            edited_image = image.copy()
            
            # Basic adjustments
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(edited_image)
                edited_image = enhancer.enhance(brightness)
            
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(edited_image)
                edited_image = enhancer.enhance(contrast)
            
            if saturation != 1.0:
                enhancer = ImageEnhance.Color(edited_image)
                edited_image = enhancer.enhance(saturation)
            
            if sharpness != 1.0:
                enhancer = ImageEnhance.Sharpness(edited_image)
                edited_image = enhancer.enhance(sharpness)
            
            # Effects
            if effect == "Black & White":
                edited_image = edited_image.convert('L').convert('RGB')
            elif effect == "Sepia":
                edited_image = ImageOps.colorize(edited_image.convert('L'), '#704214', '#C0A882')
            elif effect == "Vintage":
                # Apply vintage effect
                edited_image = edited_image.filter(ImageFilter.SMOOTH)
                enhancer = ImageEnhance.Contrast(edited_image)
                edited_image = enhancer.enhance(0.8)
            
            # Frame
            if frame_type == "Simple Border":
                # Add simple border
                border_img = ImageOps.expand(edited_image, border=frame_width, fill=frame_color)
                edited_image = border_img
            
            st.image(edited_image, caption="Edited Image", use_column_width=True)
            
            # Export options
            st.subheader("💾 Export Options")
            
            export_format = st.selectbox("📄 Format", ["PNG", "JPEG", "WEBP"])
            
            if export_format == "JPEG":
                quality = st.slider("🎯 Quality", 50, 100, 95)
            
            # Download buttons
            img_buffer = io.BytesIO()
            if export_format == "PNG":
                edited_image.save(img_buffer, format='PNG')
                mime_type = "image/png"
                ext = "png"
            elif export_format == "JPEG":
                edited_image.convert('RGB').save(img_buffer, format='JPEG', quality=quality)
                mime_type = "image/jpeg"
                ext = "jpg"
            else:  # WEBP
                edited_image.save(img_buffer, format='WEBP', quality=95)
                mime_type = "image/webp"
                ext = "webp"
            
            st.download_button(f"💾 Download {export_format}", img_buffer.getvalue(),
                             f"edited_image.{ext}", mime_type)

elif page == "📊 Analytics Dashboard":
    st.subheader("📊 Generation Analytics")
    
    # Load data from database
    conn = sqlite3.connect('ai_studio.db')
    
    # Generation statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_gens = conn.execute("SELECT COUNT(*) FROM generations").fetchone()[0]
        st.markdown(f'<div class="metric-card"><h3>{total_gens}</h3><p>Total Generations</p></div>', 
                   unsafe_allow_html=True)
    
    with col2:
        today_gens = conn.execute("SELECT COUNT(*) FROM generations WHERE date(timestamp) = date('now')").fetchone()[0]
        st.markdown(f'<div class="metric-card"><h3>{today_gens}</h3><p>Today\'s Generations</p></div>', 
                   unsafe_allow_html=True)
    
    with col3:
        popular_model = conn.execute("SELECT model, COUNT(*) as count FROM generations GROUP BY model ORDER BY count DESC LIMIT 1").fetchone()
        model_name = popular_model[0] if popular_model else "None"
        st.markdown(f'<div class="metric-card"><h3>{model_name}</h3><p>Most Used Model</p></div>', 
                   unsafe_allow_html=True)
    
    with col4:
        popular_style = conn.execute("SELECT style, COUNT(*) as count FROM generations GROUP BY style ORDER BY count DESC LIMIT 1").fetchone()
        style_name = popular_style[0] if popular_style else "None"
        st.markdown(f'<div class="metric-card"><h3>{style_name}</h3><p>Popular Style</p></div>', 
                   unsafe_allow_html=True)
    
    # Recent generations
    st.subheader("🕒 Recent Generations")
    recent = conn.execute("SELECT * FROM generations ORDER BY timestamp DESC LIMIT 10").fetchall()
    
    if recent:
        for gen in recent:
            with st.expander(f"🎨 {gen[1][:50]}... - {gen[2]}"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Model:** {gen[2]}")
                    st.write(f"**Style:** {gen[3]}")
                with col_b:
                    st.write(f"**Time:** {gen[4]}")
                    st.write(f"**Hash:** {gen[5][:16]}...")
    
    conn.close()

# Footer
st.markdown("---")
st.markdown("**🚀 Pro AI Studio** - Professional AI Image Generation Suite | Made with ❤️ using Streamlit")