-- depends: 0001.accounts
-- Fictitious demo accounts, all with password colima-demo; b2b-bff links them by id
INSERT INTO account (id, email, password_hash, active) VALUES
    ('00000000-0000-4000-8000-000000000001', 'pepito@demo.test', '$2a$10$q79Epuv5zNUFbuMeWIcJlOSnr8dMDw5KU1t/BtMq5zYNw1utUUNM6', TRUE),
    ('00000000-0000-4000-8000-000000000002', 'maria@demo.test',  '$2a$10$q79Epuv5zNUFbuMeWIcJlOSnr8dMDw5KU1t/BtMq5zYNw1utUUNM6', TRUE),
    ('00000000-0000-4000-8000-000000000003', 'baja@demo.test',   '$2a$10$q79Epuv5zNUFbuMeWIcJlOSnr8dMDw5KU1t/BtMq5zYNw1utUUNM6', FALSE);
