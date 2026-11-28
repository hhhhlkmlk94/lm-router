"""Application-wide constants (single source: APP_VERSION)."""

APP_NAME = "LM Router"
APP_VERSION = "1.2.0"  # synced with pyproject + version.json by tests/test_version_sync.py
BUILD_NUMBER = 3  # synced with pyproject tool.flet.build_number; version.json may lag (held back)

ENGINE_URL = "https://router.kiri.ng/run.py"
GITHUB_RELEASE_URL = "https://github.com/hhhhlkmlk94/lm-router/releases/latest"
UPDATE_CONFIG_URL = "https://raw.githubusercontent.com/hhhhlkmlk94/lm-router/zh-cn/version.json"
GITHUB_REPO_URL = "https://github.com/hhhhlkmlk94/lm-router"
DEFAULT_GATEWAY_PORT = 8082

SETTINGS_FILE = "app_settings.json"
CONVERSATIONS_DIR = "conversations"

LOG_RING_SIZE = 500
