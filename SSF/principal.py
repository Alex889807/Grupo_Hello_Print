import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from config.configuracion import Colores, Textos, colores
from controllers.login_controller import LoginController
from models.conexion import ErrorBaseDatos, conexion
from models.migracion_model import ErrorMigracion, migracion_model
from views.componentes import TemaSSF, tema_ssf
from views.login_view import LoginView
from views.ventana_principal import VentanaPrincipal

class Aplicacion(ttk.Window):
    ANCHO = 1280
    ALTO = 800
    ANCHO_MINIMO = 1060
    ALTO_MINIMO = 700

    def __init__(self):
        super().__init__(themename='litera')
        tema_ssf.aplicar()
        self.title(Textos.TITULO_VENTANA)
        self.configure(bg=colores.FONDO)
        self._ajustar_tamano()
        self._pantalla = None
        self._controlador_login = LoginController()
        self.mostrar_login()

    def _ajustar_tamano(self):
        ancho = min(self.ANCHO, self.winfo_screenwidth() - 60)
        alto = min(self.ALTO, self.winfo_screenheight() - 100)
        x = (self.winfo_screenwidth() - ancho) // 2
        y = max((self.winfo_screenheight() - alto) // 2 - 20, 0)
        self.geometry(f'{ancho}x{alto}+{x}+{y}')
        self.minsize(min(self.ANCHO_MINIMO, ancho), min(self.ALTO_MINIMO, alto))

    def _limpiar(self):
        if self._pantalla is not None:
            self._pantalla.destroy()
            self._pantalla = None

    def mostrar_login(self):
        self._limpiar()
        self._pantalla = LoginView(self, self._controlador_login, self.mostrar_principal)
        self._pantalla.pack(fill='both', expand=True)

    def mostrar_principal(self, usuario):
        self._limpiar()
        self._pantalla = VentanaPrincipal(self, usuario, self.mostrar_login)
        self._pantalla.pack(fill='both', expand=True)

def main():
    try:
        conexion.verificar()
        resumen_migracion = migracion_model.aplicar_mejoras()
        if resumen_migracion['columna_activo_agregada'] or resumen_migracion['codigos_actualizados']:
            print(
                'Actualización de base completada: '
                f"{resumen_migracion['codigos_actualizados']} códigos normalizados."
            )
    except (ErrorBaseDatos, ErrorMigracion) as error:
        mensaje = getattr(error, 'mensaje', str(error))
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            'No se pudo preparar SGP-Violencia',
            f'{mensaje}\n\nRevisa MySQL/XAMPP, la configuración y que la base sgp_violencia tenga las tablas del proyecto.'
        )
        raiz.destroy()
        raise SystemExit(1)
    Aplicacion().mainloop()
if __name__ == '__main__':
    main()
