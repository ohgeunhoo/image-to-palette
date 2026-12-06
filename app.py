"""Streamlit UI for Image to Palette."""
from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError

from palette import analyze, make_palette_card, make_preview, recommend_roles, rgb_to_hex

st.set_page_config(page_title="Image to Palette", page_icon="🎨", layout="wide")
st.title("🎨 Image to Palette")
st.caption("사진 한 장으로 PPT · 포스터 · 카드뉴스용 컬러 팔레트를 만들어 보세요.")
st.info("OpenCV K-means로 대표 색상을 추출하고, 간단한 대비 규칙으로 디자인 색상을 추천합니다. AI가 미적 완성도를 평가하는 기능은 아닙니다.")
file = st.file_uploader("이미지 업로드 (JPG, PNG)", type=["jpg", "jpeg", "png"])
if file is None:
    st.write("이미지를 업로드하면 대표 색상 5개, 밝기, 슬라이드 활용 예시가 나타납니다.")
else:
    try:
        image = Image.open(file)
        if image.width * image.height > 35_000_000:
            st.error("이미지가 너무 큽니다. 3,500만 픽셀 이하 사진을 사용해주세요.")
            st.stop()
        image.load()
        result = analyze(image)
        roles = recommend_roles(result)
        left, right = st.columns(2)
        with left:
            st.subheader("원본 사진")
            st.image(image, use_container_width=True)
        with right:
            st.subheader("사진 분석")
            st.write(f"밝기: **{result['brightness_label']}** ({result['brightness']} / 255)")
            st.caption("색상 비율은 샘플링된 픽셀을 K-means로 묶은 대략적인 비율입니다.")
            for c in result["colors"]:
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:8px">'
                    f'<span style="display:inline-block;background:{c["hex"]};width:58px;height:30px;border:1px solid #999;border-radius:5px"></span>'
                    f'<code>{c["hex"]}</code><span>{c["share"]}%</span></div>',
                    unsafe_allow_html=True,
                )
        st.subheader("PPT 디자인 추천 색상")
        c1, c2, c3 = st.columns(3)
        for col, (label, key) in zip([c1,c2,c3], [("배경", "background"), ("제목/본문", "title"), ("강조", "accent")]):
            with col:
                swatch = rgb_to_hex(roles[key])
                st.color_picker(label, value=swatch, disabled=True, key=key)
                st.code(swatch)
        st.caption(f"배경-글자 대비: {roles['title_contrast']}:1 (기본 가독성 기준 4.5:1 충족)")
        preview = make_preview(result, roles)
        st.image(preview, caption="PPT 슬라이드 색상 적용 예시 (자동 생성)", use_container_width=True)
        def png_bytes(im):
            b = BytesIO()
            im.save(b, format="PNG")
            return b.getvalue()
        c1, c2 = st.columns(2)
        with c1:
            st.download_button("컬러 팔레트 PNG 저장", png_bytes(make_palette_card(image, result)), file_name="palette.png", mime="image/png")
        with c2:
            st.download_button("PPT 미리보기 PNG 저장", png_bytes(preview), file_name="slide_preview.png", mime="image/png")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        st.error(f"이미지를 열거나 분석하지 못했습니다: {exc}")
