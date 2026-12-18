import tkinter as tk
import ttkbootstrap as ttk
from config.configuracion import Colores, ReglasNegocio, Tipografias, colores, reglas_negocio
from controllers.usuario_controller import UsuarioController
from views.componentes import BarraBusqueda, BotonesEdicion, CampoCombo, CampoTexto, mostrar_dialogo_credenciales, TablaDatos, VistaBase, botones, color, dialogos, formularios

class UsuariosView(VistaBase):

    def __init__(self, master, controlador):
        super().__init__(master, controlador)
        self._id_edicion = None
        self._construir_formulario()
        self._construir_tabla()
        self.refrescar()

    def _construir_formulario(self):
        marco = ttk.Labelframe(self, text='Datos del usuario', padding=14)
        marco.pack(fill='x')
        self.campo_nombre = self._registrar('nombre', CampoTexto(marco, 'Nombre completo', 'Nombre de la persona que usará el sistema. Solo letras: no se aceptan números.', solo_nombre=True, max_longitud=90))
        self.campo_correo = self._registrar('correo', CampoTexto(marco, 'Correo', 'Con este correo ingresará al sistema. No puede repetirse.', max_longitud=150))
        self.campo_rol = self._registrar('rol', CampoCombo(marco, 'Rol', reglas_negocio.ROLES, '«Administrador» administra cuentas y consulta información. «Coordinador» gestiona talleres, participantes, inscripciones y reportes. «Voluntario» consulta datos mínimos, inscribe participantes y toma asistencia en sus talleres asignados.'))
        formularios.distribuir(marco, [self.campo_nombre, self.campo_correo, self.campo_rol], columnas=3)
        tk.Label(marco, fg=colores.GRIS, bg=colores.FONDO, font=Tipografias.PEQUENA, text='La contraseña temporal y el código de recuperación los genera el sistema y se muestran una sola vez al crear el usuario.').grid(row=1, column=0, columnspan=3, sticky='w', padx=10, pady=(4, 0))
        fila = ttk.Frame(marco)
        fila.grid(row=2, column=0, columnspan=3, pady=(10, 0))
        self.botones = BotonesEdicion(fila, 'Crear usuario', self.guardar, self.cancelar_edicion)
        self.botones.pack(side='left')
        self.boton_contrasena = botones.contorno(fila, 'Restablecer contraseña', self.restablecer_contrasena)
        self.boton_codigo = botones.contorno(fila, 'Nuevo código de recuperación', self.generar_codigo)

    def _construir_tabla(self):
        cabecera = ttk.Frame(self)
        cabecera.pack(fill='x', pady=(16, 6))
        self.busqueda = BarraBusqueda(cabecera, self._al_buscar)
        self.busqueda.pack(side='left')
        botones.contorno(cabecera, 'Activar / desactivar seleccionado', self.cambiar_estado_seleccionado).pack(side='right', padx=(8, 12))
        self.tabla = TablaDatos(self, [('nombre', 'Nombre'), ('correo', 'Correo'), ('rol', 'Rol'), ('estado', 'Estado'), ('contrasena', 'Contraseña')], [210, 230, 115, 90, 160], al_editar=self.editar)
        self.tabla.definir_etiqueta('rol_Coordinador', fondo=color.aclarar(colores.ROL_COORDINADOR, 0.78))
        self.tabla.definir_etiqueta('rol_Voluntario', fondo=color.aclarar(colores.ROL_VOLUNTARIO, 0.82))
        self.tabla.definir_etiqueta('inactivo', texto=colores.ERROR_TEXTO)
        self.tabla.pack(fill='both', expand=True)

    def _al_buscar(self, texto):
        self.refrescar()

    def refrescar(self):
        usuarios = self._leer(self.controlador.listar(self.busqueda.texto()), [])
        self._usuarios_por_id = {}
        filas = []
        etiquetas = []
        for usuario in usuarios:
            self._usuarios_por_id[usuario.id_usuario] = usuario
            estado_contrasena = 'Debe cambiarla' if usuario.debe_cambiar_contrasena else 'Definida por la persona'
            estado = 'Activo' if usuario.activo else 'Inactivo'
            filas.append((usuario.id_usuario, usuario.nombre, usuario.correo, usuario.rol, estado, estado_contrasena))
            etiquetas.append('inactivo' if not usuario.activo else f'rol_{usuario.rol}')
        self.tabla.cargar(filas, etiquetas)

    def cambiar_estado_seleccionado(self):
        seleccion = self.tabla.arbol.selection()
        if not seleccion:
            dialogos.advertencia('Selecciona un usuario', 'Haz clic en una fila de la tabla y vuelve a pulsar el botón.')
            return
        id_usuario = int(seleccion[0])
        usuario = self._usuarios_por_id.get(id_usuario)
        if usuario is None:
            self.refrescar()
            return
        nuevo_estado = not usuario.activo
        accion = 'activar' if nuevo_estado else 'desactivar'
        if not dialogos.confirmar('Cambiar estado', f'¿Deseas {accion} la cuenta de {usuario.nombre}?\n\nLos registros históricos se conservarán.'):
            return
        resultado = self.controlador.cambiar_estado(id_usuario, nuevo_estado)
        if not resultado.exito:
            dialogos.advertencia('No se pudo cambiar el estado', resultado.mensaje)
            return
        dialogos.informacion('Estado actualizado', resultado.mensaje)
        self.refrescar()

    def _valores(self):
        return (self.campo_nombre.obtener(), self.campo_correo.obtener(), self.campo_rol.obtener())

    def guardar(self):
        self._limpiar_errores()
        valores = self._valores()
        if self._id_edicion is None:
            resultado = self.controlador.crear(valores[0], valores[1], valores[2])
            if not self._aceptar(resultado):
                return
            c = resultado.datos
            mostrar_dialogo_credenciales(self, 'Usuario creado', 'Entrega estos datos de forma privada. No se volverán a mostrar: en el sistema solo queda una versión cifrada. La persona deberá elegir su propia contraseña al ingresar.', [(f'{c.nombre} · {c.rol}', [('Correo', c.correo), ('Contraseña temporal', c.contrasena_temporal), ('Código de recuperación', c.codigo_recuperacion)])])
        else:
            resultado = self.controlador.actualizar(self._id_edicion, valores[0], valores[1], valores[2])
            if not self._aceptar(resultado):
                return
            dialogos.informacion('Usuario actualizado', resultado.mensaje)
        self.cancelar_edicion()
        self.refrescar()

    def editar(self, id_usuario):
        resultado = self.controlador.obtener(id_usuario)
        if not resultado.exito:
            dialogos.error('No se pudo editar', resultado.mensaje)
            return
        usuario = resultado.datos
        self._limpiar_errores()
        self._id_edicion = id_usuario
        self.campo_nombre.establecer(usuario.nombre)
        self.campo_correo.establecer(usuario.correo)
        self.campo_rol.establecer(usuario.rol)
        self.botones.modo_edicion(True)
        self.boton_contrasena.pack(side='left', padx=4)
        self.boton_codigo.pack(side='left', padx=4)

    def cancelar_edicion(self):
        self._id_edicion = None
        self.campo_nombre.limpiar()
        self.campo_correo.limpiar()
        self.campo_rol.limpiar()
        self.botones.modo_edicion(False)
        self.boton_contrasena.pack_forget()
        self.boton_codigo.pack_forget()

    def restablecer_contrasena(self):
        if self._id_edicion is None or not dialogos.confirmar('Restablecer contraseña', 'Se creará una contraseña temporal y la persona deberá cambiarla en su siguiente ingreso.\n\n¿Continuar?'):
            return
        resultado = self.controlador.restablecer_contrasena(self._id_edicion)
        if not resultado.exito:
            dialogos.error('No se pudo restablecer', resultado.mensaje)
            return
        d = resultado.datos
        mostrar_dialogo_credenciales(self, 'Contraseña restablecida', 'Entrega esta contraseña temporal de forma privada. No se volverá a mostrar.', [(d['nombre'], [('Correo', d['correo']), ('Contraseña temporal', d['contrasena_temporal'])])])
        self.refrescar()

    def generar_codigo(self):
        if self._id_edicion is None or not dialogos.confirmar('Nuevo código de recuperación', 'El código actual dejará de funcionar y se desbloquearán los intentos de recuperación.\n\n¿Continuar?'):
            return
        resultado = self.controlador.regenerar_codigo(self._id_edicion)
        if not resultado.exito:
            dialogos.error('No se pudo generar el código', resultado.mensaje)
            return
        d = resultado.datos
        mostrar_dialogo_credenciales(self, 'Nuevo código de recuperación', 'Entrega este código de forma privada. No se volverá a mostrar.', [(d['nombre'], [('Correo', d['correo']), ('Código de recuperación', d['codigo'])])])
