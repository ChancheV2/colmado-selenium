# Colmado Don Gabo – Pruebas automatizadas con Selenium

Tarea 4 de Programación 3 (ITLA) – Módulo 6: Pruebas de Software
Gabriel Sánchez Reynoso · 2024-0269

## De qué va el proyecto

Es una app web para manejar el inventario de un colmado. Tiene login y un CRUD de productos (nombre, categoría, precio y cantidad). Sobre esa app hice las pruebas automatizadas con **Selenium en Python**, usando **pytest** como framework y **pytest-html** para el reporte.

- **App:** Flask + SQLite
- **Pruebas:** Selenium WebDriver (Chrome) + pytest, con patrón Page Object
- **Reporte:** HTML con una captura de pantalla automática por cada escenario
- **Historias de usuario:** en el tablero de Jira (enlace abajo)

## Enlaces

- Tablero de Jira: https://gabriel-sanchez-itla.atlassian.net/jira/software/projects/SCRUM/summary?atlOrigin=eyJpIjoiOTk3MmZiMzMyYWRkNDJkMGJhNjMxYWEwMjExNTdmOTkiLCJwIjoiaiJ9
- Video demostrativo: https://youtu.be/SgABry9ywR0

## Cómo correrlo

Necesitas Python 3.10+ y Google Chrome instalado. Selenium descarga solo el driver que hace falta.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / Mac
source .venv/bin/activate

pip install -r requirements.txt
```

**Usar la app a mano:**

```bash
python run.py
```

Abre http://127.0.0.1:5000 · usuario `gabriel` · contraseña `Colmado2026`

**Correr las pruebas:**

```bash
pytest
```

Las pruebas levantan la app solas en el puerto 5055 con una base de datos aparte, y la reinician antes de cada caso para que no dependan una de otra.

Al terminar quedan:
- `reportes/reporte.html` → reporte con resultados, historia, tipo de prueba y la captura de cada caso
- `reportes/capturas/` → las capturas en PNG

Opciones útiles:

| Variable | Para qué | Ejemplo (PowerShell) |
|---|---|---|
| `PAUSA` | Hace las pruebas más lentas para verlas (segundos entre pasos) | `$env:PAUSA="0.7"; pytest` |
| `HEADLESS` | Corre Chrome sin ventana | `$env:HEADLESS="1"; pytest` |

## Historias de usuario y pruebas

Son 6 historias y 34 casos de prueba. Cada historia tiene camino feliz, prueba negativa y prueba de límites.

| Historia | Camino feliz | Negativa | Límites | Archivo |
|---|---|---|---|---|
| HU-01 Inicio de sesión | 1 | 2 | 2 | `tests/test_hu01_login.py` |
| HU-02 Registrar producto | 1 | 2 | 7 | `tests/test_hu02_crear_producto.py` |
| HU-03 Consultar y buscar | 2 | 1 | 2 | `tests/test_hu03_consultar_productos.py` |
| HU-04 Editar producto | 1 | 2 | 4 | `tests/test_hu04_editar_producto.py` |
| HU-05 Eliminar producto | 1 | 2 | 1 | `tests/test_hu05_eliminar_producto.py` |
| HU-06 Cerrar sesión / acceso | 1 | 1 | 1 | `tests/test_hu06_sesion.py` |

El detalle de cada historia con sus criterios de aceptación y rechazo está en Jira (y una copia en `docs/historias_de_usuario.md`).

### Límites que se prueban

| Campo | Mínimo | Máximo |
|---|---|---|
| Usuario | 4 caracteres | 20 caracteres |
| Contraseña | 6 caracteres | 20 caracteres |
| Nombre del producto | 3 caracteres | 50 caracteres |
| Precio | RD$ 1.00 | RD$ 50,000.00 |
| Cantidad | 0 | 9999 |
| Búsqueda | – | 50 caracteres |

## Estructura

```
├── app/
│   ├── app.py              # app Flask (login + CRUD)
│   ├── templates/          # vistas HTML
│   └── static/estilos.css
├── tests/
│   ├── conftest.py         # servidor de prueba, navegador, capturas y reporte
│   ├── pages/              # Page Objects (login, productos, formulario, eliminar)
│   └── test_hu0X_*.py      # un archivo por historia de usuario
├── docs/
│   ├── historias_de_usuario.md
│   └── jira_historias.csv  # para importar las historias a Jira
├── reportes/               # se genera al correr pytest
├── pytest.ini
├── requirements.txt
└── run.py
```
