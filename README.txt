Para excutar esse projeto, é necessário ter o Python 3.8, ou mais recente, instalado.

Antes de executar, é necessário instalar as bibliotecas, para isso, abra o terminal na raiz do projeto e rode o seguinte comando:
pip install -r requirements.txt

Dois terminais são necessários para executar o projeto por completo, ambos devem estar na pasta "src".
Primeiro, para iniciar o dashboard:
streamlit run src/app.py
Segundo, para iniciar o "sensor":
python src/sensor.py