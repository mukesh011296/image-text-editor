import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import io

st.set_page_config(page_title="Image Text Editor", layout="centered")
st.title("🖼 Image Text Editor")

uploaded_file = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])

# -------- BASIC INPUTS --------
sector = st.selectbox("Select Sector", ["I", "II", "III", "IV", "V"])
build = st.selectbox("Select Build No", [str(i) for i in range(1, 16)])

# -------- WING LOGIC --------
wing_type = st.radio(
    "Wing Selection Type",
    ["Single Wing", "Two Wings"]
)

wings_list = [chr(i) for i in range(ord('A'), ord('T') + 1)]

if wing_type == "Single Wing":
    wing1 = st.selectbox("Select Wing", wings_list)
    wing_text = f"Wing {wing1}"
    wing_filename = wing1
else:
    col1, col2 = st.columns(2)
    with col1:
        wing1 = st.selectbox("Select Wing 1", wings_list, key="w1")
    with col2:
        wing2 = st.selectbox("Select Wing 2", wings_list, key="w2")

    wing_text = f"Wing {wing1} & {wing2}"
    wing_filename = f"{wing1}_{wing2}"

# -------- TEXT CONTROLS --------
font_size = st.slider("Text Size", 20, 80, 40)

color_map = {
    "White": (255, 255, 255),
    "Red": (255, 0, 0),
    "Blue": (0, 0, 255),
    "Black": (0, 0, 0),
    "Yellow": (255, 255, 0),
    "Green": (0, 200, 0)
}

color_name = st.selectbox("Text Color", list(color_map.keys()))
text_color = color_map[color_name]

bg_block = st.checkbox("Text Background Block", value=True)

position = st.selectbox(
    "Text Position",
    ["Top Left", "Top Center", "Bottom Left", "Bottom Center"]
)

# -------- PROCESS IMAGE --------
if uploaded_file and st.button("Add Text"):
    img = Image.open(uploaded_file).convert("RGB")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
    except:
        font = ImageFont.load_default()

    text = f"Sector {sector} / Build {build} / {wing_text}"

    # ✅ FIXED TEXT SIZE (PILLOW 10+)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # -------- POSITION LOGIC --------
    margin = 20
    if position == "Top Left":
        x, y = margin, margin
    elif position == "Top Center":
        x = (img.width - text_width) // 2
        y = margin
    elif position == "Bottom Left":
        x = margin
        y = img.height - text_height - margin
    else:  # Bottom Center
        x = (img.width - text_width) // 2
        y = img.height - text_height - margin

    # -------- BACKGROUND BLOCK --------
    if bg_block:
        draw.rectangle(
            [x - 10, y - 10, x + text_width + 10, y + text_height + 10],
            fill=(0, 0, 0)
        )

    draw.text((x, y), text, fill=text_color, font=font)

    # -------- SAVE WITH CUSTOM NAME --------
    file_name = f"Sector_{sector}_Build_{build}_Wing_{wing_filename}.png"

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    st.image(img, caption="Edited Image")
    st.download_button(
        "⬇ Download Image",
        buf.getvalue(),
        file_name=file_name,
        mime="image/png"
    )
