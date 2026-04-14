CREATE DATABASE SqlVisualizerDB;
GO

USE SqlVisualizerDB;
GO

CREATE TABLE department (
    id INT PRIMARY KEY IDENTITY(1,1),
    dept_name VARCHAR(100) NOT NULL
);
GO

CREATE TABLE employee (
    id INT PRIMARY KEY IDENTITY(1,1),
    name VARCHAR(100) NOT NULL,
    salary INT NOT NULL,
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES department(id)
);
GO

INSERT INTO department (dept_name)
VALUES
('HR'),
('Engineering'),
('Finance'),
('Marketing');
GO

INSERT INTO employee (name, salary, dept_id)
VALUES
('Santosh', 60000, 2),
('Ravi', 45000, 1),
('Priya', 70000, 2),
('Anjali', 52000, 3),
('Kiran', 40000, 4);
GO