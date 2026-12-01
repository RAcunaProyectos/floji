# -*- coding: utf-8 -*-
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from config import TEXTOS, VELOCIDAD_GIRO, CANTIDAD_PARTICULAS, AUTO_ABRIR_SEG, COLORES

BASE = Path(__file__).parent


def leer(ruta):
    return (BASE / ruta).read_text(encoding="utf-8")


st.set_page_config(page_title="Para vos flojita 💐", page_icon="💐", layout="wide")

st.markdown("<style>\n" + leer("static/app.css") + "</style>", unsafe_allow_html=True)

cfg = {
    "top": TEXTOS["arriba"], "bottom": TEXTOS["abajo"], "hint": TEXTOS["hint"],
    "spin": VELOCIDAD_GIRO, "particles": CANTIDAD_PARTICULAS, "auto": AUTO_ABRIR_SEG, "col": COLORES,
}

html = (
    leer("templates/index.html")
    .replace("__CSS__", leer("static/regalo.css"))
    .replace("__JS__", leer("static/script.js"))
    .replace("__CFG__", json.dumps(cfg, ensure_ascii=False))
)

components.html(html, height=800, scrolling=False)
