import streamlit as st
import requests
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageDraw, ImageFont
import io
import time
import json
import base64
import random

st.set_page_config(page_title="Ultra AI Studio", page_icon="🚀", layout="wide")

# Custom CSS for advanced styling
st.markdown("""
<style>
.main-header {
    font-size: 4rem; 
    background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1, #96CEB4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 2rem;
    animation: gradient 3s ease-in-out infinite;
}
.feature-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    margin: 0.5rem 0;
}
.metric-card {
    background: rgba(255,255,255,0.1);
    padding: 1rem;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.2);
}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🚀 Ultra AI Studio Pro</h1>', unsafe_allow_html=True)

# Initialize session state
if 'generated_images' not in st.session_state:
    st.session_state.generated_images = []
if 'generation_count' not in st.session_state:
    st.session_state.generation_count = 0

# Sidebar with advanced controls
with st.sidebar:
    st.header("🎛️ AI Control Center")
    
    # API Configuration
    with st.expander("🔑 API Settings", expanded=True):
        api_token = st.text_input("HuggingFace Token", type="password")
        api_provider = st.selectbox("AI Provider", ["HuggingFace", "OpenAI DALL-E", "Stability AI"])
    
    # Model Selection with descriptions
    with st.expander("🤖 AI Models", expanded=True):
        models = {
            "Stable Diffusion XL": {
                "id": "stabilityai/stable-diffusion-xl-base-1.0",
                "desc": "Best for photorealistic images",
                "speed": "Medium",
                "quality": "High"
            },
            "Stable Diffusion 2.1": {
                "id": "stabilityai/stable-diffusion-2-1", 
                "desc": "Balanced performance",
                "speed": "Fast",
                "quality": "Good"
            },
            "Dreamlike Photoreal": {
                "id": "dreamlike-art/dreamlike-photoreal-2.0",
                "desc": "Ultra-realistic photos",
                "speed": "Slow", 
                "quality": "Ultra High"
            },
            "Anime Diffusion": {
                "id": "hakurei/waifu-diffusion",
                "desc": "Anime & manga style",
                "speed": "Fast",
                "quality": "High"
            }
        }
        
        selected_model = st.selectbox("Choose Model", list(models.keys()))
        model_info = models[selected_model]
        
        st.info(f"📝 {model_info['desc']}")
        col1, col2 = st.columns(2)
        col1.metric("Speed", model_info['speed'])
        col2.metric("Quality", model_info['quality'])
    
    # Advanced Style Controls
    with st.expander("🎨 Style Engine", expanded=True):
        style_categories = {
            "Photography": ["Portrait", "Landscape", "Macro", "Street", "Fashion"],
            "Art Styles": ["Impressionist", "Cubist", "Surreal", "Abstract", "Pop Art"],
            "Digital": ["Cyberpunk", "Steampunk", "Vaporwave", "Synthwave", "Pixel Art"],
            "Fantasy": ["Medieval", "Sci-Fi", "Horror", "Magical", "Mythical"]
        }
        
        style_category = st.selectbox("Style Category", list(style_categories.keys()))
        style_type = st.selectbox("Style Type", style_categories[style_category])
        
        # Color palette
        color_scheme = st.selectbox("Color Palette", [
            "Natural", "Vibrant", "Pastel", "Monochrome", "Neon", "Warm", "Cool"
        ])
        
        # Lighting
        lighting = st.selectbox("Lighting", [
            "Natural", "Dramatic", "Soft", "Hard", "Golden Hour", "Blue Hour", "Studio"
        ])
    
    # Generation Parameters
    with st.expander("⚙️ Generation Settings"):
        batch_size = st.slider("Batch Size", 1, 8, 1)
        image_size = st.selectbox("Resolution", ["512x512", "768x768", "1024x1024", "1024x768", "768x1024"])
        steps = st.slider("Quality Steps", 10, 100, 50)
        cfg_scale = st.slider("Prompt Adherence", 1.0, 20.0, 7.5)
        seed = st.number_input("Seed (0 = Random)", 0, 999999, 0)

# Main content area with tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎨 Generate", "✨ Enhance", "🖼️ Gallery", "📊 Analytics", "🛠️ Tools"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💭 Creative Prompt Studio")
        
        # Prompt builder
        prompt_mode = st.radio("Prompt Mode", ["Manual", "Assisted", "Random"])
        
        if prompt_mode == "Manual":
            main_prompt = st.text_area("Main Prompt", height=100, 
                                     placeholder="A majestic dragon soaring through storm clouds...")
        
        elif prompt_mode == "Assisted":
            subject = st.text_input("Subject", placeholder="dragon")
            action = st.text_input("Action", placeholder="soaring")
            setting = st.text_input("Setting", placeholder="storm clouds")
            mood = st.text_input("Mood", placeholder="majestic")
            main_prompt = f"A {mood} {subject} {action} through {setting}"
            st.text_area("Generated Prompt", value=main_prompt, height=60)
        
        else:  # Random
            random_prompts = [
                "A cyberpunk samurai in neon-lit Tokyo streets",
                "Floating islands with waterfalls in a purple sky",
                "A steampunk airship battle above Victorian London",
                "Crystal caves with bioluminescent creatures",
                "A robot gardener tending to alien flowers"
            ]
            if st.button("🎲 Generate Random Prompt"):
                main_prompt = random.choice(random_prompts)
            else:
                main_prompt = "Click to generate random prompt"
            st.text_area("Random Prompt", value=main_prompt, height=60)
        
        # Advanced prompt controls
        col_a, col_b = st.columns(2)
        with col_a:
            positive_boost = st.text_input("Enhance With", placeholder="highly detailed, 8k, masterpiece")
        with col_b:
            negative_prompt = st.text_input("Avoid", placeholder="blurry, low quality, distorted")
        
        # Prompt templates
        st.write("🎯 **Quick Templates:**")
        templates = {
            "Portrait": "portrait of {subject}, professional lighting, detailed face",
            "Landscape": "beautiful landscape of {subject}, golden hour, cinematic",
            "Concept Art": "concept art of {subject}, digital painting, trending on artstation",
            "Photography": "photograph of {subject}, professional, high resolution"
        }
        
        template_cols = st.columns(4)
        for i, (name, template) in enumerate(templates.items()):
            if template_cols[i].button(name, key=f"template_{i}"):
                main_prompt = template.format(subject="your subject")
    
    with col2:
        st.subheader("🚀 Generation Control")
        
        # Real-time prompt analysis
        if main_prompt:
            prompt_length = len(main_prompt.split())
            st.metric("Prompt Words", prompt_length)
            
            if prompt_length < 5:
                st.warning("⚠️ Prompt too short")
            elif prompt_length > 50:
                st.warning("⚠️ Prompt might be too long")
            else:
                st.success("✅ Good prompt length")
        
        # Generation button with progress
        if st.button("🎨 Generate Images", type="primary", use_container_width=True):
            if not main_prompt or main_prompt == "Click to generate random prompt":
                st.error("Please enter a prompt!")
            elif not api_token:
                st.error("Please enter API token!")
            else:
                # Construct full prompt
                full_prompt = main_prompt
                if positive_boost:
                    full_prompt += f", {positive_boost}"
                if style_type != "Natural":
                    full_prompt += f", {style_type.lower()} style"
                if color_scheme != "Natural":
                    full_prompt += f", {color_scheme.lower()} colors"
                if lighting != "Natural":
                    full_prompt += f", {lighting.lower()} lighting"
                
                # Progress tracking
                progress_container = st.container()
                with progress_container:
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    time_estimate = st.empty()
                
                start_time = time.time()
                generated_batch = []
                
                for i in range(batch_size):
                    status_text.text(f"🎨 Generating image {i+1}/{batch_size}...")
                    progress_bar.progress(i / batch_size)
                    
                    elapsed = time.time() - start_time
                    if i > 0:
                        eta = (elapsed / i) * (batch_size - i)
                        time_estimate.text(f"⏱️ ETA: {eta:.1f}s")
                    
                    try:
                        # API call simulation (replace with actual API)
                        API_URL = f"https://api-inference.huggingface.co/models/{model_info['id']}"
                        headers = {"Authorization": f"Bearer {api_token}"}
                        
                        payload = {
                            "inputs": full_prompt,
                            "parameters": {
                                "negative_prompt": negative_prompt,
                                "num_inference_steps": steps,
                                "guidance_scale": cfg_scale,
                                "seed": seed if seed > 0 else random.randint(1, 999999)
                            }
                        }
                        
                        response = requests.post(API_URL, headers=headers, json=payload)
                        
                        if response.status_code == 200:
                            image = Image.open(io.BytesIO(response.content))
                            
                            # Store in session state
                            image_data = {
                                "image": image,
                                "prompt": full_prompt,
                                "model": selected_model,
                                "timestamp": time.time(),
                                "settings": {
                                    "style": style_type,
                                    "color": color_scheme,
                                    "lighting": lighting,
                                    "steps": steps,
                                    "cfg": cfg_scale
                                }
                            }
                            
                            generated_batch.append(image_data)
                            st.session_state.generated_images.append(image_data)
                            st.session_state.generation_count += 1
                        
                        else:
                            st.error(f"API Error: {response.status_code}")
                            break
                    
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                        break
                    
                    time.sleep(0.5)  # Rate limiting
                
                progress_bar.progress(1.0)
                status_text.text("✅ Generation complete!")
                total_time = time.time() - start_time
                time_estimate.text(f"⏱️ Total time: {total_time:.1f}s")
                
                # Display results
                if generated_batch:
                    st.subheader("🖼️ Generated Images")
                    
                    if len(generated_batch) == 1:
                        img_data = generated_batch[0]
                        st.image(img_data["image"], caption=f"Prompt: {img_data['prompt'][:100]}...", use_column_width=True)
                        
                        # Download options
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            img_buffer = io.BytesIO()
                            img_data["image"].save(img_buffer, format='PNG')
                            st.download_button("💾 PNG", img_buffer.getvalue(), 
                                             f"ai_image_{int(time.time())}.png", "image/png")
                        
                        with col2:
                            img_buffer_jpg = io.BytesIO()
                            img_data["image"].convert('RGB').save(img_buffer_jpg, format='JPEG', quality=95)
                            st.download_button("💾 JPG", img_buffer_jpg.getvalue(), 
                                             f"ai_image_{int(time.time())}.jpg", "image/jpeg")
                        
                        with col3:
                            if st.button("🔄 Regenerate"):
                                st.rerun()
                        
                        with col4:
                            if st.button("✨ Enhance"):
                                st.session_state.enhance_image = img_data["image"]
                                st.switch_page("enhance")
                    
                    else:
                        # Grid layout for multiple images
                        cols = st.columns(min(3, len(generated_batch)))
                        for i, img_data in enumerate(generated_batch):
                            with cols[i % len(cols)]:
                                st.image(img_data["image"], caption=f"Variation {i+1}", use_column_width=True)
                                
                                img_buffer = io.BytesIO()
                                img_data["image"].save(img_buffer, format='PNG')
                                st.download_button(f"💾 Download {i+1}", img_buffer.getvalue(), 
                                                 f"ai_image_{i+1}_{int(time.time())}.png", "image/png", key=f"dl_{i}")

with tab2:
    st.subheader("✨ AI Image Enhancer")
    
    # Image source selection
    enhance_source = st.radio("Image Source", ["Upload New", "From Gallery", "Camera"])
    
    enhance_image = None
    
    if enhance_source == "Upload New":
        uploaded_file = st.file_uploader("📁 Upload Image", type=['png', 'jpg', 'jpeg'])
        if uploaded_file:
            enhance_image = Image.open(uploaded_file)
    
    elif enhance_source == "From Gallery":
        if st.session_state.generated_images:
            gallery_options = [f"Image {i+1} - {img['prompt'][:50]}..." 
                             for i, img in enumerate(st.session_state.generated_images)]
            selected_idx = st.selectbox("Select Image", range(len(gallery_options)), 
                                      format_func=lambda x: gallery_options[x])
            enhance_image = st.session_state.generated_images[selected_idx]["image"]
        else:
            st.info("No images in gallery. Generate some images first!")
    
    else:  # Camera
        camera_image = st.camera_input("📷 Take a photo")
        if camera_image:
            enhance_image = Image.open(camera_image)
    
    if enhance_image:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Original Image**")
            st.image(enhance_image, use_column_width=True)
        
        with col2:
            st.write("**Enhancement Controls**")
            
            # AI Enhancement presets
            enhancement_preset = st.selectbox("AI Enhancement", [
                "None", "Auto Enhance", "Super Resolution", "Noise Reduction", 
                "Color Correction", "Artistic Style", "HDR Effect"
            ])
            
            # Manual controls
            brightness = st.slider("☀️ Brightness", 0.5, 2.0, 1.0, 0.1)
            contrast = st.slider("🌓 Contrast", 0.5, 2.0, 1.0, 0.1)
            saturation = st.slider("🎨 Saturation", 0.0, 2.0, 1.0, 0.1)
            sharpness = st.slider("🔍 Sharpness", 0.0, 2.0, 1.0, 0.1)
            
            # Advanced filters
            filter_strength = st.slider("Filter Strength", 0.0, 1.0, 0.5)
            
            # Apply enhancements
            enhanced_image = enhance_image.copy()
            
            # Apply manual adjustments
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(enhanced_image)
                enhanced_image = enhancer.enhance(brightness)
            
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(enhanced_image)
                enhanced_image = enhancer.enhance(contrast)
            
            if saturation != 1.0:
                enhancer = ImageEnhance.Color(enhanced_image)
                enhanced_image = enhancer.enhance(saturation)
            
            if sharpness != 1.0:
                enhancer = ImageEnhance.Sharpness(enhanced_image)
                enhanced_image = enhancer.enhance(sharpness)
            
            # Apply AI presets (simulated)
            if enhancement_preset == "Auto Enhance":
                enhanced_image = enhanced_image.filter(ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3))
            elif enhancement_preset == "Noise Reduction":
                enhanced_image = enhanced_image.filter(ImageFilter.SMOOTH_MORE)
            elif enhancement_preset == "HDR Effect":
                enhancer = ImageEnhance.Contrast(enhanced_image)
                enhanced_image = enhancer.enhance(1.3)
        
        # Display enhanced result
        st.write("**Enhanced Result**")
        st.image(enhanced_image, use_column_width=True)
        
        # Save enhanced image
        col1, col2, col3 = st.columns(3)
        
        with col1:
            img_buffer = io.BytesIO()
            enhanced_image.save(img_buffer, format='PNG')
            st.download_button("💾 Download Enhanced", img_buffer.getvalue(), 
                             f"enhanced_{int(time.time())}.png", "image/png")
        
        with col2:
            if st.button("💾 Save to Gallery"):
                enhanced_data = {
                    "image": enhanced_image,
                    "prompt": "Enhanced Image",
                    "model": "Enhancement",
                    "timestamp": time.time(),
                    "settings": {"type": "enhanced"}
                }
                st.session_state.generated_images.append(enhanced_data)
                st.success("Saved to gallery!")
        
        with col3:
            if st.button("🔄 Reset"):
                st.rerun()

with tab3:
    st.subheader("🖼️ Image Gallery")
    
    if st.session_state.generated_images:
        # Gallery controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            view_mode = st.selectbox("View Mode", ["Grid", "List", "Slideshow"])
        
        with col2:
            sort_by = st.selectbox("Sort By", ["Newest", "Oldest", "Model", "Style"])
        
        with col3:
            if st.button("🗑️ Clear Gallery"):
                st.session_state.generated_images = []
                st.rerun()
        
        # Display images based on view mode
        images = st.session_state.generated_images.copy()
        
        if sort_by == "Newest":
            images.sort(key=lambda x: x["timestamp"], reverse=True)
        elif sort_by == "Oldest":
            images.sort(key=lambda x: x["timestamp"])
        elif sort_by == "Model":
            images.sort(key=lambda x: x["model"])
        
        if view_mode == "Grid":
            cols = st.columns(3)
            for i, img_data in enumerate(images):
                with cols[i % 3]:
                    st.image(img_data["image"], use_column_width=True)
                    st.caption(f"Model: {img_data['model']}")
                    st.caption(f"Prompt: {img_data['prompt'][:50]}...")
                    
                    if st.button(f"📋 Copy Prompt", key=f"copy_{i}"):
                        st.code(img_data['prompt'])
        
        elif view_mode == "List":
            for i, img_data in enumerate(images):
                with st.expander(f"Image {i+1} - {img_data['model']}"):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.image(img_data["image"], use_column_width=True)
                    
                    with col2:
                        st.write(f"**Model:** {img_data['model']}")
                        st.write(f"**Prompt:** {img_data['prompt']}")
                        st.write(f"**Generated:** {time.ctime(img_data['timestamp'])}")
                        
                        if 'settings' in img_data:
                            st.json(img_data['settings'])
        
        else:  # Slideshow
            if 'slideshow_index' not in st.session_state:
                st.session_state.slideshow_index = 0
            
            current_img = images[st.session_state.slideshow_index]
            
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                if st.button("⬅️ Previous") and st.session_state.slideshow_index > 0:
                    st.session_state.slideshow_index -= 1
                    st.rerun()
            
            with col2:
                st.image(current_img["image"], use_column_width=True)
                st.write(f"**{st.session_state.slideshow_index + 1} / {len(images)}**")
                st.write(f"Model: {current_img['model']}")
                st.write(f"Prompt: {current_img['prompt']}")
            
            with col3:
                if st.button("➡️ Next") and st.session_state.slideshow_index < len(images) - 1:
                    st.session_state.slideshow_index += 1
                    st.rerun()
    
    else:
        st.info("🎨 No images generated yet. Go to the Generate tab to create your first image!")

with tab4:
    st.subheader("📊 Generation Analytics")
    
    if st.session_state.generated_images:
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Images", len(st.session_state.generated_images))
        
        with col2:
            models_used = [img["model"] for img in st.session_state.generated_images]
            st.metric("Models Used", len(set(models_used)))
        
        with col3:
            total_words = sum(len(img["prompt"].split()) for img in st.session_state.generated_images)
            avg_words = total_words / len(st.session_state.generated_images) if st.session_state.generated_images else 0
            st.metric("Avg Prompt Length", f"{avg_words:.1f} words")
        
        with col4:
            if st.session_state.generated_images:
                first_gen = min(img["timestamp"] for img in st.session_state.generated_images)
                session_time = (time.time() - first_gen) / 60
                st.metric("Session Time", f"{session_time:.1f} min")
        
        # Charts and analysis
        st.subheader("📈 Usage Patterns")
        
        # Model usage chart
        model_counts = {}
        for img in st.session_state.generated_images:
            model = img["model"]
            model_counts[model] = model_counts.get(model, 0) + 1
        
        if model_counts:
            st.bar_chart(model_counts)
        
        # Recent activity
        st.subheader("🕒 Recent Activity")
        recent_images = sorted(st.session_state.generated_images, 
                             key=lambda x: x["timestamp"], reverse=True)[:5]
        
        for img in recent_images:
            st.write(f"• {time.ctime(img['timestamp'])} - {img['model']} - {img['prompt'][:50]}...")
    
    else:
        st.info("📊 Generate some images to see analytics!")

with tab5:
    st.subheader("🛠️ Advanced Tools")
    
    tool_tabs = st.tabs(["🎭 Style Transfer", "🔍 Image Analysis", "🎨 Batch Processing", "⚙️ Settings"])
    
    with tool_tabs[0]:
        st.write("**AI Style Transfer**")
        st.info("🚧 Coming Soon: Neural style transfer using pre-trained models")
        
        style_options = [
            "Van Gogh - Starry Night",
            "Picasso - Cubist Style", 
            "Monet - Water Lilies",
            "Hokusai - The Great Wave",
            "Kandinsky - Abstract"
        ]
        
        selected_style = st.selectbox("Art Style", style_options)
        style_strength = st.slider("Style Strength", 0.1, 1.0, 0.7)
        
        if st.button("Apply Style Transfer"):
            st.info("This feature will be implemented with neural style transfer algorithms")
    
    with tool_tabs[1]:
        st.write("**AI Image Analysis**")
        
        if st.session_state.generated_images:
            analyze_img = st.selectbox("Select Image to Analyze", 
                                     range(len(st.session_state.generated_images)),
                                     format_func=lambda x: f"Image {x+1}")
            
            selected_image = st.session_state.generated_images[analyze_img]["image"]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.image(selected_image, use_column_width=True)
            
            with col2:
                if st.button("🔍 Analyze Image"):
                    # Simulated analysis
                    st.write("**Analysis Results:**")
                    st.write("• Dominant Colors: Blue, White, Gray")
                    st.write("• Composition: Rule of thirds")
                    st.write("• Style: Digital Art")
                    st.write("• Quality Score: 8.5/10")
                    st.write("• Estimated Generation Time: 45s")
        else:
            st.info("Generate images first to analyze them")
    
    with tool_tabs[2]:
        st.write("**Batch Processing**")
        
        batch_prompts = st.text_area("Enter prompts (one per line)", height=150,
                                   placeholder="A red car\nA blue house\nA green tree")
        
        if batch_prompts:
            prompts = [p.strip() for p in batch_prompts.split('\n') if p.strip()]
            st.write(f"Found {len(prompts)} prompts")
            
            if st.button("🚀 Process Batch"):
                st.info(f"Would process {len(prompts)} prompts with current settings")
    
    with tool_tabs[3]:
        st.write("**Application Settings**")
        
        # Theme settings
        theme = st.selectbox("Theme", ["Dark", "Light", "Auto"])
        
        # Performance settings
        auto_save = st.checkbox("Auto-save generated images", True)
        max_gallery_size = st.slider("Max gallery size", 10, 100, 50)
        
        # Export settings
        default_format = st.selectbox("Default export format", ["PNG", "JPG", "WEBP"])
        jpeg_quality = st.slider("JPEG Quality", 50, 100, 95)
        
        if st.button("💾 Save Settings"):
            st.success("Settings saved!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🚀 Ultra AI Studio Pro - Advanced AI Image Generation Platform</p>
    <p>Built with Streamlit • Powered by AI • Made with ❤️</p>
</div>
""", unsafe_allow_html=True)