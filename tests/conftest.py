"""Test configuration and fixtures."""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set test environment variables
os.environ["DEBUG"] = "true"
os.environ["LOG_LEVEL"] = "DEBUG"
