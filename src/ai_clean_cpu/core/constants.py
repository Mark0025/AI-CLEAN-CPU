"""Constants for the AI Clean CPU application."""

# Directories to skip during analysis for safety
SKIP_DIRS = {
    "/System",
    "/Library",
    "/usr",
    "/bin",
    "/sbin",
    "/etc",
    "/var",
    "/private/var",
    "/private/etc",
    "/private/tmp",
    "/Applications",
    "/System/Library",
    "/usr/lib",
    "/usr/bin",
    "/usr/sbin",
    "/usr/share",
    "/usr/local",
    "/opt",
}

# AI conversation directories to protect
PROTECTED_AI_DIRECTORIES = {
    ".claude",
    ".cursor",
    ".warp",
    ".copilot",
    ".github-copilot",
    ".vscode",
    ".cursor-tutor",
    ".ai-assistant",
    ".chatgpt",
    ".openai",
    ".anthropic",
    ".perplexity",
    ".bard",
    ".gemini",
}

# Default configuration
DEFAULT_MAX_WORKERS = 6
DEFAULT_MAX_DEPTH = None
DEFAULT_DRY_RUN = True
