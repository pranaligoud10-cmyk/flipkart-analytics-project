-- Flipkart Analytics Project
-- Database schema

CREATE DATABASE IF NOT EXISTS flipkart_db;

USE flipkart_db;


-- Table 1: Flipkart Other Products

CREATE TABLE IF NOT EXISTS flipkart_other_products (
    product_id INT NOT NULL PRIMARY KEY,
    product_name VARCHAR(255),
    category VARCHAR(50),
    sub_category VARCHAR(50),
    brand VARCHAR(50),
    retail_price DECIMAL(12,2),
    discount_price DECIMAL(12,2),
    discount_percentage DECIMAL(6,2),
    discount_amount DECIMAL(12,2),
    price_difference DECIMAL(12,2),
    rating FLOAT,
    num_reviews INT,
    seller_name VARCHAR(100),
    stock_status VARCHAR(30),
    rating_category VARCHAR(20)
);


-- Table 2: Category Catalog

CREATE TABLE IF NOT EXISTS category_catalog (
    product_id INT NOT NULL PRIMARY KEY,
    category VARCHAR(50),
    sub_category VARCHAR(50),
    product_name VARCHAR(255),
    brand VARCHAR(50),
    retail_price DECIMAL(12,2),
    discount_price DECIMAL(12,2),
    discount_percentage DECIMAL(6,2),
    discount_amount DECIMAL(12,2),
    rating FLOAT,
    num_reviews INT,
    product_url TEXT
);


-- Table 3: Seller Performance

CREATE TABLE IF NOT EXISTS seller_performance (
    product_id INT NOT NULL PRIMARY KEY,
    seller_name VARCHAR(100),
    product_name VARCHAR(255),
    rating FLOAT,
    num_reviews INT,
    stock_status VARCHAR(30),
    rating_category VARCHAR(20)
);


-- Table 4: Seller Summary

CREATE TABLE IF NOT EXISTS seller_summary (
    seller_name VARCHAR(100),
    seller_avg_rating DOUBLE,
    seller_total_reviews DECIMAL(32,0)
);