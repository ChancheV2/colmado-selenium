from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from tests.pages.base_page import BasePage


class ProductosPage(BasePage):
    """Lista de productos + búsqueda (Read) y acceso a crear/editar/eliminar."""
    BTN_NUEVO = (By.ID, "btn-nuevo")
    CAMPO_BUSCAR = (By.ID, "buscar")
    BTN_BUSCAR = (By.ID, "btn-buscar")
    FILAS = (By.CSS_SELECTOR, "#tabla-productos tbody tr")
    SIN_RESULTADOS = (By.ID, "sin-resultados")
    BTN_LOGOUT = (By.ID, "btn-logout")
    USUARIO_ACTIVO = (By.ID, "usuario-activo")

    def abrir(self):
        self.ir("/productos")
        return self

    def nombres(self):
        return [f.find_element(By.CSS_SELECTOR, ".col-nombre").text
                for f in self.driver.find_elements(*self.FILAS)]

    def fila_de(self, nombre):
        for f in self.driver.find_elements(*self.FILAS):
            if f.find_element(By.CSS_SELECTOR, ".col-nombre").text == nombre:
                return f
        return None

    def datos_de(self, nombre):
        f = self.fila_de(nombre)
        if f is None:
            return None
        return {
            "nombre": f.find_element(By.CSS_SELECTOR, ".col-nombre").text,
            "categoria": f.find_element(By.CSS_SELECTOR, ".col-categoria").text,
            "precio": f.find_element(By.CSS_SELECTOR, ".col-precio").text,
            "cantidad": f.find_element(By.CSS_SELECTOR, ".col-cantidad").text,
        }

    def buscar_producto(self, texto):
        self.escribir(*self.CAMPO_BUSCAR, texto)
        self.clic(*self.BTN_BUSCAR)
        return self

    def hay_mensaje_vacio(self):
        return len(self.driver.find_elements(*self.SIN_RESULTADOS)) == 1

    def ir_a_nuevo(self):
        self.clic(*self.BTN_NUEVO)
        return ProductoFormPage(self.driver, self.base_url)

    def ir_a_editar(self, nombre):
        self.fila_de(nombre).find_element(By.CSS_SELECTOR, ".btn-editar").click()
        self._pausa()
        return ProductoFormPage(self.driver, self.base_url)

    def ir_a_eliminar(self, nombre):
        self.fila_de(nombre).find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
        self._pausa()
        return EliminarPage(self.driver, self.base_url)

    def cerrar_sesion(self):
        self.clic(*self.BTN_LOGOUT)


class ProductoFormPage(BasePage):
    """Formulario usado para crear y para editar."""
    NOMBRE = (By.ID, "nombre")
    CATEGORIA = (By.ID, "categoria")
    PRECIO = (By.ID, "precio")
    CANTIDAD = (By.ID, "cantidad")
    GUARDAR = (By.ID, "btn-guardar")
    TITULO = (By.ID, "titulo-form")

    def llenar(self, nombre=None, categoria=None, precio=None, cantidad=None):
        if nombre is not None:
            self.escribir(*self.NOMBRE, nombre)
        if categoria is not None:
            Select(self.buscar(*self.CATEGORIA)).select_by_value(categoria)
            self._pausa()
        if precio is not None:
            self.escribir(*self.PRECIO, precio)
        if cantidad is not None:
            self.escribir(*self.CANTIDAD, cantidad)
        return self

    def guardar(self):
        self.clic(*self.GUARDAR)
        return ProductosPage(self.driver, self.base_url)

    def titulo(self):
        return self.buscar(*self.TITULO).text

    def valor(self, campo):
        return self.buscar(*getattr(self, campo.upper())).get_attribute("value")


class EliminarPage(BasePage):
    CONFIRMAR = (By.ID, "btn-confirmar-eliminar")
    CANCELAR = (By.ID, "btn-cancelar-eliminar")
    TEXTO = (By.ID, "texto-confirmacion")

    def confirmar(self):
        self.clic(*self.CONFIRMAR)
        return ProductosPage(self.driver, self.base_url)

    def cancelar(self):
        self.clic(*self.CANCELAR)
        return ProductosPage(self.driver, self.base_url)

    def texto(self):
        return self.buscar(*self.TEXTO).text
