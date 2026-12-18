from getpass import getpass
from models.conexion import conexion
from models.usuario_model import UsuarioModel
from utils.seguridad import seguridad

def main():
    conexion.verificar()
    modelo = UsuarioModel()
    correo = input('Correo del Administrador: ').strip().lower()
    nombre = input('Nombre: ').strip()
    contrasena = getpass('Contraseña (mínimo 8 caracteres): ')
    codigo = getpass('Código de recuperación: ')
    if len(contrasena) < 8 or len(codigo) < 8:
        print('La contraseña y el código deben tener al menos 8 caracteres.')
        return
    if modelo.buscar_por_correo(correo):
        print('Ese correo ya está registrado.')
        return
    modelo.crear(nombre, correo, 'Administrador', seguridad.generar_hash(contrasena), seguridad.generar_hash_codigo(codigo), False)
    print('Cuenta Administrador creada. Guarda el código de recuperación en un lugar seguro.')
if __name__ == '__main__':
    main()
