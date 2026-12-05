-- Credentials of the users; their stores stay in b2b-bff
CREATE TABLE account (
    id              UUID         PRIMARY KEY,
    email           VARCHAR(120) NOT NULL,
    password_hash   VARCHAR(100) NOT NULL,
    active          BOOLEAN      NOT NULL DEFAULT TRUE,
    failed_attempts INTEGER      NOT NULL DEFAULT 0,
    locked_until    TIMESTAMPTZ
);

CREATE UNIQUE INDEX account_email_idx ON account (lower(email));
