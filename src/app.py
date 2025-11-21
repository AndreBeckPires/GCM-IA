import streamlit as st
import paho.mqtt.client as mqtt
import json
import pandas as pd
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
import numpy as np
import time

# Configuração da Página
st.set_page_config(page_title="GlucoSense Local", layout="wide", page_icon="🩸")
st.title("🩸 GlucoSense AI - Monitoramento em Tempo Real")


BROKER = "test.mosquitto.org"
TOPIC = "projeto_g5/glicose/final_local"


DADOS_GLOBAIS = []

def on_message(client, userdata, msg):
    global DADOS_GLOBAIS
    try:
        payload = json.loads(msg.payload.decode())
        valor = payload['glicose']
        DADOS_GLOBAIS.append(valor)
        

        if len(DADOS_GLOBAIS) > 100:
            DADOS_GLOBAIS.pop(0)
    except Exception as e:
        print(f"Erro silencioso: {e}")

# Conecta ao MQTT (Apenas uma vez)
if 'mqtt_conectado' not in st.session_state:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "Dashboard_Viewer_Final")
    client.on_message = on_message
    try:
        client.connect(BROKER, 1883, 60)
        client.subscribe(TOPIC)
        client.loop_start()
        st.session_state['mqtt_conectado'] = True
        st.toast("Conectado ao Sensor!", icon="✅")
    except Exception as e:
        st.error(f"Erro MQTT: {e}")

# --- INTERFACE (LOOP INFINITO) ---
placeholder = st.empty()

while True:
   
    dados = list(DADOS_GLOBAIS)
    
    with placeholder.container():
        if not dados:
            st.info("📡 Aguardando dados do Sensor...")
            st.caption(f"Certifique-se que o sensor está rodando. Tópico: {TOPIC}")
        else:
            atual = dados[-1]
            
            # IA Predictiva
            previsao = atual
            cor = "normal"
            
            if len(dados) > 15:
                y = np.array(dados[-20:])
                X = np.arange(len(y)).reshape(-1, 1)
                model = LinearRegression().fit(X, y)
                previsao = model.predict([[len(y) + 10]])[0]
                
                if previsao > 160: cor = "high"
                elif previsao < 70: cor = "low"

         
            c1, c2, c3 = st.columns(3)
            c1.metric("Glicose Atual", f"{atual} mg/dL")
            c2.metric("Previsão IA (15min)", f"{previsao:.0f} mg/dL")
            
            if cor == "high": c3.error("⚠️ Risco de Hiperglicemia")
            elif cor == "low": c3.error("🚨 Risco de Hipoglicemia")
            else: c3.success("✅ Estável")
            
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(y=dados, mode='lines', name='Real', line=dict(color='#00CC96', width=3)))
            
            if len(dados) > 15:
                fig.add_trace(go.Scatter(
                    x=[len(dados)+10], y=[previsao], 
                    mode='markers', name='IA', 
                    marker=dict(color='red', size=10)
                ))
            
 
            st.plotly_chart(fig, use_container_width=True, key=f"grafico_{time.time()}")
            
    time.sleep(0.5)