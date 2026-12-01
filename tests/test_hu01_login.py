"""HU-01: Inicio de sesión."""
import pytest

from tests.conftest import CLAVE_VALIDA, USUARIO_VALIDO
from tests.pages.login_page import LoginPage
from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-01")


@pytest.mark.tipo("Camino feliz")
def test_login_exitoso(driver, base_url):
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion(USUARIO_VALIDO, CLAVE_VALIDA)

    productos = ProductosPage(driver, base_url)
    assert productos.ruta_actual().startswith("/productos")
    assert "Bienvenido, Gabriel Sánchez." in productos.mensajes("ok")
    assert productos.buscar(*ProductosPage.USUARIO_ACTIVO).text == "Gabriel Sánchez"


@pytest.mark.tipo("Negativa")
def test_login_clave_incorrecta(driver, base_url):
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion(USUARIO_VALIDO, "ClaveMala99")

    assert login.esta_en_login()
    assert "Usuario o contraseña incorrectos." in login.mensajes("error")


@pytest.mark.tipo("Negativa")
def test_login_campos_vacios(driver, base_url):
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("", "")

    assert login.esta_en_login()
    assert "Usuario y contraseña son obligatorios." in login.mensajes("error")


@pytest.mark.tipo("Límites")
def test_login_usuario_bajo_el_minimo(driver, base_url):
    # El usuario debe tener entre 4 y 20 caracteres: 3 está justo debajo del mínimo
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("gab", CLAVE_VALIDA)

    assert login.esta_en_login()
    assert "El usuario debe tener entre 4 y 20 caracteres." in login.mensajes("error")


@pytest.mark.tipo("Límites")
def test_login_clave_sobre_el_maximo(driver, base_url):
    # La contraseña admite hasta 20 caracteres: 21 está justo encima del máximo
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion(USUARIO_VALIDO, "C" * 21)

    assert login.esta_en_login()
    assert "La contraseña debe tener entre 6 y 20 caracteres." in login.mensajes("error")
