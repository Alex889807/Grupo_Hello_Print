import tkinter as tk
from datetime import date
from tkinter import messagebox
import ttkbootstrap as ttk
from PIL import Image, ImageDraw, ImageTk
from tkcalendar import Calendar
from ttkbootstrap.style import ThemeDefinition
from config.configuracion import Colores, Rutas, Tipografias, colores
from utils.validaciones import Validador, validador

class TemaSSF:
    NOMBRE = 'ssf'
    ALTO_FILA_TABLA = 36

    def definicion(self):
        return ThemeDefinition(name=self.NOMBRE, themetype='light', colors={'primary': colores.MORADO, 'secondary': colores.GRIS, 'success': colores.TURQUESA, 'info': '#4DB8BE', 'warning': colores.ADVERTENCIA, 'danger': colores.ERROR, 'light': '#EFE6F2', 'dark': colores.TEXTO, 'bg': colores.FONDO, 'fg': colores.TEXTO, 'selectbg': '#E3C9E8', 'selectfg': colores.TEXTO, 'border': '#D5C6DA', 'inputfg': colores.TEXTO, 'inputbg': colores.BLANCO, 'active': '#EADCEE'})

    def aplicar(self):
        estilo = ttk.Style()
        try:
            estilo.register_theme(self.definicion())
            estilo.theme_use(self.NOMBRE)
        except Exception:
            pass
        for nombre in ('Treeview', 'primary.Treeview'):
            try:
                estilo.configure(nombre, rowheight=self.ALTO_FILA_TABLA, font=Tipografias.NORMAL)
            except Exception:
                pass

class Color:

    def aclarar(self, color, factor=0.8):
        canales = []
        for posicion in (1, 3, 5):
            canales.append(int(color[posicion:posicion + 2], 16))
        mezclados = []
        for canal in canales:
            mezclados.append(int(canal + (255 - canal) * factor))
        return '#{:02X}{:02X}{:02X}'.format(mezclados[0], mezclados[1], mezclados[2])

class Imagenes:
    _cache = {}

    def logo(self, altura):
        clave = ('logo', altura)
        if clave not in self._cache:
            imagen = Image.open(Rutas.LOGO).convert('RGB')
            ancho = int(imagen.width * altura / imagen.height)
            imagen = imagen.resize((ancho, altura), Image.Resampling.LANCZOS)
            self._cache[clave] = ImageTk.PhotoImage(imagen)
        return self._cache[clave]

    def fondo_cubriendo(self, ancho, alto, tinte=None, opacidad=0.38):
        imagen = Image.open(Rutas.FONDO_LOGIN).convert('RGB')
        escala = max(ancho / imagen.width, alto / imagen.height)
        nuevo = (int(imagen.width * escala) + 1, int(imagen.height * escala) + 1)
        imagen = imagen.resize(nuevo, Image.Resampling.LANCZOS)
        izquierda = (imagen.width - ancho) // 2
        arriba = (imagen.height - alto) // 2
        imagen = imagen.crop((izquierda, arriba, izquierda + ancho, arriba + alto))
        if tinte and opacidad > 0:
            imagen = Image.blend(imagen, Image.new('RGB', imagen.size, tinte), opacidad)
        return ImageTk.PhotoImage(imagen)

class Ventanas:

    def centrar_sobre(self, ventana, padre, ancho=None, alto=None):
        ventana.update_idletasks()
        ancho = ancho or ventana.winfo_reqwidth()
        alto = alto or ventana.winfo_reqheight()
        x = padre.winfo_rootx() + (padre.winfo_width() - ancho) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - alto) // 3
        ventana.geometry(f'{ancho}x{alto}+{max(x, 0)}+{max(y, 0)}')

