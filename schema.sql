CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS papers (
  id text PRIMARY KEY,          -- e.g. PMC10801605
  title text NOT NULL,
  authors text,
  year int,
  study_type text,
  license text,
  url text NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
  id bigserial PRIMARY KEY,
  paper_id text NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  section text,
  content text NOT NULL,
  embedding vector(384) NOT NULL  -- size of bge-small vectors
);

-- questions asked through the web app each day, for the daily limit
CREATE TABLE IF NOT EXISTS daily_usage (
  day date PRIMARY KEY,
  questions int NOT NULL
);

-- visits to the web app each day (one per session, nothing about the visitor)
CREATE TABLE IF NOT EXISTS daily_visits (
  day date PRIMARY KEY,
  visits int NOT NULL
);

-- reports from the "Report a problem" button; created on first use too (see src/feedback.py)
CREATE TABLE IF NOT EXISTS feedback (
  id bigserial PRIMARY KEY,
  created_at timestamptz NOT NULL DEFAULT now(),
  kind text NOT NULL,
  message text NOT NULL,
  contact text,
  question text,
  answer text,
  papers text,
  outcome text
);
