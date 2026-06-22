-- VULNERABILITY: Database backup committed to git and served via HTTP
CREATE TABLE users (
    id INTEGER PRIMARY KEY, username VARCHAR(80), email VARCHAR(120),
    password VARCHAR(120), role VARCHAR(20), ssn VARCHAR(20), credit_card VARCHAR(20)
);

INSERT INTO users VALUES (1, 'admin', 'admin@company.com', 'admin123', 'admin', '123-45-6789', '4111111111111111');
INSERT INTO users VALUES (2, 'alice', 'alice@company.com', 'alice_pass', 'user', '987-65-4321', '4222222222222222');
INSERT INTO users VALUES (3, 'bob', 'bob@company.com', 'bob_pass_1', 'user', '456-78-9012', '4333333333333333');

CREATE TABLE api_keys (
    id INTEGER PRIMARY KEY, service VARCHAR(80), key_value VARCHAR(200)
);
INSERT INTO api_keys VALUES (1, 'stripe', 'sk_live_51HardcodedStripeKey');
INSERT INTO api_keys VALUES (2, 'sendgrid', 'SG.HardcodedSendgridKey');
