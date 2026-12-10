-- INCLUDE lets the public stats queries run as index-only scans instead of reading the wide analysis_jobs rows.
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_status_completed ON analysis_jobs(status, completed_at) INCLUDE (feature_count, agent);