class Dialogos:

    def informacion(self, titulo, texto):
        messagebox.showinfo(titulo, texto)

    def advertencia(self, titulo, texto):
        messagebox.showwarning(titulo, texto)

    def error(self, titulo, texto):
        messagebox.showerror(titulo, texto)

    def confirmar(self, titulo, texto):
        return messagebox.askyesno(titulo, texto, icon='warning')

    def confirmar_eliminacion(self, texto):
        return self.confirmar('Confirmar eliminación', texto)

    def _aceptar_opcion(self):
        self._opcion_elegida['valor'] = self._opcion_combo.get()
        self._opcion_ventana.destroy()

    def elegir_opcion(self, master, titulo, etiqueta, valores, inicial=None):
        ventana = tk.Toplevel(master)
        ventana.title(titulo)
        ventana.transient(master.winfo_toplevel())
        ventana.resizable(False, False)
        ventana.configure(bg=colores.FONDO)
        self._opcion_elegida = {'valor': None}
        self._opcion_ventana = ventana
        ttk.Label(ventana, text=etiqueta).pack(padx=28, pady=(20, 8))
        self._opcion_combo = ttk.Combobox(ventana, values=list(valores), state='readonly', width=24)
        self._opcion_combo.set(inicial if inicial in valores else valores[0])
        self._opcion_combo.pack(padx=28)
        fila = ttk.Frame(ventana)
        fila.pack(pady=18)
        botones.primario(fila, 'Guardar', self._aceptar_opcion).pack(side='left', padx=5)
        botones.secundario(fila, 'Cancelar', ventana.destroy).pack(side='left', padx=5)
        ventanas.centrar_sobre(ventana, master.winfo_toplevel())
        ventana.grab_set()
        master.wait_window(ventana)
        return self._opcion_elegida['valor']

class DialogoCredenciales(tk.Toplevel):

    def __init__(self, master, titulo, mensaje, bloques):
        super().__init__(master)
        self.title(titulo)
        self.configure(bg=colores.FONDO)
        self.resizable(False, False)
        self.transient(master.winfo_toplevel())
        self.protocol('WM_DELETE_WINDOW', self._ignorar_cierre)
        self._texto_copiable = self._armar_texto(bloques)
        tk.Label(self, text=mensaje, bg=colores.FONDO, fg=colores.TEXTO, font=Tipografias.NORMAL, wraplength=440, justify='left').pack(padx=24, pady=(20, 8), anchor='w')
        for encabezado, filas in bloques:
            self._dibujar_bloque(encabezado, filas)
        marco_botones = tk.Frame(self, bg=colores.FONDO)
        marco_botones.pack(pady=(10, 20))
        self._boton_copiar = botones.contorno(marco_botones, 'Copiar todo', self._copiar)
        self._boton_copiar.pack(side='left', padx=5)
        botones.primario(marco_botones, 'Ya lo anoté', self.destroy).pack(side='left', padx=5)

    def _ignorar_cierre(self):
        return None

    def _armar_texto(self, bloques):
        lineas = []
        for encabezado, filas in bloques:
            lineas.append(encabezado)
            for etiqueta, valor in filas:
                lineas.append(f'  {etiqueta}: {valor}')
            lineas.append('')
        return '\n'.join(lineas).strip()

    def _dibujar_bloque(self, encabezado, filas):
        caja = tk.Frame(self, bg=colores.BLANCO, highlightbackground=colores.LINEA, highlightthickness=1)
        caja.pack(fill='x', padx=24, pady=6)
        tk.Label(caja, text=encabezado, bg=colores.BLANCO, fg=colores.MORADO, font=Tipografias.NEGRITA).grid(row=0, column=0, columnspan=2, sticky='w', padx=12, pady=(10, 4))
        for numero, (etiqueta, valor) in enumerate(filas, start=1):
            tk.Label(caja, text=etiqueta, bg=colores.BLANCO, fg=colores.GRIS, font=Tipografias.PEQUENA).grid(row=numero, column=0, sticky='w', padx=(12, 16), pady=2)
            tk.Label(caja, text=valor, bg=colores.BLANCO, fg=colores.TEXTO, font=('Consolas', 11, 'bold')).grid(row=numero, column=1, sticky='w', padx=(0, 12), pady=2)
        tk.Frame(caja, bg=colores.BLANCO, height=8).grid(row=len(filas) + 1, column=0)

    def _copiar(self):
        self.clipboard_clear()
        self.clipboard_append(self._texto_copiable)
        self._boton_copiar.configure(text='¡Copiado!')

class Botones:

    def _crear(self, master, texto, comando, estilo, ancho):
        if ancho is None:
            return ttk.Button(master, text=texto, command=comando, bootstyle=estilo)
        return ttk.Button(master, text=texto, command=comando, bootstyle=estilo, width=ancho)

    def primario(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'primary', ancho)

    def secundario(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'secondary', ancho)

    def exito(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'success', ancho)

    def peligro(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'danger', ancho)

    def contorno(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'primary-outline', ancho)

    def contorno_peligro(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'danger-outline', ancho)

    def enlace(self, master, texto, comando, ancho=None):
        return self._crear(master, texto, comando, 'link', ancho)

