import streamlit as st
import requests
from PIL import Image
import io
import time
import zipfile
import os
from concurrent.futures import ThreadPoolExecutor
import json

def batch_generate_images(prompts, model_url, headers, settings):
    """Generate multiple images concurrently"""
    results = []
    
    def generate_single(prompt_data):
        prompt, index = prompt_data
        try:
            payload = {
                "inputs": prompt,
                "parameters": settings
            }
            response = requests.post(model_url, headers=headers, json=payload)
            if response.status_code == 200:
                return (index, Image.open(io.BytesIO(response.content)), prompt)
            else:
                return (index, None, f"Error: {response.status_code}")
        except Exception as e:
            return (index, None, f"Error: {str(e)}")
    
    # Use ThreadPoolExecutor for concurrent generation
    with ThreadPoolExecutor(max_workers=3) as executor:
        prompt_data = [(prompt, i) for i, prompt in enumerate(prompts)]
        results = list(executor.map(generate_single, prompt_data))
    
    return results

st.subheader("🔄 Batch Image Processor")

# Batch input methods
input_method = st.selectbox("📝 Input Method", [
    "Manual List", "Upload CSV", "Template Generator", "AI Prompt Variations"
])

prompts = []

if input_method == "Manual List":
    prompt_text = st.text_area("📋 Enter prompts (one per line):", height=200,
                              placeholder="A red sports car\nA blue ocean wave\nA mountain landscape")
    if prompt_text:
        prompts = [p.strip() for p in prompt_text.split('\n') if p.strip()]

elif input_method == "Upload CSV":
    uploaded_csv = st.file_uploader("📄 Upload CSV file", type=['csv'])
    if uploaded_csv:
        import pandas as pd
        df = pd.read_csv(uploaded_csv)
        if 'prompt' in df.columns:
            prompts = df['prompt'].tolist()
            st.success(f"Loaded {len(prompts)} prompts from CSV")
        else:
            st.error("CSV must have a 'prompt' column")

elif input_method == "Template Generator":
    st.write("🎯 **Template-based Generation**")
    
    template = st.text_input("Template (use {subject}, {style}, {mood}):", 
                           "A {subject} in {style} style, {mood} mood")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        subjects = st.text_area("Subjects:", "cat\ndog\nbird\nfish")
    with col2:
        styles = st.text_area("Styles:", "realistic\ncartoon\nwatercolor\noil painting")
    with col3:
        moods = st.text_area("Moods:", "happy\nserene\ndramatic\nmysterious")
    
    if st.button("🎲 Generate Combinations"):
        subject_list = [s.strip() for s in subjects.split('\n') if s.strip()]
        style_list = [s.strip() for s in styles.split('\n') if s.strip()]
        mood_list = [s.strip() for s in moods.split('\n') if s.strip()]
        
        for subject in subject_list:
            for style in style_list:
                for mood in mood_list:
                    prompt = template.format(subject=subject, style=style, mood=mood)
                    prompts.append(prompt)
        
        st.success(f"Generated {len(prompts)} prompt combinations!")

elif input_method == "AI Prompt Variations":
    base_prompt = st.text_input("🎯 Base Prompt:", "A beautiful landscape")
    variation_count = st.number_input("🔢 Number of Variations:", 1, 20, 5)
    
    if st.button("🤖 Generate Variations"):
        # Generate variations by adding different descriptors
        descriptors = [
            "highly detailed", "photorealistic", "artistic", "dramatic lighting",
            "vibrant colors", "soft focus", "cinematic", "ethereal",
            "golden hour", "misty atmosphere", "sharp focus", "dreamy"
        ]
        
        import random
        for i in range(variation_count):
            selected_descriptors = random.sample(descriptors, 2)
            varied_prompt = f"{base_prompt}, {', '.join(selected_descriptors)}"
            prompts.append(varied_prompt)
        
        st.success(f"Generated {len(prompts)} variations!")

