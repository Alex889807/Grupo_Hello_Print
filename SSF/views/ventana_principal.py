import tkinter as tk
import traceback
from config.configuracion import Colores, Textos, Tipografias, colores
from controllers.asistencia_controller import AsistenciaController
from controllers.inscripcion_controller import InscripcionController
from controllers.participante_controller import ParticipanteController
from controllers.reporte_controller import ReporteController
from controllers.taller_controller import TallerController
from controllers.auditoria_controller import AuditoriaController
from controllers.usuario_controller import UsuarioController
from views.auditoria_view import AuditoriaView
from models.usuario_model import Usuario
from views.asistencias_view import AsistenciasView
from views.componentes import Botones, Dialogos, Imagenes, InsigniaRol, botones, color, dialogos, imagenes
from views.inicio_view import InicioView
from views.inscripciones_view import InscripcionesView
from views.participantes_view import ParticipantesView
from views.reportes_view import ReportesView
from views.talleres_view import TalleresView
from views.usuarios_view import UsuariosView

class Modulo:

    def __init__(self, nombre, vista, controlador, roles):
        self.nombre = nombre
        self.vista = vista
        self.controlador = controlador
        self.roles = roles


TODOS = ('Administrador', 'Coordinador', 'Voluntario')
MODULOS = (
    Modulo('Inicio', InicioView, ReporteController, TODOS),
    Modulo('Talleres', TalleresView, TallerController, TODOS),
    Modulo('Participantes', ParticipantesView, ParticipanteController, TODOS),
    Modulo('Inscripciones', InscripcionesView, InscripcionController, ('Coordinador', 'Voluntario')),
    Modulo('Asistencia', AsistenciasView, AsistenciaController, ('Voluntario',)),
    Modulo('Reportes', ReportesView, ReporteController, ('Administrador', 'Coordinador')),
    Modulo('Usuarios', UsuariosView, UsuarioController, ('Administrador',)),
    Modulo('Auditoría', AuditoriaView, AuditoriaController, ('Administrador',)),
)