class Divisor(tk.Frame):

    def __init__(self, master, color=colores.LINEA):
        super().__init__(master, bg=color, height=1)

class IconoInfo(tk.Canvas):

    def __init__(self, master, titulo, texto, fondo=colores.FONDO):
        super().__init__(master, width=22, height=22, highlightthickness=0, bg=fondo, cursor='hand2')
        self.create_oval(2, 2, 20, 20, outline=colores.TURQUESA, width=2, fill=colores.BLANCO)
        self.create_text(11, 11, text='i', font=('Segoe UI', 10, 'bold'), fill=colores.TURQUESA)
        self._titulo_ayuda = titulo
        self._texto_ayuda = texto
        self.bind('<Button-1>', self._mostrar_ayuda)

    def _mostrar_ayuda(self, evento=None):
        dialogos.informacion(f'¿Qué es «{self._titulo_ayuda}»?', self._texto_ayuda)

class InsigniaRol(tk.Label):

    def __init__(self, master, rol):
        super().__init__(master, text=rol, bg=colores.color_de_rol(rol), fg=colores.BLANCO, font=('Segoe UI', 9, 'bold'), padx=12, pady=3)

class EncabezadoSeccion(tk.Frame):

    def __init__(self, master, titulo, subtitulo='', fondo=colores.FONDO):
        super().__init__(master, bg=fondo)
        tk.Label(self, text=titulo, bg=fondo, fg=colores.MORADO, font=Tipografias.TITULO).pack(anchor='w')
        if subtitulo:
            tk.Label(self, text=subtitulo, bg=fondo, fg=colores.GRIS, font=Tipografias.NORMAL).pack(anchor='w', pady=(2, 0))

class TarjetaIndicador(tk.Frame):

    def __init__(self, master, titulo, valor, color):
        super().__init__(master, bg=color)
        self._valor = tk.Label(self, text=str(valor), bg=color, fg=colores.BLANCO, font=('Segoe UI', 30, 'bold'))
        self._valor.pack(padx=20, pady=(18, 0))
        tk.Label(self, text=titulo, bg=color, fg=colores.BLANCO, font=Tipografias.NORMAL).pack(pady=(0, 18))

    def actualizar(self, valor):
        self._valor.configure(text=str(valor))

class BarraBusqueda(tk.Frame):

    def __init__(self, master, al_buscar, fondo=colores.FONDO, espera_ms=250):
        super().__init__(master, bg=fondo)
        self._al_buscar = al_buscar
        self._espera_ms = espera_ms
        self._pendiente = None
        tk.Label(self, text='Buscar:', bg=fondo, fg=colores.TEXTO, font=Tipografias.NORMAL).pack(side='left', padx=(0, 8))
        self.entrada = ttk.Entry(self, width=32)
        self.entrada.pack(side='left')
        botones.contorno(self, 'Limpiar', self.limpiar).pack(side='left', padx=8)
        self.entrada.bind('<KeyRelease>', self._programar)

    def texto(self):
        return self.entrada.get().strip()

    def limpiar(self):
        self.entrada.delete(0, 'end')
        self._disparar()

    def _programar(self, _evento=None):
        if self._pendiente is not None:
            self.after_cancel(self._pendiente)
        self._pendiente = self.after(self._espera_ms, self._disparar)

    def _disparar(self):
        self._pendiente = None
        self._al_buscar(self.texto())

