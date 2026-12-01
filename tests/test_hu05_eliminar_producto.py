"""HU-05: Eliminar producto (Delete)."""
import pytest

from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-05")


@pytest.mark.tipo("Camino feliz")
def test_eliminar_producto(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    confirmar = lista.ir_a_eliminar("Salami Induveca 1 lb")
    assert "Salami Induveca 1 lb" in confirmar.texto()

    lista = confirmar.confirmar()
    assert 'Producto "Salami Induveca 1 lb" eliminado.' in lista.mensajes("ok")
    assert lista.fila_de("Salami Induveca 1 lb") is None
    assert len(lista.nombres()) == 4


@pytest.mark.tipo("Negativa")
def test_cancelar_eliminacion(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista = lista.ir_a_eliminar("Refresco Rojo 2L").cancelar()

    assert lista.fila_de("Refresco Rojo 2L") is not None
    assert len(lista.nombres()) == 5


@pytest.mark.tipo("Negativa")
def test_eliminar_producto_inexistente(sesion, base_url):
    pagina = ProductosPage(sesion, base_url).ir("/productos/999/eliminar")
    assert pagina.buscar("id", "titulo-404").text == "Producto no encontrado"


@pytest.mark.tipo("Límites")
def test_eliminar_hasta_dejar_inventario_vacio(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    for nombre in list(lista.nombres()):
        lista = lista.ir_a_eliminar(nombre).confirmar()

    assert lista.nombres() == []
    assert lista.hay_mensaje_vacio()
    assert lista.buscar("id", "total-productos").text == "Total: 0"
