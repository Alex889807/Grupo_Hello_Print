import tkinter as tk
from config.configuracion import Colores, ReglasNegocio, Textos, Tipografias, colores, reglas_negocio
from controllers.login_controller import LoginController
from models.usuario_model import Usuario
from views.componentes import Botones, CampoBase, CampoTexto, Dialogos, mostrar_dialogo_credenciales, Divisor, ErroresFormulario, Imagenes, Ventanas, botones, color, dialogos, errores_formulario, imagenes, ventanas

class _DialogoBase(tk.Toplevel):

    def __init__(self, master, titulo, encabezado, texto, ancho=480):
        super().__init__(master)
        self._ancho_minimo = ancho
        self.title(titulo)
        self.configure(bg=colores.FONDO)
        self.transient(master.winfo_toplevel())
        self.resizable(False, False)
        tk.Label(self, text=encabezado, bg=colores.FONDO, fg=colores.MORADO, font=('Segoe UI', 15, 'bold')).pack(padx=28, pady=(22, 2))
        tk.Label(self, text=texto, bg=colores.FONDO, fg=colores.TEXTO, font=Tipografias.NORMAL, justify='center', wraplength=ancho - 56).pack(padx=28, pady=(0, 14))
        self._cuerpo = tk.Frame(self, bg=colores.FONDO)
        self._cuerpo.pack(padx=28, fill='x')
        self._campos = {}

    def _agregar_campo(self, nombre, campo):
        campo.pack(fill='x', pady=(0, 10))
        self._campos[nombre] = campo

    def _mostrar_errores(self, errores, mensaje_general):
        if not errores_formulario.aplicar(self._campos, errores):
            dialogos.error('No se pudo completar la acción', mensaje_general)

    def _abrir(self):
        self.update_idletasks()
        ventanas.centrar_sobre(self, self.master.winfo_toplevel(), max(self.winfo_reqwidth(), self._ancho_minimo), self.winfo_reqheight())
        self.grab_set()
        self.master.wait_window(self)

class RecuperarContrasenaDialogo(_DialogoBase):

    def __init__(self, master, controlador, correo=''):
        super().__init__(master, 'Recuperar contraseña', 'Recuperar contraseña', 'Escribe tu correo, tu código de recuperación y la nueva contraseña.')
        self._controlador = controlador
        minimo = reglas_negocio.LONGITUD_MINIMA_CONTRASENA
        self._agregar_campo('correo', CampoTexto(self._cuerpo, 'Correo', 'El correo con el que ingresas al sistema.', ancho=34))
        self._agregar_campo('codigo', CampoTexto(self._cuerpo, 'Código de recuperación', 'Código personal que se te entregó al crear tu usuario (ejemplo: SSF-K7M2-9QXA). Si no lo tienes, comunícate con el Administrador para solicitar el restablecimiento de tu contraseña.', ancho=34, max_longitud=30))
        self._agregar_campo('nueva', CampoTexto(self._cuerpo, 'Nueva contraseña', f'Mínimo {minimo} caracteres.', ancho=34, oculto=True))
        self._agregar_campo('confirmacion', CampoTexto(self._cuerpo, 'Repetir contraseña', 'Escribe otra vez la misma contraseña para evitar errores.', ancho=34, oculto=True))
        self._campos['correo'].establecer(correo)
        botones.primario(self, 'Restablecer contraseña', self._restablecer).pack(pady=(8, 4))
        botones.enlace(self, 'Cancelar', self.destroy).pack(pady=(0, 18))
        self.bind('<Return>', self._restablecer)
        self._campos['codigo' if correo else 'correo'].enfocar()

    def _restablecer(self, evento=None):
        errores_formulario.limpiar(self._campos.values())
        resultado = self._controlador.recuperar_contrasena(self._campos['correo'].obtener(), self._campos['codigo'].obtener(), self._campos['nueva'].obtener(), self._campos['confirmacion'].obtener())
        if not resultado.exito:
            self._mostrar_errores(resultado.errores, resultado.mensaje)
            return
        mostrar_dialogo_credenciales(self, 'Contraseña restablecida', 'Tu contraseña fue restablecida. Por seguridad, el código que usaste dejó de funcionar. Este es tu NUEVO código de recuperación: guárdalo, porque no se volverá a mostrar.', [('Nuevo código de recuperación', [('Código', resultado.datos['codigo_nuevo'])])])
        self.destroy()