class CampoBase(tk.Frame):

    def __init__(self, master, etiqueta, ayuda=None, fondo=colores.FONDO):
        super().__init__(master, bg=fondo)
        self._fondo = fondo
        self.columnconfigure(0, weight=1)
        tk.Label(self, text=etiqueta, bg=fondo, fg=colores.TEXTO, font=Tipografias.NORMAL, anchor='w').grid(row=0, column=0, columnspan=2, sticky='w')
        self._marco = tk.Frame(self, bg=fondo, padx=2, pady=2)
        self._marco.grid(row=1, column=0, sticky='ew', pady=(3, 0))
        self._extras = tk.Frame(self, bg=fondo)
        self._extras.grid(row=1, column=1, padx=(8, 0))
        if ayuda:
            IconoInfo(self._extras, etiqueta, ayuda, fondo).pack(side='left')
        self._error = tk.Label(self, text='', bg=fondo, fg=colores.ERROR_TEXTO, font=Tipografias.PEQUENA, anchor='w', justify='left')
        self._error.grid(row=2, column=0, columnspan=2, sticky='w', pady=(2, 0))
        self._error.grid_remove()
        self.bind('<Configure>', self._ajustar_texto_error)

    def _ajustar_texto_error(self, evento):
        self._error.configure(wraplength=max(evento.width - 8, 120))

    def mostrar_error(self, mensaje):
        if not mensaje:
            self.limpiar_error()
            return
        self._marco.configure(bg=colores.ERROR_TEXTO)
        self._error.configure(text=mensaje)
        self._error.grid()

    def limpiar_error(self):
        self._marco.configure(bg=self._fondo)
        self._error.configure(text='')
        self._error.grid_remove()

    def tiene_error(self):
        return bool(self._error.cget('text'))

class CampoTexto(CampoBase):

    def __init__(self, master, etiqueta, ayuda=None, ancho=28, oculto=False, solo_nombre=False, solo_digitos=0, max_longitud=None, fondo=colores.FONDO):
        super().__init__(master, etiqueta, ayuda, fondo)
        self._solo_nombre = solo_nombre
        self._solo_digitos = solo_digitos
        self._max_longitud = max_longitud
        self._oculto = oculto
        control = self.register(self._permitir)
        self.entrada = ttk.Entry(self._marco, width=ancho, show='•' if oculto else '', validate='key', validatecommand=(control, '%P'))
        self.entrada.pack(fill='x')
        self.entrada.bind('<Key>', self._al_teclear, add='+')
        if oculto:
            self._ver = tk.Label(self._extras, text='Mostrar', bg=fondo, fg=colores.TURQUESA, font=Tipografias.PEQUENA, cursor='hand2')
            antes = self._extras.pack_slaves()
            if antes:
                self._ver.pack(side='left', padx=(0, 6), before=antes[0])
            else:
                self._ver.pack(side='left', padx=(0, 6))
            self._ver.bind('<Button-1>', self._alternar_visibilidad)

    def _permitir(self, propuesto):
        if self._max_longitud is not None and len(propuesto) > self._max_longitud:
            return False
        if self._solo_nombre:
            return validador.permite_escribir_nombre(propuesto)
        if self._solo_digitos:
            return validador.permite_escribir_digitos(propuesto, self._solo_digitos)
        return True

    def _al_teclear(self, evento):
        escribio = bool(evento.char) and evento.char.isprintable()
        if escribio or evento.keysym in ('BackSpace', 'Delete'):
            self.limpiar_error()

    def _alternar_visibilidad(self, evento=None):
        visible = self.entrada.cget('show') == ''
        self.entrada.configure(show='•' if visible else '')
        self._ver.configure(text='Mostrar' if visible else 'Ocultar')

    def obtener(self):
        return self.entrada.get()

    def establecer(self, valor):
        self.entrada.configure(validate='none')
        self.entrada.delete(0, 'end')
        self.entrada.insert(0, '' if valor is None else str(valor))
        self.entrada.configure(validate='key')

    def limpiar(self):
        self.establecer('')
        self.limpiar_error()

    def habilitar(self, activo):
        self.entrada.configure(state='normal' if activo else 'disabled')

    def enfocar(self):
        self.entrada.focus_set()

    def al_cambiar(self, funcion):
        self._funcion_cambio = funcion
        self.entrada.bind('<KeyRelease>', self._avisar_cambio, add='+')

    def _avisar_cambio(self, evento=None):
        if self._funcion_cambio:
            self._funcion_cambio()

