CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    description TEXT,
    workplace_type VARCHAR(50),
    city VARCHAR(100),
    state VARCHAR(50),
    job_type VARCHAR(50),
    published_date TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    url TEXT,
    raw_json JSONB,
    visualizada BOOLEAN DEFAULT FALSE,
    inscrito BOOLEAN DEFAULT FALSE,
    status_candidatura VARCHAR(50),
    aplicado_em TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS application_log (
    id SERIAL PRIMARY KEY,
    job_id INTEGER NOT NULL REFERENCES jobs(id),
    status VARCHAR(50),
    checked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