class CambioContrasenaDialogo(_DialogoBase):

    def __init__(self, master, controlador, usuario):
        super().__init__(master, 'Cambiar contraseña', 'Elige tu contraseña', f'Hola, {usuario.nombre}. Tu contraseña es temporal (nueva o restablecida por el Administrador). Elige una propia para continuar.')
        self._controlador = controlador
        self._usuario = usuario
        self.completado = False
        minimo = reglas_negocio.LONGITUD_MINIMA_CONTRASENA
        self._agregar_campo('nueva', CampoTexto(self._cuerpo, 'Nueva contraseña', f'Mínimo {minimo} caracteres y distinta de la temporal.', ancho=34, oculto=True))
        self._agregar_campo('confirmacion', CampoTexto(self._cuerpo, 'Repetir contraseña', 'Escribe otra vez la misma contraseña para evitar errores.', ancho=34, oculto=True))
        botones.primario(self, 'Guardar contraseña', self._guardar).pack(pady=(8, 4))
        botones.enlace(self, 'Cancelar', self.destroy).pack(pady=(0, 18))
        self.bind('<Return>', self._guardar)
        self._campos['nueva'].enfocar()

    def _guardar(self, evento=None):
        errores_formulario.limpiar(self._campos.values())
        resultado = self._controlador.cambiar_contrasena(self._usuario.id_usuario, self._campos['nueva'].obtener(), self._campos['confirmacion'].obtener())
        if not resultado.exito:
            self._mostrar_errores(resultado.errores, resultado.mensaje)
            return
        dialogos.informacion('Contraseña actualizada', resultado.mensaje)
        self.completado = True
        self.destroy()

