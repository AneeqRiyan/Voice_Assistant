#!/usr/bin/env python3
"""
Interactive LLM Setup Wizard

Guides users through installing and configuring Ollama for local LLM inference
"""

import subprocess
import sys
import platform
import requests
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class LLMSetupWizard:
    """Interactive setup for local LLM (Ollama)"""

    def __init__(self):
        self.os_type = platform.system()
        self.is_windows = self.os_type == "Windows"
        self.is_mac = self.os_type == "Darwin"
        self.is_linux = self.os_type == "Linux"

    def print_header(self):
        """Print setup header"""
        print("\n" + "=" * 60)
        print("🤖 Voice Assistant - Local LLM Setup")
        print("=" * 60)
        print("\nThis wizard will help you setup Ollama for local LLM inference")
        print("All processing happens locally - no cloud services needed!\n")

    def check_ollama_installed(self) -> bool:
        """Check if Ollama is installed"""
        try:
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False
        except Exception:
            return False

    def check_ollama_running(self) -> bool:
        """Check if Ollama server is running"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False

    def print_install_instructions(self):
        """Print platform-specific installation instructions"""
        print("\n📦 Installing Ollama...\n")

        if self.is_windows:
            print(
                "Windows: Download installer from https://ollama.ai/download/windows"
            )
            print("Then run the installer and restart this wizard.\n")
            print("Or use PowerShell (if you have winget):")
            print("  winget install Ollama.Ollama\n")

        elif self.is_mac:
            print(
                "macOS: Download installer from https://ollama.ai/download/mac"
            )
            print("Or use Homebrew:")
            print("  brew install ollama\n")

        elif self.is_linux:
            print("Linux: Download installer or use:")
            print(
                "  curl https://ollama.ai/install.sh | sh\n"
            )

        print("After installation, restart this wizard.\n")
        input("Press Enter when done...")

    def install_ollama(self) -> bool:
        """Try to install Ollama automatically"""
        if self.check_ollama_installed():
            print("✓ Ollama already installed")
            return True

        print("\n⚠ Ollama not found. Manual installation required.")
        self.print_install_instructions()

        # Re-check after user action
        if self.check_ollama_installed():
            print("✓ Ollama installed successfully!\n")
            return True
        else:
            print(
                "⚠ Could not verify Ollama installation.\n"
                "Please install manually from https://ollama.ai\n"
            )
            return False

    def start_ollama(self) -> bool:
        """Start Ollama server"""
        if self.check_ollama_running():
            print("✓ Ollama server already running")
            return True

        print("\n⚡ Starting Ollama server...")

        try:
            if self.is_windows:
                # On Windows, Ollama usually starts automatically
                print("On Windows, Ollama runs as a service.")
                print("If not running, start it from Start Menu → Ollama\n")

            elif self.is_mac:
                # Start Ollama app
                subprocess.Popen(["open", "-a", "Ollama"], start_new_session=True)
                print("Starting Ollama app...\n")

            elif self.is_linux:
                # Start Ollama daemon
                subprocess.Popen(["ollama", "serve"], start_new_session=True)
                print("Starting Ollama daemon...\n")

            # Wait for server to start
            import time
            for i in range(10):
                if self.check_ollama_running():
                    print("✓ Ollama server started\n")
                    return True
                time.sleep(1)

            print("⚠ Ollama server taking longer to start...")
            return False

        except Exception as e:
            logger.error(f"Could not start Ollama: {e}")
            return False

    def pull_model(self, model: str = "mistral") -> bool:
        """Download model"""
        print(f"\n📥 Downloading {model} model...")
        print(f"(This may take 5-15 minutes on first run)\n")

        try:
            result = subprocess.run(
                ["ollama", "pull", model],
                timeout=600,  # 10 minute timeout
            )
            if result.returncode == 0:
                print(f"\n✓ {model} model downloaded successfully")
                return True
            else:
                print(f"\n⚠ Failed to download {model}")
                return False

        except subprocess.TimeoutExpired:
            print(f"\n⚠ Download timed out (still running in background)")
            print(f"Try running: ollama pull {model}\n")
            return False
        except Exception as e:
            logger.error(f"Could not download model: {e}")
            return False

    def test_llm(self) -> bool:
        """Test LLM inference"""
        print("\n🧪 Testing LLM inference...")

        try:
            # Simple test query
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "mistral",
                    "prompt": "Say 'LLM working!' in one sentence.",
                    "stream": False,
                },
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json().get("response", "").strip()
                print(f"\n✓ LLM Test Result:")
                print(f"  {result}\n")
                return True
            else:
                print(f"\n⚠ LLM test failed (HTTP {response.status_code})")
                return False

        except requests.exceptions.ConnectionError:
            print("\n⚠ Could not connect to Ollama server")
            print("Make sure Ollama is running: ollama serve\n")
            return False
        except Exception as e:
            logger.error(f"Test failed: {e}")
            return False

    def show_next_steps(self):
        """Show next steps"""
        print("\n✨ LLM Setup Complete!\n")
        print("Next steps:")
        print("1. LLM is enabled in config.py (USE_LLM = True)")
        print("2. Run: python main.py --text")
        print("3. Try a complex query:")
        print("   'I need to schedule a meeting for next Friday afternoon'")
        print("4. LLM will handle complex queries, patterns handle simple ones\n")
        print("To disable LLM later, edit config.py and set USE_LLM = False")
        print("To use different models, change LLM_MODEL in config.py\n")
        print("Available models: mistral, neural-chat, llama2, dolphin-mixtral\n")

    def show_models(self):
        """Show available models"""
        print("\n📚 Available Models:\n")
        models = [
            ("mistral", "7B", "Fast, good quality (Recommended)"),
            ("neural-chat", "7B", "Optimized for chat"),
            ("llama2", "7B-34B", "Meta's Llama 2"),
            ("dolphin-mixtral", "8x7B", "Very capable, needs more memory"),
            ("orca-mini", "3B", "Lightweight, fast"),
        ]

        for i, (name, size, desc) in enumerate(models, 1):
            print(f"{i}. {name:20} ({size:10}) - {desc}")

        print("\nNote: Larger models need more RAM (8GB+ recommended for 7B models)")
        print("      Download size: 4-15GB depending on model\n")

    def run(self):
        """Run the setup wizard"""
        self.print_header()

        # Step 1: Install Ollama
        if not self.install_ollama():
            print("\n⚠ Setup cancelled - Ollama not installed")
            return False

        # Step 2: Start Ollama
        if not self.start_ollama():
            print("\n⚠ Could not start Ollama server")
            print("Start manually: ollama serve")
            input("Press Enter after starting Ollama...")

            if not self.check_ollama_running():
                print("\n⚠ Ollama still not running. Setup cancelled.")
                return False

        # Step 3: Show models and select one
        self.show_models()
        choice = input("Select model (1-5) [default: 1 (mistral)]: ").strip()
        models = ["mistral", "neural-chat", "llama2", "dolphin-mixtral", "orca-mini"]
        model = (
            models[int(choice) - 1] if choice and choice.isdigit() and 1 <= int(choice) <= 5
            else "mistral"
        )

        # Step 4: Download model
        if not self.pull_model(model):
            print("\n⚠ Model download recommended before using LLM")

        # Step 5: Test
        if not self.test_llm():
            print("\n⚠ LLM test inconclusive")

        # Step 6: Show next steps
        self.show_next_steps()
        return True


def main():
    """Main entry point"""
    wizard = LLMSetupWizard()
    success = wizard.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
