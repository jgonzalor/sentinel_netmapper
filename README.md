
# Sentinel NetMapper MVP

Aplicación Streamlit para:

- descubrimiento básico de red
- inventario de activos
- topología/diagrama automático
- verificación operativa y de políticas
- análisis de tráfico a partir de CSV/Zeek-style logs
- exportación de resultados a CSV/Excel/JSON

## Qué sí hace hoy

- corre localmente o en Streamlit Cloud
- funciona sin credenciales, usando datos de ejemplo
- permite descubrimiento básico por TCP probe sobre puertos comunes
- genera topología y diagrama lógico
- ejecuta validaciones sobre inventario, enlaces y archivos de configuración
- analiza flujos de tráfico desde CSV

## Qué queda preparado

- integración opcional con NAPALM
- integración opcional con Batfish
- lectura de vecinos LLDP/CDP desde archivos exportados
- enriquecimiento de telemetría desde Zeek / ntopng / NetFlow

## Importante sobre Streamlit Cloud

Streamlit Cloud sirve perfecto para:
- interfaz
- carga de CSV/JSON/XLSX
- análisis de inventario y logs
- exportación de resultados

Pero **no es el mejor entorno para escanear redes privadas internas** como `10.0.0.0/24` o `192.168.1.0/24`, porque la nube no tiene acceso a tu LAN.  
Para discovery real de red interna, úsalo:
- localmente en tu laptop/PC
- en un servidor dentro de la red
- por VPN
- o en una VM con visibilidad hacia la red objetivo

## Estructura

```text
sentinel_netmapper_streamlit/
├── app.py
├── pages/
├── core/
├── services/
├── data/
├── exports/
├── tests/
├── requirements.txt
└── README.md
```

## Instalación local

```bash
git clone <TU_REPO>
cd sentinel_netmapper_streamlit
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# o .venv\Scripts\activate     # Windows
pip install -r requirements.txt
streamlit run app.py
```

## Deploy en Streamlit Cloud

1. Sube esta carpeta a GitHub.
2. En Streamlit Cloud selecciona el repo.
3. Usa `app.py` como archivo principal.
4. Instala dependencias desde `requirements.txt`.

## Integraciones opcionales

### NAPALM
No está en `requirements.txt` para no volver pesado el despliegue base.  
Si quieres activarlo:

```bash
pip install napalm
```

### Batfish
Tampoco viene por defecto porque normalmente corre como servicio aparte.  
Si luego lo quieres conectar:

```bash
pip install pybatfish
```

## Formatos aceptados

### Inventario
CSV/XLSX con columnas sugeridas:
- hostname
- ip
- vendor
- model
- role
- status

### Enlaces
CSV/XLSX con columnas sugeridas:
- source
- target
- link
- state

### Tráfico
CSV/XLSX con columnas sugeridas:
- timestamp
- src
- dst
- proto
- bytes
- status

### Configs
TXT / CFG / CONF / LOG para ejecutar búsquedas de políticas por regex.

## Exportaciones

La app exporta:
- CSV
- Excel
- JSON
- Mermaid
- Graphviz DOT

## Licencia

Uso educativo/profesional bajo tu propio criterio. Ajusta seguridad, alcance y permisos antes de correr discovery en una red real.
