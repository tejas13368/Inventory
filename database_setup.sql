CREATE DATABASE IF NOT EXISTS manual_ledger;
USE manual_ledger;

CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    batch_no VARCHAR(50),
    price DECIMAL(10,2),
    quantity INT,
    description TEXT
);

CREATE TABLE bills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100),
    total_amount DECIMAL(10,2),
    bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);