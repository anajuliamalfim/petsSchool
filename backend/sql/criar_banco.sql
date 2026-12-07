CREATE DATABASE IF NOT EXISTS cadastro_pets
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE cadastro_pets;

CREATE TABLE IF NOT EXISTS tutores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    telefone VARCHAR(15) NOT NULL,
    cpf_cnpj VARCHAR(14) NULL,
    email VARCHAR(150) NULL,
    data_nascimento DATE NULL,
    cep VARCHAR(9) NULL,
    rua VARCHAR(150) NULL,
    numero VARCHAR(20) NULL,
    bairro VARCHAR(100) NULL,
    cidade VARCHAR(100) NULL,
    estado VARCHAR(2) NULL
);

CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    tutor_id INT NOT NULL,
    CONSTRAINT fk_pet_tutor
        FOREIGN KEY (tutor_id)
        REFERENCES tutores(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);
