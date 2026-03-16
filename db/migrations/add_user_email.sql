ALTER TABLE users
  ADD COLUMN email VARCHAR(255) NOT NULL,
  ADD UNIQUE KEY ux_users_email (email);

-- Optional: ensure existing admin user has an email
UPDATE users SET email = 'admin@example.com' WHERE email = '' OR email IS NULL;
