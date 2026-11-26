import json
import os
from datetime import datetime
import folium
import streamlit as st
from PIL import Image
from streamlit_folium import st_folium

st.set_page_config(page_title="QALA AI", layout="wide")
import streamlit as st

st.set_page_config(
    page_title="QALA AI",
    page_icon="🏙️",
    layout="wide",  # "centered" или "wide"
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.5rem 1.2rem;
        }
        div[data-testid="stMetric"] {
            background-color: var(--secondary-background-color);
            border-radius: 12px;
            padding: 12px 16px;
            border: 1px solid rgba(128, 128, 128, 0.15);
        }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("QALA AI — проверка доступности улиц")

DATA_FILE = "incidents.json"


def load_incidents():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_incidents(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# СЮДА ПОДКЛЮЧАЕТСЯ ВАША МОДЕЛЬ YOLO / ROBOFLOW
def analyze_photo(image: Image.Image, manual_category: str):
    # Пока это заглушка: возвращает выбранный/тестовый класс и приоритет.
    # Когда подключите YOLO/Roboflow, замените этот блок на ответ нейросети.
    priority_map = {
        "Яма на пути": "Высокий",
        "Разбитый тротуар": "Средний",
        "Препятствие на маршруте": "Средний",
        "Проблема с пандусом": "Высокий",
    }
    return manual_category, priority_map.get(manual_category, "Средний"), "85% (тест)"


incidents = load_incidents()
tab1, tab2 = st.tabs(["1. Добавить проблему", "2. Карта и список"])

with tab1:
    st.subheader("Загрузите фото и отметьте место")
    uploaded = st.file_uploader("Выберите фото", type=["jpg", "jpeg", "png"])

    col1, col2 = st.columns(2)
    with col1:
        # Координаты по умолчанию — центр Алматы
        lat = st.number_input("Широта (lat)", value=43.238949, format="%.6f")
        lon = st.number_input("Долгота (lon)", value=76.889709, format="%.6f")
    with col2:
        test_cat = st.selectbox(
            "Категория для проверки (позже заменится на ИИ)",
            [
                "Яма на пути",
                "Разбитый тротуар",
                "Препятствие на маршруте",
                "Проблема с пандусом",
            ],
        )
        comment = st.text_input("Короткий комментарий (необязательно)")

    if uploaded is not None:
        img = Image.open(uploaded)
        st.image(img, caption="Загруженное фото", width=400)

        if st.button("Проверить и сохранить"):
            category, priority, confidence = analyze_photo(img, test_cat)
            record = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "category": category,
                "priority": priority,
                "confidence": confidence,
                "lat": lat,
                "lon": lon,
                "comment": comment,
            }
            incidents.append(record)
            save_incidents(incidents)
            st.success(
                f"Готово! Проблема: **{category}**, приоритет: **{priority}**, точность: **{confidence}**."
            )

with tab2:
    st.subheader("Карта отмеченных проблем")
    m = folium.Map(location=[43.238949, 76.889709], zoom_start=12)

    for item in incidents:
        color = "red" if item["priority"] == "Высокий" else "orange"
        popup_text = (
            f"<b>{item['category']}</b><br>"
            f"Приоритет: {item['priority']}<br>"
            f"Уверенность: {item['confidence']}<br>"
            f"{item['comment']}"
        )
        folium.CircleMarker(
            location=[item["lat"], item["lon"]],
            radius=8,
            color=color,
            fill=True,
            fill_opacity=0.8,
            popup=folium.Popup(popup_text, max_width=250),
        ).add_to(m)

    st_folium(m, width=850, height=450)

    st.subheader("Список записей")
    if incidents:
        st.dataframe(incidents, use_container_width=True)
    else:
        st.info("Пока записей нет — добавьте первую на вкладке «1. Добавить проблему».")