class LoginView(tk.Frame):
    PIE_PANEL = 'Solidaridad Sin Fronteras Bolivia · Sede La Paz\nSistema de Gestión y Prevención (SGP-Violencia)\nUso exclusivo para personal autorizado · 2026'
    COLOR_TITULO = colores.BLANCO
    COLOR_TEXTO = colores.BLANCO
    COLOR_LEMA = colores.BLANCO

    def __init__(self, master, controlador, al_ingresar):
        super().__init__(master, bg=colores.BLANCO)
        self._controlador = controlador
        self._al_ingresar = al_ingresar
        self._foto = None
        self._dibujo_pendiente = None
        self._construir()
        self.winfo_toplevel().bind('<Return>', self._intentar_ingreso)
        self.after(150, self._preparar_primer_uso)

    def _construir(self):
        self.grid_columnconfigure(0, weight=5, uniform='columnas')
        self.grid_columnconfigure(1, weight=6, uniform='columnas')
        self.grid_rowconfigure(1, weight=1)
        self._construir_franja()
        self._panel = tk.Canvas(self, bg=colores.LINEA, highlightthickness=0)
        self._panel.grid(row=1, column=0, sticky='nsew')
        self._panel.bind('<Configure>', self._programar_dibujo)
        derecha = tk.Frame(self, bg=colores.BLANCO)
        derecha.grid(row=1, column=1, sticky='nsew')
        contenido = tk.Frame(derecha, bg=colores.BLANCO)
        contenido.place(relx=0.5, rely=0.5, anchor='center')
        self._construir_formulario(contenido)

    def _construir_franja(self):
        franja = tk.Frame(self, height=7)
        franja.grid(row=0, column=0, columnspan=2, sticky='ew')
        for inicio, ancho, color in ((0, 0.5, colores.MORADO), (0.5, 0.3, colores.TURQUESA), (0.8, 0.2, colores.GRIS)):
            tk.Frame(franja, bg=color).place(relx=inicio, rely=0, relwidth=ancho, relheight=1)

    def _construir_formulario(self, contenido):
        self._logo = imagenes.logo(150)
        tk.Label(contenido, image=self._logo, bg=colores.BLANCO).pack(pady=(0, 6))
        tk.Label(contenido, text='Iniciar sesión', bg=colores.BLANCO, fg=colores.MORADO, font=Tipografias.TITULO_GRANDE).pack()
        tk.Label(contenido, text='Ingresa con tu correo y contraseña', bg=colores.BLANCO, fg=colores.GRIS, font=Tipografias.NORMAL).pack(pady=(2, 12))
        Divisor(contenido).pack(fill='x')
        formulario = tk.Frame(contenido, bg=colores.BLANCO)
        formulario.pack(pady=18)
        self.campo_correo = CampoTexto(formulario, 'Correo electrónico', ancho=40, fondo=colores.BLANCO)
        self.campo_correo.pack(fill='x', pady=(0, 12))
        self.campo_contrasena = CampoTexto(formulario, 'Contraseña', ancho=40, oculto=True, fondo=colores.BLANCO)
        self.campo_contrasena.pack(fill='x', pady=(0, 12))
        self._campos = {'correo': self.campo_correo, 'contrasena': self.campo_contrasena}
        botones.primario(formulario, 'Ingresar', self._intentar_ingreso, ancho=40).pack(fill='x', pady=(8, 0), ipady=4)
        Divisor(contenido).pack(fill='x')
        enlace = tk.Label(contenido, text='¿Olvidaste tu contraseña?', bg=colores.BLANCO, fg=colores.TURQUESA, cursor='hand2', font=('Segoe UI', 10, 'underline'))
        enlace.pack(pady=(14, 4))
        enlace.bind('<Button-1>', self._abrir_recuperacion)
        self.campo_correo.enfocar()

    def _abrir_recuperacion(self, evento=None):
        dialogo = RecuperarContrasenaDialogo(self, self._controlador, self.campo_correo.obtener().strip())
        dialogo._abrir()

    def _programar_dibujo(self, _evento=None):
        if self._dibujo_pendiente is not None:
            self.after_cancel(self._dibujo_pendiente)
        self._dibujo_pendiente = self.after(80, self._dibujar_panel)

    def _dibujar_panel(self):
        self._dibujo_pendiente = None
        ancho, alto = (self._panel.winfo_width(), self._panel.winfo_height())
        if ancho < 50 or alto < 50:
            return
        self._panel.delete('all')
        self._foto = imagenes.fondo_cubriendo(
            ancho,
            alto,
            tinte='#73077F',
            opacidad=0.38
        )
        self._panel.create_image(0, 0, image=self._foto, anchor='nw')
        margen = max(36, ancho * 0.1)
        y = alto * 0.22
        self._panel.create_text(margen, y, text=Textos.NOMBRE_APP, anchor='w', fill=self.COLOR_TITULO, font=('Segoe UI', 30, 'bold'))
        self._panel.create_line(margen, y + 38, margen + 82, y + 38, fill=colores.TURQUESA, width=4)
        self._panel.create_text(margen, y + 62, anchor='nw', width=ancho * 0.78, fill=self.COLOR_TEXTO, font=('Segoe UI', 13, 'bold'), text=Textos.DESCRIPCION)
        self._panel.create_text(margen, alto * 0.57, anchor='nw', width=ancho * 0.78, fill=self.COLOR_LEMA, font=('Segoe UI', 11, 'italic'), text=Textos.LEMA)
        self._panel.create_line(margen, alto - 96, ancho - margen, alto - 96, fill=colores.GRIS, width=1)
        self._panel.create_text(margen, alto - 82, anchor='nw', width=ancho * 0.8, fill=self.COLOR_TEXTO, font=('Segoe UI', 9), text=self.PIE_PANEL)

    def _intentar_ingreso(self, evento=None):
        errores_formulario.limpiar(self._campos.values())
        resultado = self._controlador.iniciar_sesion(self.campo_correo.obtener(), self.campo_contrasena.obtener())
        if not resultado.exito:
            if not errores_formulario.aplicar(self._campos, resultado.errores):
                dialogos.error('No se pudo iniciar sesión', resultado.mensaje)
            return
        usuario = resultado.datos
        if usuario.debe_cambiar_contrasena:
            if not solicitar_cambio_contrasena(self, self._controlador, usuario):
                self.campo_contrasena.limpiar()
                return
            usuario = Usuario(usuario.id_usuario, usuario.nombre, usuario.correo, usuario.rol, False, usuario.intentos_recuperacion)
        self._al_ingresar(usuario)

    def _preparar_primer_uso(self):
        estado = self._controlador.requiere_configuracion_inicial()
        if not estado.exito:
            dialogos.error('No se pudo conectar a MySQL', estado.mensaje)
            return
        if not estado.datos:
            return
        creacion = self._controlador.crear_usuarios_iniciales()
        if not creacion.exito:
            dialogos.error('No se pudieron crear los usuarios iniciales', creacion.mensaje)
            return
        bloques = []
        for credencial in creacion.datos:
            datos = [('Correo', credencial.correo), ('Contraseña temporal', credencial.contrasena_temporal), ('Código de recuperación', credencial.codigo_recuperacion)]
            bloques.append((f'{credencial.nombre} · {credencial.rol}', datos))
        mensaje = 'Es la primera vez que se usa el sistema, así que se crearon las cuentas iniciales. Guarda estos datos ahora: no se volverán a mostrar. Cada persona elegirá su propia contraseña al ingresar.'
        if len(creacion.datos) < len(self._controlador.USUARIOS_INICIALES):
            mensaje += f'\n\nAviso: {creacion.mensaje}'
        mostrar_dialogo_credenciales(self, 'Cuentas iniciales', mensaje, bloques)
        self.campo_correo.establecer(creacion.datos[0].correo)
        self.campo_contrasena.enfocar()

    def destroy(self):
        try:
            self.winfo_toplevel().unbind('<Return>')
        except tk.TclError:
            pass
        super().destroy()


def solicitar_cambio_contrasena(master, controlador, usuario):
    dialogo = CambioContrasenaDialogo(master, controlador, usuario)
    dialogo._abrir()
    return dialogo.completado
