"""HU-06: Cerrar sesión y proteger el acceso."""
import pytest

from tests.pages.login_page import LoginPage
from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-06")


@pytest.mark.tipo("Camino feliz")
def test_cerrar_sesion(sesion, base_url):
    ProductosPage(sesion, base_url).abrir().cerrar_sesion()
    login = LoginPage(sesion, base_url)

    assert login.esta_en_login()
    assert "Sesión cerrada correctamente." in login.mensajes("ok")


@pytest.mark.tipo("Negativa")
def test_entrar_a_productos_sin_sesion(driver, base_url):
    LoginPage(driver, base_url).ir("/productos")
    login = LoginPage(driver, base_url)

    assert login.esta_en_login()
    assert "Debes iniciar sesión para entrar." in login.mensajes("error")


@pytest.mark.tipo("Límites")
def test_volver_atras_despues_de_cerrar_sesion(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista.ir_a_nuevo()
    ProductosPage(sesion, base_url).abrir().cerrar_sesion()

    # Justo después del logout se intenta volver a una ruta protegida
    sesion.back()
    sesion.refresh()
    login = LoginPage(sesion, base_url)
    assert login.esta_en_login()
