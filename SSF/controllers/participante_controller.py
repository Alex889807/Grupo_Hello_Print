from models.conexion import ErrorBaseDatos

from datetime import date
from config.configuracion import ReglasNegocio, reglas_negocio
from controllers.resultado import ControladorConSesion, ResultadoOperacion, resultado_operacion
from models.participante_model import ParticipanteModel
from models.taller_model import TallerModel
from models.usuario_model import Usuario
from utils.validaciones import Validador, validador

class ParticipanteController(ControladorConSesion):

    def __init__(self, usuario, modelo=None):
        super().__init__(usuario)
        self._modelo = modelo or ParticipanteModel()
        self._modelo_taller = TallerModel()

    def listar(self, texto='', id_taller=None):
        try:
            if self.es_coordinador or self.es_administrador:
                datos = self._modelo.listar(texto, id_taller=id_taller)
            else:
                ambito = self.usuario.id_usuario
                datos = self._modelo.listar_resumen(texto, id_usuario=ambito, id_taller=id_taller)
            return resultado_operacion.correcto(datos=datos)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def listar_talleres_filtro(self):
        try:
            ambito = None
            if self.usuario.rol == 'Voluntario':
                ambito = self.usuario.id_usuario
            talleres = self._modelo_taller.listar(id_usuario=ambito)
            return resultado_operacion.correcto(datos=talleres)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def obtener(self, id_participante):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            participante = self._modelo.obtener_por_id(id_participante)
            if participante is None:
                return resultado_operacion.fallido('El participante ya no existe.')
            return resultado_operacion.correcto(datos=participante)
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def describir_edad(self, fecha_nacimiento):
        if fecha_nacimiento is None or fecha_nacimiento > date.today():
            return ''
        edad = validador.calcular_edad(fecha_nacimiento)
        categoria = reglas_negocio.categoria_de_edad(edad)
        if categoria is None:
            return f'{edad} años · fuera del rango permitido'
        return f'{edad} años · {categoria}'

    def _validar(self, ci, nombre, fecha_nacimiento, genero, prefijo, telefono, titular, excluir_id=None):
        validacion = resultado_operacion.desde_validaciones({'nombre': validador.nombre_persona(nombre, 'El nombre completo', maximo=150, minimo_palabras=2), 'ci': validador.ci(ci), 'fecha_nacimiento': validador.fecha_nacimiento(fecha_nacimiento), 'genero': validador.opcion_de_lista(genero, reglas_negocio.GENEROS, 'el género'), 'prefijo': validador.prefijo_telefono(prefijo), 'telefono': validador.numero_telefono(telefono), 'titular': validador.opcion_de_lista(titular, reglas_negocio.TITULARES_TELEFONO, 'a quién pertenece el teléfono')})
        if validacion.exito and self._modelo.existe_ci(validacion.datos['ci'], excluir_id):
            return resultado_operacion.con_errores({'ci': 'Ya existe un participante con este CI.'})
        return validacion

    def registrar(self, ci, nombre, fecha_nacimiento, genero, prefijo, telefono, titular):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            validacion = self._validar(ci, nombre, fecha_nacimiento, genero, prefijo, telefono, titular)
            if not validacion.exito:
                return validacion
            d = validacion.datos
            id_nuevo, codigo = self._modelo.crear(d['ci'], d['nombre'], d['fecha_nacimiento'], d['genero'], d['prefijo'], d['telefono'], d['titular'])
            self.registrar_auditoria('Registro de participante')
            return resultado_operacion.correcto(f'Participante registrado con el código {codigo}.', datos={'id': id_nuevo, 'codigo': codigo})
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def actualizar(self, id_participante, ci, nombre, fecha_nacimiento, genero, prefijo, telefono, titular):
        try:
            negado = self._exigir_coordinador()
            if negado:
                return negado
            validacion = self._validar(ci, nombre, fecha_nacimiento, genero, prefijo, telefono, titular, excluir_id=id_participante)
            if not validacion.exito:
                return validacion
            if self._modelo.obtener_por_id(id_participante) is None:
                return resultado_operacion.fallido('El participante ya no existe.')
            d = validacion.datos
            self._modelo.actualizar(id_participante, d['ci'], d['nombre'], d['fecha_nacimiento'], d['genero'], d['prefijo'], d['telefono'], d['titular'])
            self.registrar_auditoria('Modificación de participante')
            return resultado_operacion.correcto('Datos del participante actualizados.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def datos_para_eliminar(self, id_participante):
        try:
            negado = self._exigir_coordinador_o_admin()
            if negado:
                return negado
            return resultado_operacion.correcto(datos=self._modelo.contar_inscripciones(id_participante))
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def eliminar(self, id_participante):
        try:
            negado = self._exigir_coordinador_o_admin()
            if negado:
                return negado
            self._modelo.eliminar_con_dependencias(id_participante)
            self.registrar_auditoria('Eliminación de participante')
            return resultado_operacion.correcto('Participante eliminado.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
