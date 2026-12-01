"""HU-03: Consultar y buscar productos (Read)."""
import pytest

from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-03")

INICIALES = ["Refresco Rojo 2L", "Arroz Selecto 5 lb", "Salami Induveca 1 lb",
             "Leche Rica 1L", "Cloro 1 galón"]


@pytest.mark.tipo("Camino feliz")
def test_listar_productos(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    assert lista.nombres() == INICIALES
    assert lista.buscar(*("id", "total-productos")).text == "Total: 5"


@pytest.mark.tipo("Camino feliz")
def test_buscar_por_nombre_y_categoria(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista.buscar_producto("arroz")
    assert lista.nombres() == ["Arroz Selecto 5 lb"]

    lista.buscar_producto("Víveres")
    assert lista.nombres() == ["Arroz Selecto 5 lb", "Salami Induveca 1 lb"]


@pytest.mark.tipo("Negativa")
def test_buscar_producto_inexistente(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista.buscar_producto("Plátano verde")

    assert lista.hay_mensaje_vacio()
    assert lista.nombres() == []


@pytest.mark.tipo("Límites")
def test_buscar_con_50_caracteres_permitido(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista.buscar_producto("x" * 50)

    assert lista.mensajes("error") == []
    assert lista.hay_mensaje_vacio()


@pytest.mark.tipo("Límites")
def test_buscar_con_51_caracteres_rechazado(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista.buscar_producto("x" * 51)

    assert "La búsqueda no puede tener más de 50 caracteres." in lista.mensajes("error")
    # Al rechazarse, se muestra la lista completa
    assert lista.nombres() == INICIALES
