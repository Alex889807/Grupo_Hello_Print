import tkinter as tk
from datetime import date
import ttkbootstrap as ttk
from config.configuracion import Tipografias, colores
from views.componentes import CampoCombo, CampoFecha, VistaBase, botones, dialogos, formatos, formularios, iconos

class HojaAsistencia(tk.Frame):
    PESOS_COLUMNAS = (14, 14, 32, 40)
    ESTILOS_ESTADO = (('Presente', 'success'), ('Ausente', 'danger'), ('Justificado', 'warning'))

    def __init__(self, master, al_marcar, al_limpiar):
        super().__init__(master, bg=colores.FONDO)
        self._al_marcar = al_marcar
        self._al_limpiar = al_limpiar
        self._botones = {}
        self._icono_borrar = iconos.acciones(False, True)
        cabecera = tk.Frame(self, bg=colores.MORADO)
        cabecera.pack(fill='x', padx=(5, 22), pady=(0, 2))
        for columna, (titulo, peso) in enumerate(zip(('Acciones', 'Código', 'Participante', 'Estado'), self.PESOS_COLUMNAS)):
            cabecera.grid_columnconfigure(columna, weight=peso, uniform='columnas_asistencia')
            tk.Label(cabecera, text=titulo, bg=colores.MORADO, fg=colores.BLANCO, font=Tipografias.NEGRITA, anchor='center', pady=12).grid(row=0, column=columna, sticky='nsew', padx=2)
        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill='both', expand=True)
        self._lienzo = tk.Canvas(cuerpo, bg=colores.FONDO, highlightthickness=0, bd=0)
        barra = ttk.Scrollbar(cuerpo, orient='vertical', command=self._lienzo.yview)
        self._lienzo.configure(yscrollcommand=barra.set)
        barra.pack(side='right', fill='y')
        self._lienzo.pack(side='left', fill='both', expand=True)
        self._filas = tk.Frame(self._lienzo, bg=colores.FONDO)
        self._ventana_filas = self._lienzo.create_window((0, 0), window=self._filas, anchor='nw')
        self._filas.bind('<Configure>', self._actualizar_scroll_region)
        self._lienzo.bind('<Configure>', self._ajustar_ancho_lienzo)
        for zona in (self._lienzo, self._filas):
            zona.bind('<Enter>', self._activar_rueda)
            zona.bind('<Leave>', self._desactivar_rueda)

    def _actualizar_scroll_region(self, evento=None):
        self._lienzo.configure(scrollregion=self._lienzo.bbox('all'))

    def _ajustar_ancho_lienzo(self, evento):
        self._lienzo.itemconfigure(self._ventana_filas, width=evento.width)

    def _activar_rueda(self, _evento=None):
        self._lienzo.bind_all('<MouseWheel>', self._rueda_windows)
        self._lienzo.bind_all('<Button-4>', self._rueda_linux)
        self._lienzo.bind_all('<Button-5>', self._rueda_linux)

    def _desactivar_rueda(self, _evento=None):
        for evento in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            self._lienzo.unbind_all(evento)

    def _rueda_windows(self, evento):
        self._lienzo.yview_scroll(int(-evento.delta / 120), 'units')

    def _rueda_linux(self, evento):
        self._lienzo.yview_scroll(-1 if evento.num == 4 else 1, 'units')

    def destroy(self):
        try:
            self._desactivar_rueda()
        except tk.TclError:
            pass
        super().destroy()

    def mostrar(self, inscritos):
        for widget in self._filas.winfo_children():
            widget.destroy()
        self._botones.clear()
        for numero, inscrito in enumerate(inscritos):
            self._dibujar_fila(numero, inscrito)
        self._lienzo.configure(scrollregion=self._lienzo.bbox('all'))

    def _dibujar_fila(self, numero, inscrito):
        color = colores.BLANCO if numero % 2 == 0 else colores.FILA_ALTERNA
        id_inscripcion = inscrito.id_inscripcion
        fila = tk.Frame(self._filas, bg=color, highlightthickness=1, highlightbackground=colores.LINEA, bd=0)
        fila.pack(fill='x', padx=5, pady=3)
        for columna, peso in enumerate(self.PESOS_COLUMNAS):
            fila.grid_columnconfigure(columna, weight=peso, uniform='columnas_asistencia')
        acciones = tk.Frame(fila, bg=color)
        acciones.grid(row=0, column=0, sticky='nsew', padx=4, pady=7)
        boton_borrar = ttk.Button(acciones, image=self._icono_borrar, bootstyle='danger-link', width=2)
        boton_borrar.id_inscripcion = id_inscripcion
        boton_borrar.bind('<Button-1>', self._pulsar_borrar)
        boton_borrar.pack()
        tk.Label(fila, text=inscrito.codigo_unico, bg=color, fg=colores.TEXTO, font=Tipografias.NORMAL, anchor='center').grid(row=0, column=1, sticky='nsew', padx=4, pady=12)
        tk.Label(fila, text=inscrito.nombre_completo, bg=color, fg=colores.TEXTO, font=Tipografias.NORMAL, anchor='center', justify='center', wraplength=330).grid(row=0, column=2, sticky='nsew', padx=8, pady=12)
        grupo = tk.Frame(fila, bg=color)
        grupo.grid(row=0, column=3, sticky='nsew', padx=8, pady=7)
        botones = {}
        for indice, (estado, estilo_base) in enumerate(self.ESTILOS_ESTADO):
            grupo.grid_columnconfigure(indice, weight=1, uniform='botones_estado')
            estilo = estilo_base if inscrito.estado == estado else f'{estilo_base}-outline'
            boton = ttk.Button(grupo, text=estado, bootstyle=estilo)
            boton.id_inscripcion = id_inscripcion
            boton.estado_asistencia = estado
            boton.bind('<Button-1>', self._pulsar_estado)
            boton.grid(row=0, column=indice, sticky='ew', padx=3, pady=2)
            botones[estado] = (boton, estilo_base)
        self._botones[id_inscripcion] = botones

    def _pulsar_borrar(self, evento):
        self._al_limpiar(evento.widget.id_inscripcion)

    def _pulsar_estado(self, evento):
        self._al_marcar(evento.widget.id_inscripcion, evento.widget.estado_asistencia)

    def pintar_estado(self, id_inscripcion, estado):
        for nombre, (boton, estilo_base) in self._botones.get(id_inscripcion, {}).items():
            boton.configure(bootstyle=estilo_base if nombre == estado else f'{estilo_base}-outline')

