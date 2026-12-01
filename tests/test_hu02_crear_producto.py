"""HU-02: Registrar producto (Create)."""
import pytest

from tests.pages.productos_page import ProductosPage

pytestmark = pytest.mark.hu("HU-02")


@pytest.mark.tipo("Camino feliz")
def test_crear_producto_valido(sesion, base_url):
    lista = ProductosPage(sesion, base_url)
    form = lista.ir_a_nuevo()
    assert form.titulo() == "Nuevo producto"

    lista = form.llenar(nombre="Habichuelas Rojas 1 lb", categoria="Víveres",
                        precio="75.50", cantidad="36").guardar()

    assert 'Producto "Habichuelas Rojas 1 lb" registrado correctamente.' in lista.mensajes("ok")
    assert lista.datos_de("Habichuelas Rojas 1 lb") == {
        "nombre": "Habichuelas Rojas 1 lb", "categoria": "Víveres",
        "precio": "75.50", "cantidad": "36"}


@pytest.mark.tipo("Negativa")
def test_crear_producto_campos_vacios(sesion, base_url):
    lista = ProductosPage(sesion, base_url)
    form = lista.ir_a_nuevo()
    form.guardar()

    errores = form.mensajes("error")
    assert "El nombre es obligatorio." in errores
    assert "Selecciona una categoría válida." in errores
    assert "El precio es obligatorio." in errores
    assert "La cantidad es obligatoria." in errores
    assert form.ruta_actual() == "/productos/nuevo"
    assert len(ProductosPage(sesion, base_url).abrir().nombres()) == 5


@pytest.mark.tipo("Negativa")
def test_crear_producto_precio_no_numerico(sesion, base_url):
    form = ProductosPage(sesion, base_url).ir_a_nuevo()
    form.llenar(nombre="Galletas de soda", categoria="Snacks", precio="abc", cantidad="10")
    form.guardar()

    assert "El precio debe ser un número." in form.mensajes("error")
    # Los datos escritos no se pierden
    assert form.valor("nombre") == "Galletas de soda"


@pytest.mark.tipo("Límites")
def test_crear_producto_valores_minimos_permitidos(sesion, base_url):
    # Nombre de 3 caracteres, precio RD$ 1.00 y cantidad 0 son los mínimos válidos.
    # Primero se prueba con "Té" (2 caracteres, uno menos del mínimo) y se rechaza...
    form = ProductosPage(sesion, base_url).ir_a_nuevo()
    form.llenar(nombre="Té", categoria="Bebidas", precio="1", cantidad="0").guardar()
    assert "El nombre debe tener entre 3 y 50 caracteres." in form.mensajes("error")

    # ...y luego con "Ron" (3 caracteres, justo el mínimo) sí se guarda
    lista = form.llenar(nombre="Ron", categoria="Bebidas", precio="1.00", cantidad="0").guardar()
    assert lista.datos_de("Ron") == {"nombre": "Ron", "categoria": "Bebidas",
                                     "precio": "1.00", "cantidad": "0"}


@pytest.mark.tipo("Límites")
def test_crear_producto_valores_maximos_permitidos(sesion, base_url):
    nombre_50 = "Caja de cerveza Presidente grande 24 unidades frías"[:50]
    assert len(nombre_50) == 50
    lista = ProductosPage(sesion, base_url).ir_a_nuevo() \
        .llenar(nombre=nombre_50, categoria="Bebidas", precio="50000", cantidad="9999").guardar()

    assert lista.datos_de(nombre_50) == {"nombre": nombre_50, "categoria": "Bebidas",
                                         "precio": "50000.00", "cantidad": "9999"}


@pytest.mark.tipo("Límites")
@pytest.mark.parametrize("campo, valor, mensaje", [
    ("nombre", "N" * 51, "El nombre debe tener entre 3 y 50 caracteres."),
    ("precio", "0.99", "El precio debe estar entre RD$ 1.00 y RD$ 50,000.00."),
    ("precio", "50000.01", "El precio debe estar entre RD$ 1.00 y RD$ 50,000.00."),
    ("cantidad", "-1", "La cantidad debe estar entre 0 y 9999."),
    ("cantidad", "10000", "La cantidad debe estar entre 0 y 9999."),
], ids=["nombre_51", "precio_0.99", "precio_50000.01", "cantidad_-1", "cantidad_10000"])
def test_crear_producto_fuera_de_limites(sesion, base_url, campo, valor, mensaje):
    datos = {"nombre": "Producto de prueba", "categoria": "Otros",
             "precio": "100", "cantidad": "5"}
    datos[campo] = valor
    form = ProductosPage(sesion, base_url).ir_a_nuevo()
    form.llenar(**datos).guardar()

    assert form.mensajes("error") == [mensaje]
    assert form.ruta_actual() == "/productos/nuevo"
