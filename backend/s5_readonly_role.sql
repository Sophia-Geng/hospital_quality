-- S5: read-only database role for AI-generated SQL.
-- Run once as the database owner (e.g. in the Neon SQL editor).
-- Replace CHANGE_ME with a strong password; never commit the real one.
-- Then set DATABASE_URL_READONLY to a connection string that logs in as s5_reader.

CREATE ROLE s5_reader WITH LOGIN PASSWORD 'CHANGE_ME';

-- Every session of this role is read-only, and slow queries are stopped.
ALTER ROLE s5_reader SET default_transaction_read_only = on;
ALTER ROLE s5_reader SET statement_timeout = '5s';

GRANT USAGE ON SCHEMA public TO s5_reader;

-- Only the two data tables. No access to users or sessions.
GRANT SELECT ON hospitals, heart_failure_readmissions TO s5_reader;

-- Check (should list only SELECT on the two tables):
-- SELECT table_name, privilege_type FROM information_schema.role_table_grants
-- WHERE grantee = 's5_reader';
