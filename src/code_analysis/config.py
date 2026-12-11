SUPPORTED_EXTENSIONS = {".py"}

MAX_SOURCE_FILES = 100

MAX_FILE_SIZE_BYTES = 500_000

EXCLUDED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "build",
    "dist",
    "vendor",
    ".pytest_cache"
}

RISK_WEIGHTS = {
    "complexity": 0.35,
    "security": 0.40,
    "quality": 0.25
}