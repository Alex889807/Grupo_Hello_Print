from config.configuracion import ReglasNegocio, reglas_negocio
from controllers.resultado import ResultadoOperacion, resultado_operacion
from models.conexion import ErrorBaseDatos
from models.usuario_model import Usuario, UsuarioModel
from models.auditoria_model import AuditoriaModel
from utils.seguridad import Seguridad, seguridad
from utils.validaciones import Validador, validador

class CredencialesIniciales:

    def __init__(self, nombre, correo, rol, contrasena_temporal, codigo_recuperacion):
        self.nombre = nombre
        self.correo = correo
        self.rol = rol
        self.contrasena_temporal = contrasena_temporal
        self.codigo_recuperacion = codigo_recuperacion

class LoginController:
    MSG_CORREO_NO_REGISTRADO = 'El correo no está registrado.'
    MSG_CONTRASENA_INCORRECTA = 'La contraseña es incorrecta.'
    MSG_RECUPERACION_BLOQUEADA = 'Recuperación bloqueada por demasiados intentos. Pide al Administrador que restablezca tu contraseña.'
    USUARIOS_INICIALES = (('Administrador SSF', 'admin@ssf.org', 'Administrador'), ('Coordinador SSF', 'coordinador@ssf.org', 'Coordinador'), ('Voluntario SSF', 'voluntario@ssf.org', 'Voluntario'))

    def __init__(self, usuario_model=None):
        self._modelo = usuario_model or UsuarioModel()
        self._auditoria = AuditoriaModel()

    def iniciar_sesion(self, correo, contrasena):
        v_correo = validador.correo(correo)
        errores = {}
        if not v_correo.valido:
            errores['correo'] = v_correo.mensaje
        if not contrasena:
            errores['contrasena'] = 'Escribe tu contraseña.'
        if errores:
            return resultado_operacion.con_errores(errores)
        try:
            usuario = self._modelo.buscar_por_correo(v_correo.valor)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
        if usuario is None:
            self._auditoria.registrar(None, 'No identificado', v_correo.valor, 'Inicio de sesión', 'Fallido')
            return resultado_operacion.con_errores({'correo': self.MSG_CORREO_NO_REGISTRADO})
        if not seguridad.verificar_hash(contrasena, usuario.contrasena_hash):
            self._auditoria.registrar(usuario.id_usuario, usuario.nombre, usuario.correo, 'Inicio de sesión', 'Fallido')
            return resultado_operacion.con_errores({'contrasena': self.MSG_CONTRASENA_INCORRECTA})
        if not usuario.activo:
            self._auditoria.registrar(usuario.id_usuario, usuario.nombre, usuario.correo, 'Inicio de sesión', 'Fallido')
            return resultado_operacion.con_errores({'correo': 'Esta cuenta está desactivada. Contacta al Administrador.'})
        self._auditoria.registrar(usuario.id_usuario, usuario.nombre, usuario.correo, 'Inicio de sesión', 'Exitoso')
        return resultado_operacion.correcto(datos=self._sin_credenciales(usuario))

    def _sin_credenciales(self, usuario):
        copia = Usuario(usuario.id_usuario, usuario.nombre, usuario.correo, usuario.rol, usuario.debe_cambiar_contrasena, usuario.intentos_recuperacion, activo=usuario.activo)
        return copia

    def cambiar_contrasena(self, id_usuario, nueva, confirmacion):
        validacion = resultado_operacion.desde_validaciones({'nueva': validador.contrasena(nueva), 'confirmacion': validador.confirmacion_contrasena(nueva, confirmacion)})
        if not validacion.exito:
            return validacion
        try:
            usuario = self._modelo.obtener_con_credenciales(id_usuario)
            if usuario is None:
                return resultado_operacion.fallido('El usuario ya no existe.')
            if seguridad.verificar_hash(nueva, usuario.contrasena_hash):
                return resultado_operacion.con_errores({'nueva': 'La nueva contraseña debe ser distinta de la actual.'})
            self._modelo.cambiar_contrasena(id_usuario, seguridad.generar_hash(nueva), debe_cambiar_contrasena=False)
            self._auditoria.registrar(usuario.id_usuario, usuario.nombre, usuario.correo, 'Cambio de contraseña', 'Exitoso')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
        return resultado_operacion.correcto('Contraseña actualizada correctamente.')

    def recuperar_contrasena(self, correo, codigo, nueva, confirmacion):
        validacion = resultado_operacion.desde_validaciones({'correo': validador.correo(correo), 'codigo': validador.codigo_recuperacion(codigo), 'nueva': validador.contrasena(nueva), 'confirmacion': validador.confirmacion_contrasena(nueva, confirmacion)})
        if not validacion.exito:
            return validacion
        limpio = validacion.datos
        try:
            usuario = self._modelo.buscar_por_correo(limpio['correo'])
            if usuario is None:
                return resultado_operacion.con_errores({'correo': self.MSG_CORREO_NO_REGISTRADO})
            if not usuario.activo:
                return resultado_operacion.con_errores({'correo': 'Esta cuenta está desactivada. Contacta al Administrador.'})
            maximo = reglas_negocio.MAX_INTENTOS_RECUPERACION
            if usuario.intentos_recuperacion >= maximo:
                return resultado_operacion.con_errores({'codigo': self.MSG_RECUPERACION_BLOQUEADA})
            if not seguridad.verificar_codigo(limpio['codigo'], usuario.codigo_recuperacion_hash):
                return self._codigo_incorrecto(usuario.id_usuario, maximo)
            self._modelo.cambiar_contrasena(usuario.id_usuario, seguridad.generar_hash(nueva), debe_cambiar_contrasena=False)
            codigo_nuevo = seguridad.generar_codigo_recuperacion()
            self._modelo.cambiar_codigo_recuperacion(usuario.id_usuario, seguridad.generar_hash_codigo(codigo_nuevo))
            self._auditoria.registrar(usuario.id_usuario, usuario.nombre, usuario.correo, 'Recuperación de contraseña', 'Exitoso')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
        return resultado_operacion.correcto('Contraseña restablecida. Ya puedes iniciar sesión.', datos={'codigo_nuevo': codigo_nuevo})

    def _codigo_incorrecto(self, id_usuario, maximo):
        total = self._modelo.registrar_intento_fallido(id_usuario)
        restantes = maximo - total
        if restantes <= 0:
            return resultado_operacion.con_errores({'codigo': self.MSG_RECUPERACION_BLOQUEADA})
        palabra = 'intento' if restantes == 1 else 'intentos'
        return resultado_operacion.con_errores({'codigo': f'Código incorrecto. Te quedan {restantes} {palabra}.'})

    def requiere_configuracion_inicial(self):
        try:
            return resultado_operacion.correcto(datos=self._modelo.contar() == 0)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def crear_usuarios_iniciales(self):
        creados = []
        try:
            if self._modelo.contar() > 0:
                return resultado_operacion.fallido('Ya existen usuarios registrados.')
            for nombre, correo, rol in self.USUARIOS_INICIALES:
                contrasena = seguridad.generar_contrasena_temporal()
                codigo = seguridad.generar_codigo_recuperacion()
                self._modelo.crear(nombre, correo, rol, seguridad.generar_hash(contrasena), seguridad.generar_hash_codigo(codigo), debe_cambiar_contrasena=True)
                creados.append(CredencialesIniciales(nombre, correo, rol, contrasena, codigo))
        except ErrorBaseDatos as error:
            if not creados:
                return resultado_operacion.fallido(error.mensaje)
            return resultado_operacion.correcto(f'Se creó solo una parte de los usuarios: {error.mensaje}', datos=creados)
        return resultado_operacion.correcto('Usuarios iniciales creados.', datos=creados)
