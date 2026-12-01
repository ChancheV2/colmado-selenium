from selenium.webdriver.common.by import By

from tests.pages.base_page import BasePage


class LoginPage(BasePage):
    USUARIO = (By.ID, "usuario")
    CLAVE = (By.ID, "clave")
    BOTON = (By.ID, "btn-login")

    def abrir(self):
        self.ir("/login")
        return self

    def iniciar_sesion(self, usuario, clave):
        self.escribir(*self.USUARIO, usuario)
        self.escribir(*self.CLAVE, clave)
        self.clic(*self.BOTON)
        return self

    def esta_en_login(self):
        return self.ruta_actual().startswith("/login") and \
            len(self.driver.find_elements(*self.BOTON)) == 1
