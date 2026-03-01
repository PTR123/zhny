-- Initialize TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create sensor_data hypertable if it exists
-- This will be handled by the application, but we can prepare it here too

-- Optional: Create additional indexes or configurations
