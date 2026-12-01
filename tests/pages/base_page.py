"""Page Object base: métodos comunes para todas las páginas."""
import os
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# PAUSA permite ver las pruebas más lento (útil para grabar el video). Ej: PAUSA=0.6
PAUSA = float(os.environ.get("PAUSA", "0"))


class BasePage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 8)

    def ir(self, ruta):
        self.driver.get(self.base_url + ruta)
        self._pausa()
        return self

    def _pausa(self):
        if PAUSA:
            time.sleep(PAUSA)

    def buscar(self, by, valor):
        return self.wait.until(EC.visibility_of_element_located((by, valor)))

    def escribir(self, by, valor, texto):
        campo = self.buscar(by, valor)
        campo.clear()
        campo.send_keys(texto)
        self._pausa()

    def clic(self, by, valor):
        self.wait.until(EC.element_to_be_clickable((by, valor))).click()
        self._pausa()

    def mensajes(self, tipo=None):
        """Devuelve el texto de las alertas en pantalla (ok / error)."""
        selector = ".alerta" if tipo is None else f".alerta-{tipo}"
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, selector)]

    def ruta_actual(self):
        return self.driver.current_url.replace(self.base_url, "")
