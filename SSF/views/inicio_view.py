import tkinter as tk
from config.configuracion import Colores, Tipografias, colores
from controllers.reporte_controller import ReporteController, ResumenPanel
from views.componentes import EncabezadoSeccion, TarjetaIndicador, VistaBase, color

class TarjetaPaso(tk.Frame):

    def __init__(self, master, numero, titulo, descripcion):
        super().__init__(master, bg=colores.BLANCO, highlightbackground=colores.LINEA, highlightthickness=1)
        circulo = tk.Canvas(self, width=34, height=34, bg=colores.BLANCO, highlightthickness=0)
        circulo.create_oval(2, 2, 32, 32, fill=colores.TURQUESA, outline=colores.TURQUESA)
        circulo.create_text(17, 17, text=str(numero), fill='white', font=('Segoe UI', 12, 'bold'))
        circulo.pack(anchor='w', padx=14, pady=(14, 6))
        tk.Label(self, text=titulo, bg=colores.BLANCO, fg=colores.MORADO, font=('Segoe UI', 11, 'bold'), anchor='w').pack(fill='x', padx=14)
        tk.Label(self, text=descripcion, bg=colores.BLANCO, fg=colores.GRIS, font=Tipografias.PEQUENA, anchor='w', justify='left', wraplength=190).pack(fill='x', padx=14, pady=(2, 16))

class InicioView(VistaBase):
    PASOS_ADMINISTRADOR = (('Crea las cuentas', 'En «Usuarios» registra, activa y desactiva coordinadores y voluntarios.'), ('Supervisa los talleres', 'Consulta la planificación sin modificar las operaciones.'), ('Revisa los reportes', 'Consulta la evolución de asistencia por sesión.'), ('Controla la actividad', 'En «Auditoría» revisa y exporta los movimientos del sistema.'))
    PASOS_COORDINADOR = (('Revisa voluntarios', 'El administrador crea sus cuentas; tú puedes asignarlos a los talleres.'), ('Crea talleres', 'Define tema, fechas, horarios, lugar y voluntario responsable.'), ('Registra e inscribe', 'Agrega participantes e inscríbelos en los talleres.'), ('Supervisa reportes', 'Consulta los resultados y la evolución de asistencia por sesión.'))
    PASOS_VOLUNTARIO = (('Revisa tus talleres', 'Consulta los talleres que tienes asignados.'), ('Consulta participantes', 'Solo ves el código único, el nombre y el taller; no ves datos personales.'), ('Gestiona inscripciones', 'Inscribe a las personas en tus talleres asignados.'), ('Toma asistencia', 'Marca Presente, Ausente o Justificado en cada sesión.'))

    def __init__(self, master, controlador):
        super().__init__(master, controlador, padding=26)
        usuario = controlador.usuario
        if controlador.es_administrador:
            mensaje = 'Como administrador puedes gestionar las cuentas, supervisar los módulos y consultar la auditoría del sistema.'
            pasos = self.PASOS_ADMINISTRADOR
        elif controlador.es_coordinador:
            mensaje = 'Como coordinador puedes organizar talleres, participantes e inscripciones, y consultar los reportes de asistencia.'
            pasos = self.PASOS_COORDINADOR
        else:
            mensaje = 'Aquí puedes consultar tus talleres asignados, consultar participantes, gestionar inscripciones y tomar asistencia.'
            pasos = self.PASOS_VOLUNTARIO
        EncabezadoSeccion(self, f'¡Bienvenido/a, {usuario.nombre}!', mensaje).pack(anchor='w', pady=(0, 20))
        resumen = self._leer(controlador.resumen_panel(), ResumenPanel(0, 0, 0, None))
        self._construir_tarjetas(resumen)
        self._construir_guia(pasos)

    def _construir_tarjetas(self, resumen):
        porcentaje = self.controlador.formatear_porcentaje(resumen.porcentaje_asistencia)
        fila = tk.Frame(self, bg=colores.FONDO)
        fila.pack(fill='x')
        tarjetas = (('Talleres activos', resumen.talleres_activos, colores.MORADO), ('Participantes', resumen.participantes, colores.TURQUESA), ('Inscripciones', resumen.inscripciones, colores.GRIS), ('Asistencia general', porcentaje, colores.MORADO_OSCURO))
        for columna, (titulo, valor, color) in enumerate(tarjetas):
            fila.columnconfigure(columna, weight=1, uniform='tarjetas')
            TarjetaIndicador(fila, titulo, valor, color).grid(row=0, column=columna, padx=8, sticky='nsew')

    def _construir_guia(self, pasos):
        tk.Label(self, text='Guía rápida', bg=colores.FONDO, fg=colores.MORADO, font=('Segoe UI', 13, 'bold')).pack(anchor='w', pady=(28, 10))
        fila = tk.Frame(self, bg=colores.FONDO)
        fila.pack(fill='x')
        for indice, (titulo, descripcion) in enumerate(pasos):
            fila.columnconfigure(indice, weight=1, uniform='pasos')
            TarjetaPaso(fila, indice + 1, titulo, descripcion).grid(row=0, column=indice, padx=8, sticky='nsew')
