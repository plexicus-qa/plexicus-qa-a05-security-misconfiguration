<?php
// VULNERABILITY: PHP config with credentials committed and web-accessible
define('DB_HOST', 'prod-db.internal');
define('DB_USER', 'root');
define('DB_PASS', 'P@ssw0rd123!');
define('DB_NAME', 'production');
define('AWS_KEY', 'AKIAIOSFODNN7EXAMPLE');
define('AWS_SECRET', 'wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY');
define('API_KEY', 'sk_live_51_hardcoded_stripe_key');
?>
