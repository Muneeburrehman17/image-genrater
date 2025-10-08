import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import io
import numpy as np

st.title("✨ AI Image Editor & Enhancer")
st.write("Upload and enhance your AI-generated images")

# File uploader
uploaded_file = st.file_uploader("📁 Upload Image", type=['png', 'jpg', 'jpeg'])

if uploaded_file:
    # Load image
    image = Image.open(uploaded_file)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🖼️ Original Image")
        st.image(image, use_column_width=True)
    
    with col2:
        st.subheader("🎛️ Edit Controls")
        
        # Enhancement controls
        brightness = st.slider("☀️ Brightness", 0.5, 2.0, 1.0, 0.1)
        contrast = st.slider("🌓 Contrast", 0.5, 2.0, 1.0, 0.1)
        saturation = st.slider("🎨 Saturation", 0.0, 2.0, 1.0, 0.1)
        sharpness = st.slider("🔍 Sharpness", 0.0, 2.0, 1.0, 0.1)
        
        # Filters
        filter_option = st.selectbox("🎭 Apply Filter", [
            "None", "Blur", "Sharpen", "Edge Enhance", "Emboss", "Vintage", "Black & White"
        ])
        
        # Apply enhancements
        enhanced_image = image.copy()
        
        # Brightness
        enhancer = ImageEnhance.Brightness(enhanced_image)
        enhanced_image = enhancer.enhance(brightness)
        
        # Contrast
        enhancer = ImageEnhance.Contrast(enhanced_image)
        enhanced_image = enhancer.enhance(contrast)
        
        # Saturation
        enhancer = ImageEnhance.Color(enhanced_image)
        enhanced_image = enhancer.enhance(saturation)
        
        # Sharpness
        enhancer = ImageEnhance.Sharpness(enhanced_image)
        enhanced_image = enhancer.enhance(sharpness)
        
        # Apply filters
        if filter_option == "Blur":
            enhanced_image = enhanced_image.filter(ImageFilter.BLUR)
        elif filter_option == "Sharpen":
            enhanced_image = enhanced_image.filter(ImageFilter.SHARPEN)
        elif filter_option == "Edge Enhance":
            enhanced_image = enhanced_image.filter(ImageFilter.EDGE_ENHANCE)
        elif filter_option == "Emboss":
            enhanced_image = enhanced_image.filter(ImageFilter.EMBOSS)
        elif filter_option == "Vintage":
            enhanced_image = ImageOps.colorize(enhanced_image.convert('L'), '#704214', '#C0A882')
        elif filter_option == "Black & White":
            enhanced_image = enhanced_image.convert('L').convert('RGB')
    
    # Display enhanced image
    st.subheader("✨ Enhanced Image")
    st.image(enhanced_image, use_column_width=True)
    
    # Download options
    col1, col2 = st.columns(2)
    
    with col1:
        # PNG download
        img_buffer = io.BytesIO()
        enhanced_image.save(img_buffer, format='PNG')
        st.download_button("💾 Download PNG", img_buffer.getvalue(), 
                         "enhanced_image.png", "image/png")
    
    with col2:
        # JPG download
        img_buffer_jpg = io.BytesIO()
        enhanced_image.convert('RGB').save(img_buffer_jpg, format='JPEG', quality=95)
        st.download_button("💾 Download JPG", img_buffer_jpg.getvalue(), 
                         "enhanced_image.jpg", "image/jpeg")