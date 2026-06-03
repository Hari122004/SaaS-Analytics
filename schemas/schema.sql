-- PostgreSQL schema for SaaS Business Analytics & Prediction Platform

CREATE TABLE IF NOT EXISTS users (
    id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    email text UNIQUE NOT NULL,
    name text NOT NULL,
    created_at timestamptz DEFAULT now(),
    role text DEFAULT 'customer'
);

CREATE TABLE IF NOT EXISTS customers (
    id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id text UNIQUE NOT NULL,
    name text NOT NULL,
    email text NOT NULL,
    status text NOT NULL DEFAULT 'active',
    plan_name text,
    monthly_amount numeric DEFAULT 0,
    annual_amount numeric DEFAULT 0,
    total_spent numeric DEFAULT 0,
    tenure_months integer DEFAULT 0,
    engagement_score integer DEFAULT 0,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id text NOT NULL,
    plan_name text NOT NULL,
    status text NOT NULL DEFAULT 'active',
    monthly_amount numeric DEFAULT 0,
    annual_amount numeric DEFAULT 0,
    started_at timestamptz DEFAULT now(),
    renewed_at timestamptz,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS revenue (
    id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id text,
    amount numeric NOT NULL DEFAULT 0,
    recorded_at timestamptz NOT NULL,
    category text DEFAULT 'subscription',
    notes text
);

CREATE TABLE IF NOT EXISTS predictions (
    id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id text,
    prediction_type text NOT NULL,
    probability numeric,
    model_version text,
    recorded_at timestamptz DEFAULT now(),
    details jsonb
);

-- Seed sample data
INSERT INTO users (email, name) VALUES
('alice@example.com','Alice Johnson'),
('brad@example.com','Brad Williams')
ON CONFLICT (email) DO NOTHING;

INSERT INTO customers (customer_id, name, email, status, plan_name, monthly_amount, annual_amount, total_spent, tenure_months, engagement_score)
VALUES
('CUST-001','Acme Corp','acme@example.com','active','Growth',1200,14400,43200,14,88),
('CUST-002','Pulse Media','pulse@example.com','churned','Starter',250,3000,9000,8,45),
('CUST-003','Nexa Labs','nexa@example.com','active','Enterprise',3600,43200,126000,26,95)
ON CONFLICT (customer_id) DO NOTHING;

INSERT INTO subscriptions (customer_id, plan_name, status, monthly_amount, annual_amount, started_at, renewed_at)
VALUES
('CUST-001','Growth','active',1200,14400,now() - interval '14 months', now() - interval '1 month'),
('CUST-002','Starter','churned',250,3000,now() - interval '8 months', now() - interval '3 months'),
('CUST-003','Enterprise','active',3600,43200,now() - interval '26 months', now() - interval '1 month')
ON CONFLICT (customer_id) DO NOTHING;

INSERT INTO revenue (customer_id, amount, recorded_at, category)
VALUES
('CUST-001',1200,now() - interval '5 months','subscription'),
('CUST-001',1200,now() - interval '4 months','subscription'),
('CUST-001',1200,now() - interval '3 months','subscription'),
('CUST-002',250,now() - interval '5 months','subscription'),
('CUST-002',250,now() - interval '4 months','subscription'),
('CUST-003',3600,now() - interval '5 months','subscription'),
('CUST-003',3600,now() - interval '4 months','subscription')
ON CONFLICT DO NOTHING;
