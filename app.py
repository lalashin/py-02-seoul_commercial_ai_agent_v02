import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster

# =========================================================
# 1. 페이지 설정
# =========================================================
st.set_page_config(
    page_title="서울시 상가 지도",
    layout="wide"
)

st.title("📍 서울시 상가 지도")
st.caption("서울시 상가 데이터 중 랜덤 1000개를 지도에 표시합니다.")

# =========================================================
# 2. 데이터 불러오기
# =========================================================
@st.cache_data
def load_data():
    df = pd.read_csv("seoul_shop_clean_small.csv", encoding="utf-8")

    # 필요한 컬럼만 사용
    cols = ["상가업소번호", "상호명", "위도", "경도", "도로명주소"]
    df = df[cols].dropna().copy()

    # 위도·경도 숫자로 변환
    df["위도"] = pd.to_numeric(df["위도"], errors="coerce")
    df["경도"] = pd.to_numeric(df["경도"], errors="coerce")
    df = df.dropna(subset=["위도", "경도"])

    # 랜덤 1000개 샘플링
    if len(df) > 1000:
        df = df.sample(n=1000, random_state=42)

    return df


map_data = load_data()
st.success(f"지도에 표시할 상가 수: {len(map_data)}개")

# =========================================================
# 3. 지도 기본 설정 (서울시청)
# =========================================================
center_lat = 37.5665
center_lon = 126.9780

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=11,
    tiles="OpenStreetMap"
)

# =========================================================
# 4. 마커 클러스터
# =========================================================
marker_cluster = MarkerCluster().add_to(m)

for _, row in map_data.iterrows():
    popup_html = f"""
    <b>{row['상호명']}</b><br>
    🆔 {row['상가업소번호']}<br>
    📍 {row['도로명주소']}
    """

    folium.Marker(
        location=[row["위도"], row["경도"]],
        popup=popup_html,
        tooltip=row["상호명"]
    ).add_to(marker_cluster)

# =========================================================
# 5. 지도 출력
# =========================================================
st_folium(m, width=1200, height=650)

# =========================================================
# 6. 데이터 미리보기
# =========================================================
with st.expander("📄 상가 데이터 미리보기 (랜덤 1000개)"):
    st.dataframe(map_data)