class CampoCombo(CampoBase):

    def __init__(self, master, etiqueta, valores=(), ayuda=None, ancho=26, fondo=colores.FONDO):
        super().__init__(master, etiqueta, ayuda, fondo)
        self._valores = list(valores)
        self.combo = ttk.Combobox(self._marco, state='readonly', width=ancho, values=self._valores)
        self.combo.pack(fill='x')
        self.combo.bind('<<ComboboxSelected>>', self._al_seleccionar, add='+')

    def obtener(self):
        return self.combo.get()

    def indice(self):
        return self.combo.current()

    def establecer(self, valor):
        self.combo.set(valor if valor in self._valores else '')

    def actualizar_valores(self, valores):
        actual = self.combo.get()
        self._valores = list(valores)
        self.combo.configure(values=self._valores)
        if actual not in self._valores:
            self.combo.set('')

    def limpiar(self):
        self.combo.set('')
        self.limpiar_error()

    def habilitar(self, activo):
        self.combo.configure(state='readonly' if activo else 'disabled')

    def al_cambiar(self, funcion):
        self._funcion_cambio = funcion
        self.combo.bind('<<ComboboxSelected>>', self._avisar_cambio, add='+')

    def _al_seleccionar(self, evento=None):
        self.limpiar_error()

    def _avisar_cambio(self, evento=None):
        if self._funcion_cambio:
            self._funcion_cambio()

class VentanaCalendario(tk.Toplevel):

    def __init__(self, master, inicial, minima, maxima):
        super().__init__(master)
        self.title('Seleccionar fecha')
        self.configure(bg=colores.FONDO)
        self.resizable(False, False)
        self.transient(master.winfo_toplevel())
        self.resultado = None
        inicial = inicial or date.today()
        if maxima and inicial > maxima:
            inicial = maxima
        if minima and inicial < minima:
            inicial = minima
        self.calendario = Calendar(self, selectmode='day', year=inicial.year, month=inicial.month, day=inicial.day, locale='es_ES', firstweekday='monday', showweeknumbers=False, mindate=minima, maxdate=maxima, date_pattern='dd/mm/yyyy')
        self.calendario.pack(padx=14, pady=(14, 8))
        fila = tk.Frame(self, bg=colores.FONDO)
        fila.pack(pady=(0, 14))
        botones.primario(fila, 'Aceptar', self._aceptar).pack(side='left', padx=5)
        botones.secundario(fila, 'Cancelar', self.destroy).pack(side='left', padx=5)

    def _aceptar(self):
        self.resultado = self.calendario.selection_get()
        self.destroy()

class CampoFecha(CampoBase):
    FORMATO = '%d/%m/%Y'

    def __init__(self, master, etiqueta, ayuda=None, ancho=14, minima=None, maxima=None, inicio_calendario=None, fondo=colores.FONDO):
        super().__init__(master, etiqueta, ayuda, fondo)
        self._fecha = None
        self._minima, self._maxima, self._inicio = (minima, maxima, inicio_calendario)
        self._activo = True
        self._al_cambiar = None
        self._texto = tk.StringVar()
        self.entrada = ttk.Entry(self._marco, width=ancho, textvariable=self._texto, state='readonly', cursor='hand2')
        self.entrada.pack(side='left', fill='x', expand=True)
        self._boton = botones.contorno(self._marco, 'Elegir', self._abrir_calendario)
        self._boton.pack(side='left', padx=(6, 0))
        self.entrada.bind('<Button-1>', self._abrir_calendario)

    def _abrir_calendario(self, evento=None):
        if not self._activo:
            return
        elegida = seleccionar_fecha(self, self._fecha or self._inicio, self._minima, self._maxima)
        if elegida is not None:
            self.establecer(elegida)
            self.limpiar_error()
            if self._al_cambiar:
                self._al_cambiar()

    def obtener(self):
        return self._fecha

    def establecer(self, fecha):
        self._fecha = fecha
        self._texto.set(fecha.strftime(self.FORMATO) if fecha else '')

    def limpiar(self):
        self.establecer(None)
        self.limpiar_error()

    def habilitar(self, activo):
        self._activo = activo
        self._boton.configure(state='normal' if activo else 'disabled')

    def al_cambiar(self, funcion):
        self._al_cambiar = funcion

class ErroresFormulario:

    def limpiar(self, campos):
        for campo in campos:
            campo.limpiar_error()

    def aplicar(self, campos, errores):
        mostrado = False
        for nombre, mensaje in errores.items():
            if nombre in campos:
                campos[nombre].mostrar_error(mensaje)
                mostrado = True
        return mostrado

