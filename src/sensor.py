import pandas as pd
import time
import json
import paho.mqtt.client as mqtt
import sys
import os

# --- CONFIGURAÇÕES ---
BROKER = "test.mosquitto.org"
PORT = 1883
TOPIC = "projeto_g5/glicose/final_local"
# Caminho relativo para achar o CSV na pasta 'dados'
CSV_PATH = os.path.join(os.path.dirname(__file__), '../dados/g5_Patient_76_9.csv')

print(f"--- SENSOR IOT INICIADO ---")
print(f"Buscando arquivo em: {CSV_PATH}")

# 1. LER CSV
try:
    df = pd.read_csv(CSV_PATH)

    df.columns = df.columns.str.strip()
    col_glicose = [c for c in df.columns if 'lucose' in c.lower()][0]
    df = df.dropna(subset=[col_glicose])
    print(f"✅ Arquivo carregado! {len(df)} medições prontas para envio.")
except FileNotFoundError:
    print("❌ ERRO: Arquivo CSV não encontrado. Verifique se ele está na pasta 'dados'.")
    sys.exit()
except Exception as e:
    print(f"❌ Erro ao ler CSV: {e}")
    sys.exit()


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "Sensor_Local_PC")
try:
    client.connect(BROKER, PORT, 60)
    print(f"✅ Conectado ao Broker: {BROKER}")
except Exception as e:
    print(f"❌ Falha na conexão: {e}")
    sys.exit()

# 3. LOOP DE ENVIO
try:
    while True:
        print("\n--- Iniciando Ciclo de Leitura ---")
        for index, linha in df.iterrows():
            valor = int(linha[col_glicose])
            
            msg = json.dumps({
                "glicose": valor,
                "timestamp": time.time()
            })
            
            client.publish(TOPIC, msg)
            print(f"📤 [Sensor] Enviado: {valor} mg/dL")
            
            time.sleep(1.0) 
            
except KeyboardInterrupt:
    print("\n🛑 Sensor parado pelo usuário.")
    client.disconnect()