# Display prompts
if prompts:
    st.write(f"📋 **{len(prompts)} prompts ready for generation:**")
    
    with st.expander("👀 Preview Prompts"):
        for i, prompt in enumerate(prompts[:10]):  # Show first 10
            st.write(f"{i+1}. {prompt}")
        if len(prompts) > 10:
            st.write(f"... and {len(prompts) - 10} more")

# Batch settings
if prompts:
    st.subheader("⚙️ Batch Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        batch_model = st.selectbox("🤖 Model", [
            "stabilityai/stable-diffusion-xl-base-1.0",
            "stabilityai/stable-diffusion-2-1",
            "dreamlike-art/dreamlike-photoreal-2.0"
        ])
        
        batch_size = st.number_input("📊 Concurrent Generations", 1, 5, 3)
        
    with col2:
        output_format = st.selectbox("📄 Output Format", ["PNG", "JPEG"])
        
        auto_download = st.checkbox("📦 Auto-create ZIP after generation")
    
    # Generation controls
    if st.button("🚀 Start Batch Generation", type="primary"):
        if not st.session_state.get('hf_token'):
            st.error("Please set HuggingFace token in sidebar!")
        else:
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Results container
            results_container = st.container()
            
            API_URL = f"https://api-inference.huggingface.co/models/{batch_model}"
            headers = {"Authorization": f"Bearer {st.session_state.hf_token}"}
            
            settings = {
                "num_inference_steps": 30,
                "guidance_scale": 7.5
            }
            
            # Process in batches
            all_results = []
            total_prompts = len(prompts)
            
            for i in range(0, total_prompts, batch_size):
                batch_prompts = prompts[i:i+batch_size]
                status_text.text(f"Processing batch {i//batch_size + 1}...")
                
                batch_results = batch_generate_images(batch_prompts, API_URL, headers, settings)
                all_results.extend(batch_results)
                
                progress_bar.progress((i + len(batch_prompts)) / total_prompts)
                
                # Display results as they come
                with results_container:
                    cols = st.columns(min(len(batch_results), 3))
                    for j, (idx, img, prompt_or_error) in enumerate(batch_results):
                        with cols[j % 3]:
                            if img:
                                st.image(img, caption=f"Prompt {idx+1}")
                                
                                # Individual download
                                img_buffer = io.BytesIO()
                                img.save(img_buffer, format=output_format)
                                st.download_button(
                                    f"💾 Download {idx+1}",
                                    img_buffer.getvalue(),
                                    f"batch_image_{idx+1}.{output_format.lower()}",
                                    f"image/{output_format.lower()}",
                                    key=f"batch_dl_{idx}"
                                )
                            else:
                                st.error(f"Failed: {prompt_or_error}")
                
                time.sleep(1)  # Rate limiting
            
            progress_bar.progress(1.0)
            status_text.text("✅ Batch generation complete!")
            
            # Create ZIP if requested
            if auto_download:
                successful_results = [(idx, img, prompt) for idx, img, prompt in all_results if img]
                
                if successful_results:
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                        for idx, img, prompt in successful_results:
                            img_buffer = io.BytesIO()
                            img.save(img_buffer, format=output_format)
                            zip_file.writestr(f"image_{idx+1}.{output_format.lower()}", 
                                            img_buffer.getvalue())
                    
                    st.download_button(
                        "📦 Download All as ZIP",
                        zip_buffer.getvalue(),
                        f"batch_generation_{int(time.time())}.zip",
                        "application/zip"
                    )

# Batch processing statistics
if 'batch_stats' not in st.session_state:
    st.session_state.batch_stats = {'total_generated': 0, 'total_batches': 0}

st.sidebar.markdown("---")
st.sidebar.subheader("📊 Batch Stats")
st.sidebar.metric("Total Generated", st.session_state.batch_stats['total_generated'])
st.sidebar.metric("Total Batches", st.session_state.batch_stats['total_batches'])