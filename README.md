# Online Retail II Analytics — Caso de Estudio de Portafolio

Análisis de datos end-to-end sobre el dataset público **Online Retail II (UCI Machine Learning Repository)**, construido con un enfoque de ingeniería de software: SQL analítico con **DuckDB**, manipulación con **pandas**, pruebas automatizadas con **pytest** y visualización interactiva con **Plotly / Streamlit**.

---

## Estructura del Caso de Estudio

### 1. Contexto
Online Retail II recoge dos años de transacciones reales de una distribuidora/comercio online británico que vende regalos y artículos de hogar tanto a clientes mayoristas como minoristas en más de 40 países. Para tomar decisiones comerciales sobre retención, catálogo y control operativo, es clave distinguir ventas brutas, anulaciones y clientes recurrentes.

### 2. Pregunta de negocio
**¿Qué porcentaje de clientes y productos concentra el 80% de los ingresos netos, cuánto ingreso se pierde por cancelaciones y cómo se segmenta la cartera con RFM?**

### 3. Datos
- **Fuente:** [Online Retail II — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii) — **datos reales** de transacciones entre diciembre de 2009 y diciembre de 2011.
- **Volumen original:** `1,067,371` líneas en un libro Excel multi-hoja (`Year 2009-2010` y `Year 2010-2011`, con solapamiento de 9 días y `34,335` filas duplicadas), `243,007` filas sin `Customer ID` y `19,494` líneas de cancelación (`Invoice` con prefijo `C`).
- **Tabla analítica sanitizada:** `1,027,015` líneas deduplicadas con precios positivos, ajustes contables excluidos (`A...`) e indicadores explícitos de cancelación, identificación de cliente y SKU de producto (`data/processed/retail_mart.parquet`).

### 4. Análisis
- **Ingesta y conversión (`src/download_data.py`):** Descarga directa por HTTP desde UCI (`requests` + `zipfile`) y streaming de ambas hojas Excel con `openpyxl` hacia un CSV unificado (`data/raw/online_retail_ii.csv`).
- **Sanitización y modelado (`sql/build_retail_mart.sql`):** Uso de CTEs y `ROW_NUMBER()` en DuckDB para eliminar los `34,335` duplicados del solapamiento anual, filtrar precios/cantidades inválidas, separar SKUs de catálogo (`^[0-9]{5}[A-Za-z]*$`) de cargos administrativos (`DOT`, `POST`, `M`, `AMAZONFEE`, `BANK CHARGES`) y garantizar la identidad contable `gross_amount - cancelled_amount = line_amount`.
- **Métricas calculadas (`src/analysis.py`):** Concentración Pareto (80/20) de clientes y productos sobre ingresos netos, tasa de cancelación por mes/país/SKU y segmentación **RFM** por quintiles (`NTILE(5)`) en Recencia, Frecuencia y Valor Monetario.
- **Calidad de datos (`tests/`):** Suite en `pytest` validando identidad contable, signos de cancelación, monotonicidad de curvas Pareto y consistencia de puntajes RFM.

### 5. Hallazgos
1. **Concentración Pareto (80/20) marcada en cartera y catálogo:** El **23.67%** de los clientes identificados (`1,383` de `5,843`) concentra el **80%** de los ingresos netos atribuibles (**£13.10M** de **£16.38M**). En productos, el **22.12%** de los SKUs (`1,037` de `4,689`) concentra el **80%** del ingreso neto de catálogo (**£15.14M** de **£18.93M**).
2. **£1.46M perdidos por cancelaciones (7.15% del bruto):** Sobre **£20.47M** en ventas brutas (`40,076` facturas), las `8,291` notas de crédito anulan **£1.46M**, dejando **£19.00M** netos. Solo dos SKUs con pedidos masivos anulados (`23843` y `23166`) concentran **£245.9k** (~16.8% de todo el monto cancelado).
3. **Los Champions sostienen el negocio, pero hay £2.06M en riesgo:** Los **Champions** (`1,332` clientes, **22.76%**) aportan el **68.67%** del ingreso (**£11.72M**, mediana de 11 compras). En el extremo opuesto, **At Risk** y **Cant Lose Them** agrupan a **1,495 clientes** (**25.54%**) que generaron **£2.06M (12.09%)** pero acumulan una mediana de **334–396 días** sin comprar.

### 6. Recomendación
1. **Fidelización VIP y acuerdos mayoristas para el 23% clave:** Priorizar al segmento *Champions* (`1,332` cuentas) con beneficios por volumen y reposición anticipada, protegiendo el **68.7%** de la facturación.
2. **Validación preventiva de pedidos atípicos y campaña de reactivación:** Implementar alertas de aprobación para órdenes de volumen anómalo (evitando cancelaciones como las de `23843` y `23166`) y lanzar una campaña de reactivación focalizada en los `267` clientes *Cant Lose Them* (gasto mediano de **£2,117** y 6 compras históricas).

### 7. Aprendizajes
- **Los solapamientos en archivos fuente inflan métricas si no se deduplican:** Las dos hojas del Excel de UCI comparten 9 días de diciembre de 2010 (`34,335` filas repetidas); deduplicar en SQL antes de agregar fue indispensable.
- **Separar SKUs de catálogo de cargos operativos evita sesgos:** Códigos como `DOT`, `POST`, `AMAZONFEE` o `M` distorsionan el análisis de productos y Pareto si no se filtran con expresiones regulares.
- **Próxima iteración:** Incorporar análisis de cohortes mensuales de retención y afinidad de productos (Market Basket Analysis) para diseñar paquetes de reactivación.

---

## Estructura del Proyecto

```text
├── .streamlit/         # Tema visual del dashboard
├── app/                # Dashboard interactivo (Streamlit + Plotly)
├── data/
│   ├── raw/            # Workbook y CSV unificado de UCI (ignorados en Git)
│   └── processed/      # Tabla limpia Parquet (retail_mart.parquet)
├── sql/                # Consultas SQL analíticas (DuckDB)
├── src/                # Módulos Python (descarga, mart, análisis, db)
├── tests/              # Tests de calidad de datos y análisis (pytest)
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Cómo ejecutarlo localmente

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements-dev.txt

python -m src.download_data
python -m src.build_mart
pytest -v
streamlit run app/dashboard.py
```
