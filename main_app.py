import streamlit as st

st.set_page_config(page_title="AI Studio", page_icon="🎨", layout="wide")

# Navigation
st.sidebar.title("🎨 AI Studio")
page = st.sidebar.selectbox("Choose Tool", [
    "🚀 AI Image Generator", 
    "✨ Image Editor",
    "📚 Prompt Library",
    "🎯 Style Transfer"
])

if page == "🚀 AI Image Generator":
    exec(open('advanced_ai_generator.py', encoding='utf-8').read())
elif page == "✨ Image Editor":
    exec(open('image_editor.py', encoding='utf-8').read())
elif page == "📚 Prompt Library":
    st.title("📚 Prompt Library")
    
    categories = {
        "🏞️ Landscapes": [
            "A serene mountain lake at sunrise with mist",
            "Tropical beach with crystal clear turquoise water",
            "Ancient forest with towering redwood trees",
            "Desert landscape with sand dunes at golden hour"
        ],
        "🎨 Artistic Styles": [
            "Portrait in Van Gogh's swirling brushstroke style",
            "Cyberpunk cityscape with neon lights and rain",
            "Watercolor painting of a peaceful garden",
            "Abstract geometric composition in bright colors"
        ],
        "🐉 Fantasy & Sci-Fi": [
            "Majestic dragon perched on a crystal mountain",
            "Futuristic space station orbiting a distant planet",
            "Magical wizard's tower surrounded by floating islands",
            "Robot warrior in a post-apocalyptic wasteland"
        ],
        "🏛️ Architecture": [
            "Gothic cathedral with intricate stone details",
            "Modern glass skyscraper reflecting sunset",
            "Ancient Roman amphitheater overgrown with vines",
            "Cozy cottage with thatched roof and flower garden"
        ]
    }
    
    for category, prompts in categories.items():
        with st.expander(category):
            for prompt in prompts:
                col1, col2 = st.columns([4, 1])
                col1.write(f"• {prompt}")
                if col2.button("📋", key=prompt):
                    st.session_state.copied_prompt = prompt
                    st.success("Copied!")

elif page == "🎯 Style Transfer":
    st.title("🎯 AI Style Transfer")
    st.write("Transform your images with artistic styles")
    
    uploaded_file = st.file_uploader("Upload Image", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file:
        image = st.image(uploaded_file, caption="Original Image", use_column_width=True)
        
        style_options = [
            "Van Gogh - Starry Night",
            "Picasso - Cubist Style", 
            "Monet - Impressionist",
            "Japanese Ukiyo-e",
            "Pop Art Style"
        ]
        
        selected_style = st.selectbox("Choose Art Style", style_options)
        
        if st.button("Apply Style Transfer"):
            st.info("Style transfer feature coming soon! This would use neural style transfer algorithms.")