import csv
from models.conexion import ErrorBaseDatos

from controllers.resultado import ControladorConSesion, ResultadoOperacion, resultado_operacion
from models.auditoria_model import AuditoriaModel

class AuditoriaController(ControladorConSesion):

    def __init__(self, usuario):
        super().__init__(usuario)
        self.modelo = AuditoriaModel()

    def listar(self):
        try:
            permiso = self._exigir_administrador()
            if permiso:
                return permiso
            return resultado_operacion.correcto(datos=self.modelo.listar())
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)

    def exportar_csv(self, ruta):
        try:
            permiso = self._exigir_administrador()
            if permiso:
                return permiso
            filas = self.modelo.listar(limite=5000)
            try:
                with open(ruta, 'w', newline='', encoding='utf-8-sig') as archivo:
                    escritor = csv.writer(archivo)
                    escritor.writerow(['ID', 'Usuario', 'Correo', 'Acción', 'Resultado', 'Fecha', 'Hora'])
                    for fila in filas:
                        escritor.writerow(fila)
            except OSError as error:
                return resultado_operacion.fallido(f'No se pudo guardar el archivo: {error.strerror}')
            return resultado_operacion.correcto('La auditoría se exportó correctamente.')
        except ErrorBaseDatos as error:
            return resultado_operacion.fallido(error.mensaje)
