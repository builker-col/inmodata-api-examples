# Primeros pasos con la API de InmoData

**Notebook:** [primeros_pasos.ipynb](primeros_pasos.ipynb) · [Abrir en Colab](https://colab.research.google.com/github/builker-col/inmodata-api-examples/blob/main/primeros-pasos/primeros_pasos.ipynb)

1. Consultar la cobertura, sin clave.
2. Autenticarte y hacer la primera consulta.
3. Filtrar y leer la respuesta.
4. Manejar errores y el límite de solicitudes.
5. Paginar y entender la agrupación de avisos repetidos.
6. Buscar dentro de un polígono.
7. Pedir el contexto urbano de un punto.

## Ejecutarlo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # y escribe tu API key
jupyter lab primeros_pasos.ipynb
```

Referencia completa: [docs.inmodata.builker.com](https://docs.inmodata.builker.com).
