import re
from datetime import date
from config.configuracion import ReglasNegocio, reglas_negocio

class ResultadoValidacion:

    def correcto(self, valor=None):
        return ResultadoValidacion(True, '', valor)

    def error(self, mensaje):
        return ResultadoValidacion(False, mensaje, None)

    def __init__(self, valido=False, mensaje='', valor=None):
        self.valido = valido
        self.mensaje = mensaje
        self.valor = valor

class Validador:
    _LETRAS = 'A-Za-zÁÉÍÓÚÜÑáéíóúüñ'
    _PATRON_NOMBRE = re.compile(f"^[{_LETRAS}]+(?:[ '\\-][{_LETRAS}]+)*$")
    _PATRON_CORREO = re.compile('^[A-Za-z0-9._%+\\-]+@[A-Za-z0-9\\-]+(?:\\.[A-Za-z0-9\\-]+)*\\.[A-Za-z]{2,}$')
    _PATRON_PREFIJO = re.compile('^\\+\\d{1,4}$')
    _PATRON_TELEFONO = re.compile('^\\d+$')
    LONGITUD_MAXIMA_CONTRASENA = 64

    def _limpiar(self, texto):
        return re.sub('\\s+', ' ', (texto or '').strip())

    def calcular_edad(self, fecha_nacimiento, hoy=None):
        hoy = hoy or date.today()
        cumplio = (hoy.month, hoy.day) >= (fecha_nacimiento.month, fecha_nacimiento.day)
        return hoy.year - fecha_nacimiento.year - (0 if cumplio else 1)

    def permite_escribir_nombre(self, texto):
        for caracter in texto:
            if not caracter.isalpha() and caracter not in " '-":
                return False
        return True

    def permite_escribir_digitos(self, texto, maximo):
        return len(texto) <= maximo and (texto == '' or (texto.isascii() and texto.isdigit()))

    def nombre_persona(self, texto, etiqueta='El nombre', maximo=150, minimo_palabras=1):
        nombre = self._limpiar(texto)
        if not nombre:
            return resultado_validacion.error(f'{etiqueta} es obligatorio.')
        for caracter in nombre:
            if caracter.isdigit():
                return resultado_validacion.error(f'{etiqueta} no puede contener números.')
        if not self._PATRON_NOMBRE.match(nombre):
            return resultado_validacion.error(f'{etiqueta} solo puede tener letras, espacios, guion y apóstrofe.')
        if len(nombre) < 2:
            return resultado_validacion.error(f'{etiqueta} es demasiado corto.')
        if len(nombre.split(' ')) < minimo_palabras:
            return resultado_validacion.error('Escribe el nombre y el apellido.')
        if len(nombre) > maximo:
            return resultado_validacion.error(f'{etiqueta} no puede superar {maximo} caracteres.')
        return resultado_validacion.correcto(nombre)

    def texto_obligatorio(self, texto, etiqueta, maximo, minimo=3):
        valor = self._limpiar(texto)
        if not valor:
            return resultado_validacion.error(f'{etiqueta} es obligatorio.')
        if len(valor) < minimo:
            return resultado_validacion.error(f'{etiqueta} debe tener al menos {minimo} caracteres.')
        if len(valor) > maximo:
            return resultado_validacion.error(f'{etiqueta} no puede superar {maximo} caracteres.')
        tiene_letras = False
        for caracter in valor:
            if caracter.isalpha():
                tiene_letras = True
                break
        if not tiene_letras:
            return resultado_validacion.error(f'{etiqueta} debe contener letras.')
        return resultado_validacion.correcto(valor)

    def correo(self, texto):
        valor = (texto or '').strip().lower()
        if not valor:
            return resultado_validacion.error('El correo es obligatorio.')
        if len(valor) > 150:
            return resultado_validacion.error('El correo no puede superar 150 caracteres.')
        if not self._PATRON_CORREO.match(valor):
            return resultado_validacion.error('Escribe un correo válido, por ejemplo nombre@ssf.org.')
        return resultado_validacion.correcto(valor)

    def contrasena(self, texto):
        minimo = reglas_negocio.LONGITUD_MINIMA_CONTRASENA
        if not texto:
            return resultado_validacion.error('La contraseña es obligatoria.')
        if len(texto) < minimo:
            return resultado_validacion.error(f'La contraseña debe tener al menos {minimo} caracteres.')
        if len(texto) > self.LONGITUD_MAXIMA_CONTRASENA:
            return resultado_validacion.error(f'La contraseña no puede superar {self.LONGITUD_MAXIMA_CONTRASENA} caracteres.')
        return resultado_validacion.correcto(texto)

    def confirmacion_contrasena(self, contrasena, repeticion):
        if not repeticion:
            return resultado_validacion.error('Repite la contraseña.')
        if contrasena != repeticion:
            return resultado_validacion.error('Las contraseñas no coinciden.')
        return resultado_validacion.correcto(repeticion)

    def codigo_recuperacion(self, texto):
        valor = (texto or '').strip().upper()
        if not valor:
            return resultado_validacion.error('El código de recuperación es obligatorio.')
        if len(valor) < 6 or len(valor) > 30:
            return resultado_validacion.error('El código de recuperación no tiene un formato válido.')
        return resultado_validacion.correcto(valor)

    def ci(self, texto):
        valor = (texto or '').strip()
        if not valor:
            return resultado_validacion.error('El CI es obligatorio.')
        if not (valor.isascii() and valor.isdigit()):
            return resultado_validacion.error('El CI solo puede contener números; no se permiten letras, espacios ni guiones.')
        if len(valor) < 5:
            return resultado_validacion.error('El CI debe tener al menos 5 dígitos.')
        if len(valor) > 10:
            return resultado_validacion.error('El CI no puede superar 10 dígitos.')
        return resultado_validacion.correcto(valor)

    def fecha_nacimiento(self, fecha):
        if fecha is None:
            return resultado_validacion.error('Selecciona la fecha de nacimiento.')
        if fecha > date.today():
            return resultado_validacion.error('La fecha de nacimiento no puede ser futura.')
        edad = self.calcular_edad(fecha)
        if edad < reglas_negocio.EDAD_MINIMA:
            return resultado_validacion.error(f'La edad mínima para participar es {reglas_negocio.EDAD_MINIMA} años.')
        if edad > reglas_negocio.EDAD_MAXIMA:
            return resultado_validacion.error(f'La edad máxima permitida es {reglas_negocio.EDAD_MAXIMA} años.')
        return resultado_validacion.correcto(fecha)

    def prefijo_telefono(self, texto):
        valor = (texto or '').strip()
        if not valor:
            return resultado_validacion.error('Selecciona el prefijo internacional.')
        if not self._PATRON_PREFIJO.match(valor):
            return resultado_validacion.error('El prefijo debe verse así: +591.')
        return resultado_validacion.correcto(valor)

    def numero_telefono(self, texto):
        valor = (texto or '').strip().replace(' ', '')
        if not valor:
            return resultado_validacion.error('El número de teléfono es obligatorio.')
        if not self._PATRON_TELEFONO.match(valor):
            return resultado_validacion.error('El teléfono solo puede tener números.')
        if not 6 <= len(valor) <= 12:
            return resultado_validacion.error('El teléfono debe tener entre 6 y 12 dígitos.')
        return resultado_validacion.correcto(valor)

    def rango_fechas_taller(self, inicio, fin):
        if inicio is None or fin is None:
            return resultado_validacion.error('Selecciona la fecha de inicio y la de finalización.')
        if fin < inicio:
            return resultado_validacion.error('La fecha de finalización no puede ser anterior a la de inicio.')
        return resultado_validacion.correcto((inicio, fin))

    def opcion_de_lista(self, valor, opciones, etiqueta):
        if not valor:
            return resultado_validacion.error(f'Selecciona {etiqueta}.')
        if valor not in list(opciones):
            return resultado_validacion.error(f'La opción elegida para {etiqueta} no es válida.')
        return resultado_validacion.correcto(valor)
validador = Validador()
resultado_validacion = ResultadoValidacion()
