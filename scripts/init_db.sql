-- Video Downloader Bot - Initial Database Setup
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE videobot TO videobot_user;
