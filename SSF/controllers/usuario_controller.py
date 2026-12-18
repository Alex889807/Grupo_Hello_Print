from config.configuracion import ReglasNegocio, reglas_negocio
from controllers.login_controller import CredencialesIniciales
from controllers.resultado import ControladorConSesion, ResultadoOperacion, resultado_operacion
from models.conexion import ErrorBaseDatos
from models.usuario_model import Usuario, UsuarioModel
from utils.seguridad import Seguridad, seguridad
from utils.validaciones import Validador, validador

class UsuarioController(ControladorConSesion):
    MSG_CORREO_REPETIDO = 'Ya existe un usuario con ese correo.'
    MSG_NO_EXISTE = 'El usuario ya no existe.'

    def __init__(self, usuario, modelo=None):
        super().__init__(usuario)
        self._modelo = modelo or UsuarioModel()

    def listar(self, texto=''):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            return resultado_operacion.correcto(datos=self._modelo.listar(texto))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def obtener(self, id_usuario):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            encontrado = self._modelo.obtener_por_id(id_usuario)
            if encontrado is None:
                return resultado_operacion.fallido(self.MSG_NO_EXISTE)
            return resultado_operacion.correcto(datos=encontrado)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def _validar(self, nombre, correo, rol):
        return resultado_operacion.desde_validaciones({'nombre': validador.nombre_persona(nombre, 'El nombre', maximo=90), 'correo': validador.correo(correo), 'rol': validador.opcion_de_lista(rol, reglas_negocio.ROLES, 'un rol')})

    def crear(self, nombre, correo, rol):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            validacion = self._validar(nombre, correo, rol)
            if not validacion.exito:
                return validacion
            limpio = validacion.datos
            contrasena = seguridad.generar_contrasena_temporal()
            codigo = seguridad.generar_codigo_recuperacion()
            try:
                self._modelo.crear(limpio['nombre'], limpio['correo'], limpio['rol'], seguridad.generar_hash(contrasena), seguridad.generar_hash_codigo(codigo), debe_cambiar_contrasena=True)
            except ErrorBaseDatos as error:
                if error.es_duplicado:
                    return resultado_operacion.con_errores({'correo': self.MSG_CORREO_REPETIDO})
                raise
            self.registrar_auditoria('Creación de usuario')
            return resultado_operacion.correcto('Usuario creado correctamente.', datos=CredencialesIniciales(limpio['nombre'], limpio['correo'], limpio['rol'], contrasena, codigo))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def actualizar(self, id_usuario, nombre, correo, rol):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            validacion = self._validar(nombre, correo, rol)
            if not validacion.exito:
                return validacion
            limpio = validacion.datos
            actual = self._modelo.obtener_por_id(id_usuario)
            if actual is None:
                return resultado_operacion.fallido(self.MSG_NO_EXISTE)
            if actual.rol == 'Administrador' and limpio['rol'] != 'Administrador':
                if id_usuario == self.usuario.id_usuario:
                    return resultado_operacion.con_errores({'rol': 'No puedes cambiar tu propio rol de Administrador.'})
                if actual.activo and self._modelo.contar_activos_por_rol('Administrador') <= 1:
                    return resultado_operacion.con_errores({'rol': 'Debe existir al menos un Administrador activo.'})
            if actual.rol == 'Coordinador' and limpio['rol'] != 'Coordinador':
                if actual.activo and self._modelo.contar_activos_por_rol('Coordinador') <= 1:
                    return resultado_operacion.con_errores({'rol': 'Debe existir al menos un Coordinador activo.'})
            try:
                self._modelo.actualizar_datos(id_usuario, limpio['nombre'], limpio['correo'], limpio['rol'])
            except ErrorBaseDatos as error:
                if error.es_duplicado:
                    return resultado_operacion.con_errores({'correo': self.MSG_CORREO_REPETIDO})
                raise
            if id_usuario == self.usuario.id_usuario:
                self.usuario.nombre, self.usuario.correo = (limpio['nombre'], limpio['correo'])
            self.registrar_auditoria('Modificación de usuario y rol')
            return resultado_operacion.correcto('Datos del usuario actualizados.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)


    def cambiar_estado(self, id_usuario, activo):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            objetivo = self._modelo.obtener_por_id(id_usuario)
            if objetivo is None:
                return resultado_operacion.fallido(self.MSG_NO_EXISTE)
            if id_usuario == self.usuario.id_usuario and not activo:
                return resultado_operacion.fallido('No puedes desactivar tu propia cuenta mientras estás conectado.')
            if not activo and objetivo.activo and objetivo.rol in ('Administrador', 'Coordinador'):
                if self._modelo.contar_activos_por_rol(objetivo.rol) <= 1:
                    nombre = 'Administrador' if objetivo.rol == 'Administrador' else 'Coordinador'
                    return resultado_operacion.fallido(f'Debe permanecer al menos un {nombre} activo.')
            if objetivo.activo == bool(activo):
                estado = 'activa' if activo else 'inactiva'
                return resultado_operacion.fallido(f'La cuenta ya está {estado}.')
            self._modelo.cambiar_estado(id_usuario, activo)
            accion = 'Activación de usuario' if activo else 'Desactivación de usuario'
            self.registrar_auditoria(accion)
            estado = 'activada' if activo else 'desactivada'
            return resultado_operacion.correcto(f'La cuenta de {objetivo.nombre} fue {estado}.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def restablecer_contrasena(self, id_usuario):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            objetivo = self._modelo.obtener_por_id(id_usuario)
            if objetivo is None:
                return resultado_operacion.fallido(self.MSG_NO_EXISTE)
            contrasena = seguridad.generar_contrasena_temporal()
            self._modelo.cambiar_contrasena(id_usuario, seguridad.generar_hash(contrasena), debe_cambiar_contrasena=True)
            self.registrar_auditoria('Restablecimiento de contraseña')
            return resultado_operacion.correcto('Contraseña restablecida.', datos={'nombre': objetivo.nombre, 'correo': objetivo.correo, 'contrasena_temporal': contrasena})
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def regenerar_codigo(self, id_usuario):
        try:
            negado = self._exigir_administrador()
            if negado:
                return negado
            objetivo = self._modelo.obtener_por_id(id_usuario)
            if objetivo is None:
                return resultado_operacion.fallido(self.MSG_NO_EXISTE)
            codigo = seguridad.generar_codigo_recuperacion()
            self._modelo.cambiar_codigo_recuperacion(id_usuario, seguridad.generar_hash_codigo(codigo))
            self.registrar_auditoria('Generación de código de recuperación')
            return resultado_operacion.correcto('Nuevo código de recuperación generado.', datos={'nombre': objetivo.nombre, 'correo': objetivo.correo, 'codigo': codigo})
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def eliminar(self, id_usuario):
        negado = self._exigir_administrador()
        if negado:
            return negado
        return resultado_operacion.fallido(
            'Las cuentas no se eliminan físicamente. Utiliza Activar / desactivar para conservar su historial.'
        )