class TomarAsistenciaPanel(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador, padding=(0, 14, 0, 0))
        self._talleres = {}
        self._estados = {}
        marco = ttk.Labelframe(self, text='Control de asistencia por sesión', padding=14)
        marco.pack(fill='x')
        self.campo_taller = self._registrar('taller', CampoCombo(marco, 'Taller', (), 'Taller del que tomarás asistencia.', ancho=48))
        self.campo_fecha = self._registrar('fecha', CampoFecha(marco, 'Fecha de la sesión', 'Día de la sesión. Un mismo taller puede tener varias sesiones, cada una con su fecha. No se puede elegir una fecha futura.', maxima=date.today()))
        formularios.distribuir(marco, [self.campo_taller, self.campo_fecha], columnas=2)
        botones.primario(marco, 'Ver lista', self.cargar_lista).grid(row=0, column=2, padx=10, pady=(24, 0), sticky='n')
        self.resumen = tk.Label(self, text='', bg=colores.FONDO, fg=colores.MORADO, font=Tipografias.NEGRITA, anchor='w')
        self.resumen.pack(fill='x', pady=(12, 4))
        self.hoja = HojaAsistencia(self, self.marcar, self.limpiar)
        self.hoja.pack(fill='both', expand=True)
        self.campo_fecha.establecer(date.today())
        self.campo_taller.al_cambiar(self.cargar_lista)
        self.campo_fecha.al_cambiar(self.cargar_lista)
        self.cargar_talleres()

    def cargar_talleres(self):
        talleres = self._leer(self.controlador.talleres_activos(), [])
        opciones = []
        for taller in talleres:
            opciones.append((f'{taller.tema} ({formatos.fecha(taller.fecha_inicio)})', taller.id_taller))
        self._talleres = formatos.mapa_unico(opciones)
        self.campo_taller.actualizar_valores(list(self._talleres))

    def _id_taller(self):
        return self._talleres.get(self.campo_taller.obtener())

    def cargar_lista(self):
        self._limpiar_errores()
        resultado = self.controlador.cargar_sesion(self._id_taller(), self.campo_fecha.obtener())
        if not resultado.exito:
            self._mostrar_fallo(resultado)
            self._estados = {}
            self.hoja.mostrar([])
            self._actualizar_resumen()
            return
        self._estados = {}
        for inscrito in resultado.datos:
            self._estados[inscrito.id_inscripcion] = inscrito.estado
        self.hoja.mostrar(resultado.datos)
        self._actualizar_resumen()

    def _actualizar_resumen(self):
        if not self._estados:
            self.resumen.configure(text='')
            return
        valores = list(self._estados.values())
        partes = []
        for estado in ('Presente', 'Ausente'):
            partes.append(f'{estado}s: {valores.count(estado)}')
        partes.append(f"Justificados: {valores.count('Justificado')}")
        partes.append(f'Sin marcar: {valores.count(None)}')
        self.resumen.configure(text='   ·   '.join(partes))

    def marcar(self, id_inscripcion, estado):
        resultado = self.controlador.marcar(self._id_taller(), self.campo_fecha.obtener(), id_inscripcion, estado)
        if not resultado.exito:
            self._mostrar_fallo(resultado)
            return
        self._estados[id_inscripcion] = estado
        self.hoja.pintar_estado(id_inscripcion, estado)
        self._actualizar_resumen()

    def limpiar(self, id_inscripcion):
        if not dialogos.confirmar('Borrar marca', '¿Borrar la marca de asistencia de esta sesión?'):
            return
        resultado = self.controlador.limpiar_marca(self._id_taller(), self.campo_fecha.obtener(), id_inscripcion)
        if not resultado.exito:
            self._mostrar_fallo(resultado)
            return
        self._estados[id_inscripcion] = None
        self.hoja.pintar_estado(id_inscripcion, None)
        self._actualizar_resumen()

class AsistenciasView(ttk.Frame):

    def __init__(self, master, controlador):
        super().__init__(master, padding=24)
        self.tomar = TomarAsistenciaPanel(self, controlador)
        self.tomar.pack(fill='both', expand=True)
