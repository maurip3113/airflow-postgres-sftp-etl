# 📦 Fintech Export Job --- Airflow + Postgres + SFTP

Pipeline de datos que extrae transferencias desde Postgres, genera un
archivo Excel y lo envía automáticamente a un servidor SFTP usando
Apache Airflow.

Proyecto demo orientado a escenarios reales de integración fintech /
data engineering.

------------------------------------------------------------------------

## 🏗️ Arquitectura

Servicios orquestados con Docker Compose:

-   **Postgres**: base de datos con transferencias
-   **Airflow**: orquestador del pipeline (DAG cada hora)
-   **Python job**: extracción + generación de Excel + envío SFTP
-   **SFTP server**: destino final del archivo

Flujo:

Postgres → Python → Excel → SFTP

------------------------------------------------------------------------

## ▶️ Cómo ejecutar

### 1. Clonar repositorio

``` bash
git clone https://github.com/TU_USUARIO/fintech-export-job.git
cd fintech-export-job
```

### 2. Crear archivo de entorno

``` bash
cp .env.example .env
```

Editar `.env` si querés cambiar credenciales o paths.

------------------------------------------------------------------------

### 3. Construir y levantar servicios

``` bash
docker compose up --build
```

Esperar a que todos los servicios estén en estado **Up**.

------------------------------------------------------------------------

### 4. Acceder a Airflow

-   URL: http://localhost:8080\
-   Usuario: `admin`\
-   Password: `admin`

Activar el DAG: **fintech_export_daily**

También podés ejecutarlo manualmente desde la UI.

------------------------------------------------------------------------

## 🧪 Datos de prueba

Al iniciar el contenedor de Postgres se ejecuta un script que:

-   crea la tabla `international_transactions`
-   inserta transferencias dummy

------------------------------------------------------------------------

## 📤 Resultado del pipeline

En cada ejecución del DAG:

1.  Se consultan las transferencias desde Postgres

2.  Se genera un archivo Excel con timestamp:

        transfers_YYYYMMDD_HHMMSS.xlsx

3.  El archivo se sube al servidor SFTP en:

        /home/foo/incoming/

------------------------------------------------------------------------

## 🛠️ Tecnologías utilizadas

-   Python 3
-   Apache Airflow
-   Docker & Docker Compose
-   PostgreSQL
-   Paramiko (SFTP)
-   Pandas
-   OpenPyXL

------------------------------------------------------------------------

## 🎯 Objetivo del proyecto

Simular un proceso típico de exportación de datos en entornos fintech /
BI:

-   extracción desde base relacional
-   generación de archivos
-   transferencia segura
-   orquestación con Airflow
-   ejecución en contenedores

------------------------------------------------------------------------

## 🚀 Posibles mejoras futuras

-   Uso de PythonOperator en vez de BashOperator
-   Configuración con Variables de Airflow
-   Manejo de errores y alertas por email
-   Logs centralizados
-   Versionado de archivos exportados
-   Tests del job de extracción