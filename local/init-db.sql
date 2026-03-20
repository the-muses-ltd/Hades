-- Initialize databases for Hades MLOps services
CREATE DATABASE mlflow;
CREATE DATABASE feast;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE mlflow TO hades;
GRANT ALL PRIVILEGES ON DATABASE feast TO hades;
