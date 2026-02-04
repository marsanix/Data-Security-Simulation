-- Infinite Learning - Data Security Simulation
-- MySQL Database Initialization

-- Create database if not exists (already created by MYSQL_DATABASE env)
CREATE DATABASE IF NOT EXISTS infinite_learning;
USE infinite_learning;

-- Note: Tables are created by Flask SQLAlchemy
-- This file is for any additional setup or stored procedures

-- Grant privileges to application user
GRANT ALL PRIVILEGES ON infinite_learning.* TO 'il_user'@'%';
FLUSH PRIVILEGES;

-- View for checking encrypted data (demo purposes)
-- This shows what a DBA without app key would see