class VentanaPrincipal(tk.Frame):
    ANCHO_MENU = 270
    TEXTO_MENU = '#FFFFFF'

    def __init__(self, master, usuario, al_cerrar_sesion):
        super().__init__(master, bg=colores.FONDO)
        self._usuario = usuario
        self._al_cerrar_sesion = al_cerrar_sesion
        self._modulos = []
        for modulo in MODULOS:
            if usuario.rol in modulo.roles:
                self._modulos.append(modulo)
        self._color_menu, self._color_menu_oscuro = self._colores_del_rol(usuario.rol)
        self._navegacion = {}
        self._construir_menu()
        self._construir_zona_derecha()
        self.ir_a('Inicio')

    def _colores_del_rol(self, rol):
        if rol == 'Administrador':
            return (colores.MORADO, colores.MORADO_OSCURO)
        if rol == 'Voluntario':
            return ('#087F86', '#05636A')
        if rol == 'Coordinador':
            return (colores.ROL_COORDINADOR, '#55585E')
        return (colores.MORADO, colores.MORADO_OSCURO)

    def _construir_menu(self):
        lateral = tk.Frame(self, bg=self._color_menu, width=self.ANCHO_MENU)
        lateral.pack(side='left', fill='y')
        lateral.pack_propagate(False)
        caja_logo = tk.Frame(lateral, bg=colores.BLANCO)
        caja_logo.pack(fill='x')
        self._logo = imagenes.logo(125)
        tk.Label(caja_logo, image=self._logo, bg=colores.BLANCO).pack(pady=12)
        tk.Frame(lateral, bg=colores.BLANCO, height=4).pack(fill='x')
        tk.Label(lateral, text='MENÚ', bg=self._color_menu, fg=self.TEXTO_MENU, font=('Segoe UI', 9, 'bold')).pack(anchor='w', padx=26, pady=(20, 8))
        for modulo in self._modulos:
            elemento = tk.Frame(lateral, bg=self._color_menu)
            elemento.pack(fill='x')
            franja = tk.Frame(elemento, bg=self._color_menu, width=5)
            franja.pack(side='left', fill='y')
            boton = tk.Button(elemento, text=modulo.nombre, anchor='w', relief='flat', bd=0, bg=self._color_menu, fg='white', activebackground=self._color_menu_oscuro, activeforeground='white', cursor='hand2', font=('Segoe UI', 11), padx=20, pady=12)
            boton.nombre_modulo = modulo.nombre
            boton.bind('<Button-1>', self._ir_al_modulo)
            boton.pack(side='left', fill='x', expand=True)
            self._navegacion[modulo.nombre] = (boton, franja)
        pie = tk.Frame(lateral, bg=self._color_menu)
        pie.pack(side='bottom', fill='x', padx=26, pady=20)
        tk.Frame(pie, bg=colores.BLANCO, height=1).pack(fill='x', pady=(0, 12))
        tk.Label(pie, text='Área de Prevención\nde Violencia\nSede La Paz', bg=self._color_menu, fg=self.TEXTO_MENU, font=Tipografias.PEQUENA, justify='left', anchor='w').pack(anchor='w')

    def _ir_al_modulo(self, evento):
        self.ir_a(evento.widget.nombre_modulo)

    def _construir_zona_derecha(self):
        derecha = tk.Frame(self, bg=colores.FONDO)
        derecha.pack(side='left', fill='both', expand=True)
        barra = tk.Frame(derecha, bg=colores.BLANCO, height=82)
        barra.pack(fill='x')
        barra.pack_propagate(False)
        tk.Frame(derecha, bg=colores.TURQUESA, height=3).pack(fill='x')
        titulos = tk.Frame(barra, bg=colores.BLANCO)
        titulos.pack(side='left', padx=26, fill='y')
        self._titulo = tk.Label(titulos, text='', bg=colores.BLANCO, fg=colores.MORADO, font=Tipografias.TITULO, anchor='w')
        self._titulo.pack(anchor='w', pady=(14, 0))
        self._subtitulo = tk.Label(titulos, text='', bg=colores.BLANCO, fg=colores.GRIS, font=Tipografias.PEQUENA, anchor='w')
        self._subtitulo.pack(anchor='w')
        botones.contorno_peligro(barra, 'Cerrar sesión', self._cerrar_sesion).pack(side='right', padx=(10, 22))
        self._construir_identidad(barra)
        self._contenido = tk.Frame(derecha, bg=colores.FONDO)
        self._contenido.pack(fill='both', expand=True)

    def _construir_identidad(self, barra):
        color = colores.color_de_rol(self._usuario.rol)
        marco = tk.Frame(barra, bg=colores.BLANCO)
        marco.pack(side='right')
        avatar = tk.Canvas(marco, width=44, height=44, bg=colores.BLANCO, highlightthickness=0)
        avatar.create_oval(2, 2, 42, 42, fill=color, outline=color)
        avatar.create_text(22, 22, text=self._usuario.nombre[:1].upper(), fill='white', font=('Segoe UI', 16, 'bold'))
        avatar.pack(side='left', padx=(0, 10))
        datos = tk.Frame(marco, bg=colores.BLANCO)
        datos.pack(side='left')
        tk.Label(datos, text=self._usuario.nombre, bg=colores.BLANCO, fg=colores.TEXTO, font=Tipografias.NEGRITA, anchor='e').pack(anchor='e', pady=(2, 0))
        InsigniaRol(datos, self._usuario.rol).pack(anchor='e', pady=(2, 0))

    def ir_a(self, nombre):
        modulo = None
        for elemento in self._modulos:
            if elemento.nombre == nombre:
                modulo = elemento
                break
        if modulo is None:
            return
        for clave, (boton, franja) in self._navegacion.items():
            activo = clave == nombre
            boton.configure(bg=self._color_menu_oscuro if activo else self._color_menu)
            franja.configure(bg=colores.BLANCO if activo else self._color_menu)
        for widget in self._contenido.winfo_children():
            widget.destroy()
        self._titulo.configure(text=nombre)
        self._subtitulo.configure(text=Textos.SUBTITULOS.get(nombre, ''))
        try:
            controlador = modulo.controlador(self._usuario)
            modulo.vista(self._contenido, controlador).pack(fill='both', expand=True)
        except Exception as error:
            traceback.print_exc()
            dialogos.error('Error inesperado', f'No se pudo abrir «{nombre}».\n\n{error}')

    def _cerrar_sesion(self):
        if dialogos.confirmar('Cerrar sesión', '¿Deseas cerrar tu sesión?'):
            self._al_cerrar_sesion()
