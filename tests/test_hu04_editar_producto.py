"""HU-04: Editar producto (Update)."""
import pytest

from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-04")


@pytest.mark.tipo("Camino feliz")
def test_editar_producto_valido(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    form = lista.ir_a_editar("Leche Rica 1L")
    assert form.titulo() == "Editar producto"
    assert form.valor("precio") == "80.00"

    lista = form.llenar(nombre="Leche Rica 1L Descremada", precio="92.75", cantidad="18").guardar()

    assert 'Producto "Leche Rica 1L Descremada" actualizado correctamente.' in lista.mensajes("ok")
    assert lista.datos_de("Leche Rica 1L Descremada") == {
        "nombre": "Leche Rica 1L Descremada", "categoria": "Lácteos",
        "precio": "92.75", "cantidad": "18"}
    assert lista.fila_de("Leche Rica 1L") is None


@pytest.mark.tipo("Negativa")
def test_editar_producto_nombre_vacio(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    form = lista.ir_a_editar("Cloro 1 galón")
    form.llenar(nombre="").guardar()

    assert "El nombre es obligatorio." in form.mensajes("error")
    # El producto original no cambia
    lista = ProductosPage(sesion, base_url).abrir()
    assert lista.datos_de("Cloro 1 galón")["precio"] == "120.00"


@pytest.mark.tipo("Negativa")
def test_editar_producto_inexistente(sesion, base_url):
    lista = ProductosPage(sesion, base_url).ir("/productos/999/editar")
    assert lista.buscar("id", "titulo-404").text == "Producto no encontrado"


@pytest.mark.tipo("Límites")
def test_editar_cantidad_al_maximo_permitido(sesion, base_url):
    lista = ProductosPage(sesion, base_url).abrir()
    lista = lista.ir_a_editar("Refresco Rojo 2L").llenar(cantidad="9999").guardar()
    assert lista.datos_de("Refresco Rojo 2L")["cantidad"] == "9999"


@pytest.mark.tipo("Límites")
@pytest.mark.parametrize("campo, valor, mensaje", [
    ("cantidad", "10000", "La cantidad debe estar entre 0 y 9999."),
    ("precio", "50000.01", "El precio debe estar entre RD$ 1.00 y RD$ 50,000.00."),
    ("nombre", "Pa", "El nombre debe tener entre 3 y 50 caracteres."),
], ids=["cantidad_10000", "precio_50000.01", "nombre_2"])
def test_editar_fuera_de_limites(sesion, base_url, campo, valor, mensaje):
    lista = ProductosPage(sesion, base_url).abrir()
    form = lista.ir_a_editar("Arroz Selecto 5 lb")
    form.llenar(**{campo: valor}).guardar()

    assert form.mensajes("error") == [mensaje]
    lista = ProductosPage(sesion, base_url).abrir()
    assert lista.datos_de("Arroz Selecto 5 lb") == {
        "nombre": "Arroz Selecto 5 lb", "categoria": "Víveres",
        "precio": "210.00", "cantidad": "40"}
