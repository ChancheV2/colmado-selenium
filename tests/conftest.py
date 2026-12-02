"""
Configuración común de las pruebas:
- Levanta la app Flask en un hilo aparte con una base de datos de prueba.
- Resetea la data antes de cada prueba para que no dependan unas de otras.
- Crea el navegador (Chrome) para cada prueba.
- Toma una captura de pantalla al final de cada escenario y la mete en el reporte HTML.
"""
import os
import re
import tempfile
import threading
from datetime import datetime

import pytest
from selenium import webdriver
from werkzeug.serving import make_server

from app.app import create_app
from tests.pages.login_page import LoginPage

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_CAPTURAS = os.path.join(RAIZ, "reportes", "capturas")
PUERTO = int(os.environ.get("PUERTO_PRUEBAS", "5055"))

USUARIO_VALIDO = "gabriel"
CLAVE_VALIDA = "Colmado2026"


# ---------------- Servidor y base de datos ----------------
@pytest.fixture(scope="session")
def app_flask():
    db = os.path.join(tempfile.mkdtemp(), "colmado_test.db")
    app = create_app(db_path=db)
    app.config["TESTING"] = True
    servidor = make_server("127.0.0.1", PUERTO, app, threaded=True)
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    yield app
    servidor.shutdown()


@pytest.fixture(scope="session")
def base_url(app_flask):
    return f"http://127.0.0.1:{PUERTO}"


@pytest.fixture(autouse=True)
def reset_db(app_flask):
    """Cada prueba arranca con los mismos 5 productos y el mismo usuario."""
    app_flask.init_db()


# ---------------- Navegador ----------------
@pytest.fixture
def driver(request):
    opciones = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS", "0") == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,860")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    navegador = webdriver.Chrome(options=opciones)
    navegador.implicitly_wait(3)
    request.node.driver = navegador  # para que el hook de capturas lo encuentre
    yield navegador
    navegador.quit()


@pytest.fixture
def sesion(driver, base_url):
    """Deja al usuario logueado y parado en la lista de productos."""
    LoginPage(driver, base_url).abrir().iniciar_sesion(USUARIO_VALIDO, CLAVE_VALIDA)
    return driver


# ---------------- Reporte HTML ----------------
def pytest_html_report_title(report):
    report.title = "Reporte de pruebas automatizadas – Colmado Don Gabo (Selenium)"


def pytest_configure(config):
    os.makedirs(CARPETA_CAPTURAS, exist_ok=True)
    # Datos que salen arriba en el resumen del reporte
    config._metadata_extra = {
        "Proyecto": "Colmado Don Gabo – Inventario",
        "Estudiante": "Gabriel Sánchez Reynoso (2024-0269)",
        "Materia": "Programación 3 – ITLA",
        "Fecha de ejecución": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }


def pytest_html_results_summary(prefix, summary, postfix, session):
    datos = getattr(session.config, "_metadata_extra", {})
    for clave, valor in datos.items():
        prefix.append(f"<p><strong>{clave}:</strong> {valor}</p>")


def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Historia</th>")
    cells.insert(2, "<th>Tipo de prueba</th>")


def pytest_html_results_table_row(report, cells):
    props = dict(report.user_properties)
    cells.insert(1, f"<td>{props.get('hu', '')}</td>")
    cells.insert(2, f"<td>{props.get('tipo', '')}</td>")


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    hu = item.get_closest_marker("hu")
    tipo = item.get_closest_marker("tipo")
    if hu:
        item.user_properties.append(("hu", hu.args[0]))
    if tipo:
        item.user_properties.append(("tipo", tipo.args[0]))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    reporte = resultado.get_result()
    if reporte.when != "call":
        return
    navegador = getattr(item, "driver", None)
    if navegador is None:
        return
    nombre = re.sub(r"[^\w\-]+", "_", item.name).strip("_")
    estado = "OK" if reporte.passed else "FALLO"
    ruta = os.path.join(CARPETA_CAPTURAS, f"{nombre}__{estado}.png")
    try:
        navegador.save_screenshot(ruta)
        png_b64 = navegador.get_screenshot_as_base64()
    except Exception:  # si el navegador ya se cayó, no rompemos el reporte
        return
    import pytest_html
    extras = getattr(reporte, "extras", [])
    extras.append(pytest_html.extras.png(png_b64, name=f"Captura – {nombre}"))
    extras.append(pytest_html.extras.text(f"URL final: {navegador.current_url}", name="URL"))
    reporte.extras = extras
