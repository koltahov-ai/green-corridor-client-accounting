-- create_db.sql
-- Создание базы данных и всех таблиц

CREATE DATABASE GreenCorridorDB;
GO

USE GreenCorridorDB;
GO

-- Таблица клиентов
CREATE TABLE Clients (
    ClientID INT IDENTITY(1,1) PRIMARY KEY,
    FullName NVARCHAR(200) NOT NULL,
    ContactPerson NVARCHAR(100) NULL,
    Phone VARCHAR(20) NULL,
    Email VARCHAR(100) NULL,
    Address NVARCHAR(200) NULL,
    INN VARCHAR(12) NULL,
    KPP VARCHAR(9) NULL,
    RegistrationDate DATE NOT NULL DEFAULT GETDATE()
);
GO

-- Таблица договоров
CREATE TABLE Contracts (
    ContractID INT IDENTITY(1,1) PRIMARY KEY,
    ClientID INT NOT NULL FOREIGN KEY REFERENCES Clients(ClientID) ON DELETE CASCADE,
    ContractNumber NVARCHAR(50) NOT NULL,
    ContractDate DATE NOT NULL,
    ExpiryDate DATE NULL,
    TotalAmount DECIMAL(18,2) NULL,
    Description NVARCHAR(500) NULL,
    CONSTRAINT UQ_ContractNumber UNIQUE (ContractNumber)
);
GO

-- Таблица грузов
CREATE TABLE Cargos (
    CargoID INT IDENTITY(1,1) PRIMARY KEY,
    ContractID INT NOT NULL FOREIGN KEY REFERENCES Contracts(ContractID) ON DELETE CASCADE,
    CargoName NVARCHAR(200) NOT NULL,
    Quantity DECIMAL(18,3) NULL,
    Unit NVARCHAR(20) NULL,
    WeightKg DECIMAL(18,3) NULL,
    VolumeM3 DECIMAL(18,3) NULL,
    CustomsValue DECIMAL(18,2) NULL,
    Status NVARCHAR(50) NULL,
    ArrivalDate DATE NULL,
    ReleaseDate DATE NULL
);
GO

-- Таблица платежей
CREATE TABLE Payments (
    PaymentID INT IDENTITY(1,1) PRIMARY KEY,
    ContractID INT NOT NULL FOREIGN KEY REFERENCES Contracts(ContractID) ON DELETE CASCADE,
    PaymentDate DATE NOT NULL,
    Amount DECIMAL(18,2) NOT NULL,
    PaymentType NVARCHAR(50) NULL,
    Comment NVARCHAR(255) NULL
);
GO