class Iconos:
    _cache = {}

    def _lapiz(self, lado=128):
        imagen = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
        pincel = ImageDraw.Draw(imagen)
        pincel.rectangle((28, 52, 92, 76), fill=colores.MORADO)
        pincel.polygon([(28, 52), (28, 76), (8, 64)], fill=colores.TURQUESA)
        pincel.rectangle((92, 52, 106, 76), fill='#B9B9BE')
        return imagen.rotate(45, resample=Image.Resampling.BICUBIC)

    def _basurero(self, lado=128):
        imagen = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
        pincel = ImageDraw.Draw(imagen)
        pincel.rectangle((50, 22, 78, 32), fill=colores.ERROR)
        pincel.rectangle((28, 32, 100, 42), fill=colores.ERROR)
        pincel.polygon([(36, 48), (92, 48), (86, 108), (42, 108)], fill=colores.ERROR)
        for x in (54, 64, 74):
            pincel.line((x, 58, x, 98), fill='white', width=5)
        return imagen

    def acciones(self, editar, eliminar):
        clave = (editar, eliminar)
        if clave not in self._cache:
            celdas = ([self._lapiz()] if editar else []) + ([self._basurero()] if eliminar else [])
            grande = Image.new('RGBA', (128 * len(celdas), 128), (0, 0, 0, 0))
            for posicion, celda in enumerate(celdas):
                grande.paste(celda, (128 * posicion, 0))
            chica = grande.resize((34 * len(celdas), 34), Image.Resampling.LANCZOS)
            self._cache[clave] = ImageTk.PhotoImage(chica)
        return self._cache[clave]

class TablaDatos(ttk.Frame):

    def __init__(self, master, columnas, anchos, al_editar=None, al_eliminar=None, alto=9):
        super().__init__(master)
        self._al_editar, self._al_eliminar = (al_editar, al_eliminar)
        self._con_acciones = bool(al_editar or al_eliminar)
        nombres_columnas = []
        for columna in columnas:
            nombres_columnas.append(columna[0])
        self.arbol = ttk.Treeview(self, columns=nombres_columnas, height=alto, bootstyle='primary', show='tree headings' if self._con_acciones else 'headings')
        if self._con_acciones:
            self._icono = iconos.acciones(bool(al_editar), bool(al_eliminar))
            self.arbol.heading('#0', text='Acciones')
            self.arbol.column('#0', width=84, minwidth=84, stretch=False, anchor='w')
        for (id_columna, titulo), ancho in zip(columnas, anchos):
            self.arbol.heading(id_columna, text=titulo)
            minimo = min(90, max(52, int(ancho * 0.60)))
            self.arbol.column(id_columna, width=ancho, minwidth=minimo, stretch=False, anchor='w')
        self.arbol.tag_configure('impar', background=colores.FILA_ALTERNA)
        barra_vertical = ttk.Scrollbar(self, orient='vertical', command=self.arbol.yview)
        barra_horizontal = ttk.Scrollbar(self, orient='horizontal', command=self.arbol.xview)
        self.arbol.configure(yscrollcommand=barra_vertical.set, xscrollcommand=barra_horizontal.set)
        barra_horizontal.pack(side='bottom', fill='x')
        barra_vertical.pack(side='right', fill='y')
        self.arbol.pack(side='left', fill='both', expand=True)
        self.arbol.bind('<Button-1>', self._al_hacer_clic)
        self.arbol.bind('<Motion>', self._al_mover_mouse)

    def definir_etiqueta(self, nombre, fondo=None, texto=None):
        opciones = {}
        if fondo:
            opciones['background'] = fondo
        if texto:
            opciones['foreground'] = texto
        if fondo and texto:
            self.arbol.tag_configure(nombre, background=fondo, foreground=texto)
        elif fondo:
            self.arbol.tag_configure(nombre, background=fondo)
        elif texto:
            self.arbol.tag_configure(nombre, foreground=texto)

    def cargar(self, filas, etiquetas=None):
        for elemento in self.arbol.get_children():
            self.arbol.delete(elemento)
        for numero, fila in enumerate(filas):
            etiqueta = etiquetas[numero] if etiquetas else None
            tags = (etiqueta,) if etiqueta else ('impar',) if numero % 2 else ()
            if self._con_acciones:
                self.arbol.insert('', 'end', iid=str(fila[0]), values=tuple(fila[1:]), tags=tags, image=self._icono)
            else:
                self.arbol.insert('', 'end', iid=str(fila[0]), values=tuple(fila[1:]), tags=tags)

    def _accion_en(self, evento):
        if not self._con_acciones or self.arbol.identify_region(evento.x, evento.y) != 'tree':
            return (None, None)
        fila = self.arbol.identify_row(evento.y)
        if not fila or self.arbol.identify_column(evento.x) != '#0':
            return (None, None)
        caja = self.arbol.bbox(fila, '#0')
        if not caja:
            return (None, None)
        relativo = evento.x - caja[0]
        if self._al_editar and self._al_eliminar:
            return (fila, self._al_editar if relativo < 40 else self._al_eliminar)
        return (fila, self._al_editar or self._al_eliminar)

    def _al_mover_mouse(self, evento):
        _, accion = self._accion_en(evento)
        self.arbol.configure(cursor='hand2' if accion else '')

    def _al_hacer_clic(self, evento):
        fila, accion = self._accion_en(evento)
        if accion:
            self.arbol.selection_set(fila)
            accion(int(fila))
            return 'break'
        return None

