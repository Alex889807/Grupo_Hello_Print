from models.conexion import ErrorBaseDatos

from datetime import date, time
from config.configuracion import ReglasNegocio, reglas_negocio
from controllers.resultado import ControladorConSesion, ResultadoOperacion, resultado_operacion
from models.taller_model import TallerModel
from models.usuario_model import Usuario, UsuarioModel
from utils.validaciones import Validador, validador

class TallerController(ControladorConSesion):

    def __init__(self, usuario, modelo=None, modelo_usuarios=None):
        super().__init__(usuario)
        self._modelo = modelo or TallerModel()
        self._usuarios = modelo_usuarios or UsuarioModel()

    def listar(self, texto=''):
        try:
            return resultado_operacion.correcto(datos=self._modelo.listar(texto, id_usuario=self._ambito()))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def listar_voluntarios(self):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            return resultado_operacion.correcto(datos=self._usuarios.listar_voluntarios())
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def obtener(self, id_taller):
        try:
            taller = self._modelo.obtener_por_id(id_taller)
            if taller is None:
                return resultado_operacion.fallido('El taller ya no existe.')
            if not self.es_supervisor and taller.id_usuario != self.usuario.id_usuario:
                return resultado_operacion.fallido(self.MSG_SIN_PERMISO)
            return resultado_operacion.correcto(datos=taller)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def _validar(self, tema, lugar, id_responsable, fecha_inicio, fecha_fin, estado, hora_inicio=None, hora_fin=None):
        validacion = resultado_operacion.desde_validaciones({'tema': validador.texto_obligatorio(tema, 'El tema', 150), 'lugar': validador.texto_obligatorio(lugar, 'El lugar', 150), 'estado': validador.opcion_de_lista(estado, reglas_negocio.ESTADOS_TALLER, 'el estado')})
        errores = dict(validacion.errores)
        responsable = self._usuarios.obtener_por_id(id_responsable) if id_responsable else None
        if id_responsable is None:
            errores['responsable'] = 'Selecciona el voluntario responsable.'
        elif responsable is None or responsable.rol != reglas_negocio.ROL_VOLUNTARIO or not responsable.activo:
            errores['responsable'] = 'El responsable debe ser un usuario con rol Voluntario.'
        if fecha_inicio is None:
            errores['fecha_inicio'] = 'Selecciona la fecha de inicio.'
        elif fecha_inicio < date.today():
            errores['fecha_inicio'] = 'La fecha de inicio no puede ser anterior al día de hoy.'
        if fecha_fin is None:
            errores['fecha_fin'] = 'Selecciona la fecha de finalización.'
        elif fecha_inicio is not None:
            rango = validador.rango_fechas_taller(fecha_inicio, fecha_fin)
            if not rango.valido:
                errores['fecha_fin'] = rango.mensaje
        if hora_inicio == 'INVALIDA':
            errores['hora_inicio'] = 'Usa el formato HH:MM para la hora inicial.'
        if hora_fin == 'INVALIDA':
            errores['hora_fin'] = 'Usa el formato HH:MM para la hora final.'
        if hora_inicio is not None and hora_fin is not None and (hora_inicio != 'INVALIDA') and (hora_fin != 'INVALIDA') and (hora_fin <= hora_inicio):
            errores['hora_fin'] = 'La hora final debe ser posterior a la hora inicial.'
        if (hora_inicio is None) != (hora_fin is None):
            errores['hora_fin'] = 'Completa ambas horas o deja las dos vacías.'
        if errores:
            return resultado_operacion.con_errores(errores)
        return resultado_operacion.correcto(datos=validacion.datos)

    def crear(self, tema, lugar, id_responsable, fecha_inicio, fecha_fin, estado, hora_inicio=None, hora_fin=None):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            validacion = self._validar(tema, lugar, id_responsable, fecha_inicio, fecha_fin, estado, hora_inicio, hora_fin)
            if not validacion.exito:
                return validacion
            limpio = validacion.datos
            id_taller = self._modelo.crear(id_responsable, limpio['tema'], fecha_inicio, fecha_fin, limpio['lugar'], limpio['estado'], hora_inicio, hora_fin)
            self.registrar_auditoria('Registro de taller')
            return resultado_operacion.correcto('Taller creado correctamente.', datos=id_taller)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def actualizar(self, id_taller, tema, lugar, id_responsable, fecha_inicio, fecha_fin, estado, hora_inicio=None, hora_fin=None):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            validacion = self._validar(tema, lugar, id_responsable, fecha_inicio, fecha_fin, estado, hora_inicio, hora_fin)
            if not validacion.exito:
                return validacion
            if self._modelo.obtener_por_id(id_taller) is None:
                return resultado_operacion.fallido('El taller ya no existe.')
            limpio = validacion.datos
            self._modelo.actualizar(id_taller, id_responsable, limpio['tema'], fecha_inicio, fecha_fin, limpio['lugar'], limpio['estado'], hora_inicio, hora_fin)
            self.registrar_auditoria('Modificación de taller')
            return resultado_operacion.correcto('Taller actualizado correctamente.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def _etapa_taller(self, taller):
        hoy = date.today()
        if hoy < taller.fecha_inicio:
            return 'Programado'
        if hoy > taller.fecha_finalizacion:
            return 'Finalizado'
        return 'En curso'

    def datos_para_archivar(self, id_taller):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            taller = self._modelo.obtener_por_id(id_taller)
            if taller is None:
                return resultado_operacion.fallido('El taller ya no existe.')
            datos = {
                'inscripciones': self._modelo.contar_inscripciones(id_taller),
                'etapa': self._etapa_taller(taller),
                'estado': taller.estado
            }
            return resultado_operacion.correcto(datos=datos)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def archivar(self, id_taller):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            taller = self._modelo.obtener_por_id(id_taller)
            if taller is None:
                return resultado_operacion.fallido('El taller ya no existe.')
            etapa = self._etapa_taller(taller)
            if etapa == 'En curso':
                return resultado_operacion.fallido('No se puede eliminar ni archivar un taller mientras está en curso.')
            if taller.estado == 'Inactivo':
                return resultado_operacion.fallido('Este taller ya está inactivo.')
            self._modelo.cambiar_estado(id_taller, 'Inactivo')
            self.registrar_auditoria('Archivado de taller')
            return resultado_operacion.correcto('Taller archivado. Se conservaron sus inscripciones y asistencias.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
