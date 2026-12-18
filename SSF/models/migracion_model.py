
import mysql.connector
from config.configuracion import configuracion_base_datos


class ErrorMigracion(RuntimeError):
    pass


class MigracionModelo:

    def _crear_plan_codigos(self, participantes):
        plan = []
        propietario_por_codigo = {}
        propietario_por_destino = {}

        for id_participante, codigo_actual in participantes:
            id_numerico = int(id_participante)
            codigo_nuevo = f'PART-{id_numerico:04d}'

            if codigo_actual:
                propietario_actual = propietario_por_codigo.get(codigo_actual)
                if propietario_actual is not None and propietario_actual != id_numerico:
                    raise ErrorMigracion(
                        f'El código actual {codigo_actual} está duplicado en la tabla participantes.'
                    )
                propietario_por_codigo[codigo_actual] = id_numerico

            propietario_destino = propietario_por_destino.get(codigo_nuevo)
            if propietario_destino is not None and propietario_destino != id_numerico:
                raise ErrorMigracion(f'El código destino {codigo_nuevo} no es único.')
            propietario_por_destino[codigo_nuevo] = id_numerico
            plan.append((id_numerico, codigo_actual, codigo_nuevo))

        for id_participante, codigo_actual, codigo_nuevo in plan:
            propietario = propietario_por_codigo.get(codigo_nuevo)
            if propietario is not None and propietario != id_participante:
                raise ErrorMigracion(
                    f'El código {codigo_nuevo} ya pertenece al participante {propietario}. '
                    'No se modificaron los códigos. Revisa esos registros antes de continuar.'
                )

        return plan

    def _conectar(self):
        datos = configuracion_base_datos.parametros_conexion()
        try:
            return mysql.connector.connect(
                host=datos['host'],
                port=datos['port'],
                user=datos['user'],
                password=datos['password'],
                database=datos['database'],
                charset=datos['charset'],
                connection_timeout=5,
                autocommit=False,
            )
        except mysql.connector.Error as error:
            raise ErrorMigracion(
                'No se pudo preparar la base de datos para la actualización automática. '
                f'Verifica XAMPP y config/configuracion.py. Detalle: {error}'
            ) from error

    def aplicar_mejoras(self):
        db = self._conectar()
        cursor = db.cursor()
        resumen = {
            'columna_activo_agregada': False,
            'codigos_actualizados': 0,
            'participantes_revisados': 0,
        }

        try:
            cursor.execute("SHOW TABLES LIKE 'usuarios'")
            if cursor.fetchone() is None:
                raise ErrorMigracion(
                    'No existe la tabla usuarios. Importa primero la base de datos del proyecto.'
                )

            cursor.execute("SHOW TABLES LIKE 'participantes'")
            if cursor.fetchone() is None:
                raise ErrorMigracion(
                    'No existe la tabla participantes. Importa primero la base de datos del proyecto.'
                )

            cursor.execute(
                'SELECT id_participante, codigo_unico '
                'FROM participantes ORDER BY id_participante'
            )
            participantes = cursor.fetchall()
            plan_codigos = self._crear_plan_codigos(participantes)
            resumen['participantes_revisados'] = len(plan_codigos)

            cursor.execute("SHOW COLUMNS FROM usuarios LIKE 'activo'")
            columna_activo = cursor.fetchone()
            if columna_activo is None:
                cursor.execute(
                    'ALTER TABLE usuarios '
                    'ADD COLUMN activo TINYINT(1) NOT NULL DEFAULT 1'
                )
                resumen['columna_activo_agregada'] = True
            else:
                permite_nulos = str(columna_activo[2]).upper() == 'YES'
                valor_predeterminado = columna_activo[4]
                predeterminado_correcto = valor_predeterminado in (1, '1')
                if permite_nulos or not predeterminado_correcto:
                    cursor.execute('UPDATE usuarios SET activo = 1 WHERE activo IS NULL')
                    cursor.execute(
                        'ALTER TABLE usuarios '
                        'MODIFY activo TINYINT(1) NOT NULL DEFAULT 1'
                    )

            for id_participante, codigo_actual, codigo_nuevo in plan_codigos:
                if codigo_actual != codigo_nuevo:
                    cursor.execute(
                        'UPDATE participantes SET codigo_unico = %s '
                        'WHERE id_participante = %s',
                        (codigo_nuevo, id_participante),
                    )
                    resumen['codigos_actualizados'] += cursor.rowcount

            db.commit()
            return resumen

        except ErrorMigracion:
            db.rollback()
            raise
        except mysql.connector.Error as error:
            db.rollback()
            raise ErrorMigracion(
                'No se pudo completar la actualización automática de la base de datos. '
                f'Detalle de MySQL: {error}'
            ) from error
        except Exception:
            db.rollback()
            raise
        finally:
            cursor.close()
            db.close()


migracion_model = MigracionModelo()
