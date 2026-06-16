-- AK Jumper Desktop - Database Schema
-- PostgreSQL schema for the AK Jumper desktop application

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==================== Users ====================

CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT PRIMARY KEY,
    username VARCHAR(255) DEFAULT '',
    name VARCHAR(255) DEFAULT '',
    allowed INTEGER DEFAULT 0,
    banned INTEGER DEFAULT 0,
    total_requests INTEGER DEFAULT 0,
    last_use TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ==================== Allowed Users ====================

CREATE TABLE IF NOT EXISTS allowed_users (
    user_id BIGINT PRIMARY KEY,
    username VARCHAR(255) DEFAULT '',
    name VARCHAR(255) DEFAULT '',
    added_by BIGINT,
    added_date TIMESTAMP DEFAULT NOW()
);

-- ==================== User Platform ====================

CREATE TABLE IF NOT EXISTS user_platform (
    user_id BIGINT PRIMARY KEY,
    platform VARCHAR(50) DEFAULT 'android'
);

-- ==================== Proxies ====================

CREATE TABLE IF NOT EXISTS proxies (
    user_id BIGINT PRIMARY KEY,
    proxy_type VARCHAR(20) DEFAULT 'http',
    host VARCHAR(255),
    port INTEGER DEFAULT 0,
    username VARCHAR(255) DEFAULT '',
    password VARCHAR(255) DEFAULT ''
);

-- ==================== AppsFlyer Games ====================

CREATE TABLE IF NOT EXISTS games_af (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255) DEFAULT '',
    package VARCHAR(255) DEFAULT '',
    dev_key VARCHAR(255) DEFAULT '',
    emoji VARCHAR(10) DEFAULT ''
);

CREATE TABLE IF NOT EXISTS events_af (
    id SERIAL PRIMARY KEY,
    game_id INTEGER REFERENCES games_af(id) ON DELETE CASCADE,
    event_name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255) DEFAULT '',
    event_type VARCHAR(50) DEFAULT 'level',
    revenue FLOAT DEFAULT NULL,
    level_value INTEGER DEFAULT NULL
);

-- ==================== Adjust Games ====================

CREATE TABLE IF NOT EXISTS games_adj (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255) DEFAULT '',
    app_token VARCHAR(255) DEFAULT '',
    emoji VARCHAR(10) DEFAULT ''
);

CREATE TABLE IF NOT EXISTS events_adj (
    id SERIAL PRIMARY KEY,
    game_id INTEGER REFERENCES games_adj(id) ON DELETE CASCADE,
    event_name VARCHAR(255) NOT NULL,
    event_token VARCHAR(255) DEFAULT '',
    display_name VARCHAR(255) DEFAULT '',
    level_value INTEGER DEFAULT NULL
);

-- ==================== Singular Games ====================

CREATE TABLE IF NOT EXISTS games_singular (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255) DEFAULT '',
    package VARCHAR(255) DEFAULT '',
    app_key VARCHAR(255) DEFAULT '',
    emoji VARCHAR(10) DEFAULT ''
);

CREATE TABLE IF NOT EXISTS events_singular (
    id SERIAL PRIMARY KEY,
    game_id INTEGER REFERENCES games_singular(id) ON DELETE CASCADE,
    event_name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255) DEFAULT '',
    event_type VARCHAR(50) DEFAULT 'level',
    level_value INTEGER DEFAULT NULL
);

-- ==================== Farm Tasks ====================

CREATE TABLE IF NOT EXISTS farm_tasks (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    task_name VARCHAR(255) DEFAULT '',
    platform VARCHAR(50) DEFAULT 'android',
    game_id INTEGER DEFAULT 0,
    game_name VARCHAR(255) DEFAULT '',
    start_level INTEGER DEFAULT 1,
    end_level INTEGER DEFAULT 100,
    total_days INTEGER DEFAULT 30,
    current_day INTEGER DEFAULT 1,
    current_level INTEGER DEFAULT 1,
    mode VARCHAR(50) DEFAULT 'normal',
    status VARCHAR(50) DEFAULT 'running',
    created_date TIMESTAMP DEFAULT NOW(),
    aifa VARCHAR(255) DEFAULT '',
    gaid VARCHAR(255) DEFAULT '',
    af_uid VARCHAR(255) DEFAULT '',
    gps_adid VARCHAR(255) DEFAULT '',
    idfa VARCHAR(255) DEFAULT '',
    idfv VARCHAR(255) DEFAULT '',
    singular_uid VARCHAR(255) DEFAULT ''
);

-- ==================== Subscription Plans ====================

CREATE TABLE IF NOT EXISTS subscription_plans (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    duration_days INTEGER DEFAULT 30,
    price FLOAT DEFAULT 0,
    daily_limit INTEGER DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE
);

-- ==================== Subscriptions ====================

CREATE TABLE IF NOT EXISTS subscriptions (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    plan_id INTEGER DEFAULT NULL,
    plan_name VARCHAR(255) DEFAULT '',
    daily_limit INTEGER DEFAULT 100,
    daily_used INTEGER DEFAULT 0,
    last_reset_date DATE DEFAULT NULL,
    start_date TIMESTAMP DEFAULT NOW(),
    end_date TIMESTAMP,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

-- ==================== Payment Settings ====================

CREATE TABLE IF NOT EXISTS payment_settings (
    method VARCHAR(100) PRIMARY KEY,
    address VARCHAR(500) DEFAULT '',
    instructions TEXT DEFAULT '',
    binance_api_key VARCHAR(500) DEFAULT '',
    binance_api_secret VARCHAR(500) DEFAULT '',
    display_name VARCHAR(255) DEFAULT '',
    is_active BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ==================== Payment Requests ====================

CREATE TABLE IF NOT EXISTS payment_requests (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    user_name VARCHAR(255) DEFAULT '',
    user_username VARCHAR(255) DEFAULT '',
    plan_id INTEGER DEFAULT NULL,
    plan_name VARCHAR(255) DEFAULT '',
    method VARCHAR(100) DEFAULT '',
    amount FLOAT DEFAULT 0,
    transaction_id VARCHAR(500) DEFAULT '',
    proof_file_id VARCHAR(500) DEFAULT '',
    status VARCHAR(50) DEFAULT 'pending',
    admin_id BIGINT DEFAULT NULL,
    processed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ==================== Indexes ====================

CREATE INDEX IF NOT EXISTS idx_users_allowed ON users(allowed);
CREATE INDEX IF NOT EXISTS idx_users_banned ON users(banned);
CREATE INDEX IF NOT EXISTS idx_farm_tasks_user ON farm_tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_farm_tasks_status ON farm_tasks(status);
CREATE INDEX IF NOT EXISTS idx_subscriptions_user ON subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON subscriptions(status);
CREATE INDEX IF NOT EXISTS idx_payment_requests_status ON payment_requests(status);
CREATE INDEX IF NOT EXISTS idx_events_af_game ON events_af(game_id);
CREATE INDEX IF NOT EXISTS idx_events_adj_game ON events_adj(game_id);
CREATE INDEX IF NOT EXISTS idx_events_singular_game ON events_singular(game_id);
