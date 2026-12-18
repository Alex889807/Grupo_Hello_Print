CREATE DATABASE sgp_violencia;
USE sgp_violencia;

CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(90) NOT NULL,
    correo VARCHAR(150) UNIQUE NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    rol ENUM('Administrador', 'Coordinador', 'Voluntario') NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    codigo_recuperacion_hash VARCHAR(255) NOT NULL,
    intentos_recuperacion INT NOT NULL DEFAULT 0,
    debe_cambiar_contrasena TINYINT(1) NOT NULL DEFAULT 0
);

CREATE TABLE talleres (
    id_taller INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    tema VARCHAR(150) NOT NULL,
    fecha_registro DATE NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_finalizacion DATE NOT NULL,
    lugar VARCHAR(150) NOT NULL,
    estado ENUM('Activo', 'Inactivo') NOT NULL DEFAULT 'Activo',
    hora_inicio TIME DEFAULT NULL,
    hora_finalizacion TIME DEFAULT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
);

CREATE TABLE participantes (
    id_participante INT AUTO_INCREMENT PRIMARY KEY,
    codigo_unico VARCHAR(30) UNIQUE NOT NULL,
    ci VARCHAR(10) UNIQUE NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    genero ENUM('Masculino', 'Femenino', 'Otro') NOT NULL,
    prefijo_telefono VARCHAR(5) NOT NULL,
    telefono_contacto VARCHAR(15) NOT NULL,
    titular_telefono ENUM('Participante', 'Madre', 'Padre', 'Tutor') NOT NULL,
    fecha_registro DATE NOT NULL
);

CREATE TABLE inscripciones (
    id_inscripcion INT AUTO_INCREMENT PRIMARY KEY,
    id_taller INT NOT NULL,
    id_participante INT NOT NULL,
    fecha_inscripcion DATE NOT NULL,
    UNIQUE (id_taller, id_participante),
    FOREIGN KEY (id_taller) REFERENCES talleres(id_taller),
    FOREIGN KEY (id_participante) REFERENCES participantes(id_participante)
);

CREATE TABLE asistencias (
    id_asistencia INT AUTO_INCREMENT PRIMARY KEY,
    id_inscripcion INT NOT NULL,
    fecha_sesion DATETIME NOT NULL,
    estado ENUM('Presente', 'Ausente', 'Justificado') NOT NULL,
    UNIQUE (id_inscripcion, fecha_sesion),
    FOREIGN KEY (id_inscripcion) REFERENCES inscripciones(id_inscripcion)
);

CREATE TABLE auditoria (
    id_auditoria INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT DEFAULT NULL,
    usuario VARCHAR(90) NOT NULL,
    correo VARCHAR(150) NOT NULL,
    accion VARCHAR(255) NOT NULL,
    resultado ENUM('Exitoso', 'Fallido') NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE SET NULL
);
