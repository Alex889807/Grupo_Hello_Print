import secrets
import string
import bcrypt


class Seguridad:

    PREFIJO_CODIGO = "SSF"
    LONGITUD_BLOQUE_CODIGO = 4

    def __init__(self):
        self.caracteres_codigo = ""
        for caracter in string.ascii_uppercase + string.digits:
            if caracter not in "O0I1":
                self.caracteres_codigo += caracter

    def generar_hash(self, texto):
        sal = bcrypt.gensalt()
        return bcrypt.hashpw(texto.encode("utf-8"), sal).decode("utf-8")

    def verificar_hash(self, texto, hash_guardado):
        try:
            return bcrypt.checkpw(texto.encode("utf-8"), hash_guardado.encode("utf-8"))
        except (ValueError, TypeError):
            return False

    def generar_contrasena_temporal(self, longitud=10):
        letras_mayusculas = "ABCDEFGHJKLMNPQRSTUVWXYZ"
        letras_minusculas = "abcdefghijkmnpqrstuvwxyz"
        numeros = "23456789"
        todos = letras_mayusculas + letras_minusculas + numeros

        while True:
            texto = ""
            for numero in range(longitud):
                texto += secrets.choice(todos)
            tiene_mayuscula = False
            tiene_minuscula = False
            tiene_numero = False
            for caracter in texto:
                if caracter in letras_mayusculas:
                    tiene_mayuscula = True
                if caracter in letras_minusculas:
                    tiene_minuscula = True
                if caracter in numeros:
                    tiene_numero = True
            if tiene_mayuscula and tiene_minuscula and tiene_numero:
                return texto

    def _generar_bloque_codigo(self):
        bloque = ""
        for numero in range(self.LONGITUD_BLOQUE_CODIGO):
            bloque += secrets.choice(self.caracteres_codigo)
        return bloque

    def generar_codigo_recuperacion(self):
        bloque_uno = self._generar_bloque_codigo()
        bloque_dos = self._generar_bloque_codigo()
        return self.PREFIJO_CODIGO + "-" + bloque_uno + "-" + bloque_dos

    def normalizar_codigo(self, codigo):
        return codigo.strip().upper()

    def generar_hash_codigo(self, codigo):
        return self.generar_hash(self.normalizar_codigo(codigo))

    def verificar_codigo(self, codigo, hash_guardado):
        return self.verificar_hash(self.normalizar_codigo(codigo), hash_guardado)


seguridad = Seguridad()