class Formatos:

    def fecha(self, valor):
        return valor.strftime('%d/%m/%Y') if valor else ''

    def mapa_unico(self, elementos):
        mapa = {}
        for etiqueta, valor in elementos:
            texto, repeticion = (etiqueta, 1)
            while texto in mapa:
                repeticion += 1
                texto = f'{etiqueta} ({repeticion})'
            mapa[texto] = valor
        return mapa

class Formularios:

    def distribuir(self, contenedor, campos, columnas=2, separacion_x=10, separacion_y=6):
        for indice, campo in enumerate(campos):
            fila, columna = divmod(indice, columnas)
            campo.grid(row=fila, column=columna, sticky='new', padx=separacion_x, pady=separacion_y)
        for columna in range(columnas):
            contenedor.columnconfigure(columna, weight=1, uniform='campos')

class BotonesEdicion(ttk.Frame):

    def __init__(self, master, texto_crear, al_guardar, al_cancelar):
        super().__init__(master)
        self._texto_crear = texto_crear
        self.guardar = botones.exito(self, texto_crear, al_guardar)
        self.guardar.pack(side='left', padx=4)
        self.cancelar = botones.secundario(self, 'Cancelar edición', al_cancelar)

    def modo_edicion(self, activo):
        if activo:
            self.guardar.configure(text='Guardar cambios', bootstyle='primary')
            self.cancelar.pack(side='left', padx=4)
        else:
            self.guardar.configure(text=self._texto_crear, bootstyle='success')
            self.cancelar.pack_forget()

class VistaBase(ttk.Frame):

    def __init__(self, master, controlador, padding=24):
        super().__init__(master, padding=padding)
        self.controlador = controlador
        self._campos = {}

    def _registrar(self, nombre, campo):
        self._campos[nombre] = campo
        return campo

    def _limpiar_errores(self):
        errores_formulario.limpiar(self._campos.values())

    def _mostrar_fallo(self, resultado, titulo='No se pudo completar la acción'):
        if not errores_formulario.aplicar(self._campos, resultado.errores):
            dialogos.error(titulo, resultado.mensaje)

    def _aceptar(self, resultado):
        if resultado.exito:
            return True
        self._mostrar_fallo(resultado)
        return False

    def _leer(self, resultado, por_defecto):
        if resultado.exito:
            return resultado.datos
        dialogos.error('No se pudo cargar la información', resultado.mensaje)
        return por_defecto
tema_ssf = TemaSSF()
color = Color()
imagenes = Imagenes()
ventanas = Ventanas()
dialogos = Dialogos()
botones = Botones()
errores_formulario = ErroresFormulario()
iconos = Iconos()
formatos = Formatos()
formularios = Formularios()


def mostrar_dialogo_credenciales(master, titulo, mensaje, bloques):
    dialogo = DialogoCredenciales(master, titulo, mensaje, bloques)
    ventanas.centrar_sobre(dialogo, master.winfo_toplevel())
    dialogo.grab_set()
    master.wait_window(dialogo)


def seleccionar_fecha(master, inicial=None, minima=None, maxima=None):
    ventana = VentanaCalendario(master, inicial, minima, maxima)
    ventanas.centrar_sobre(ventana, master.winfo_toplevel())
    ventana.grab_set()
    master.wait_window(ventana)
    return ventana.resultado
