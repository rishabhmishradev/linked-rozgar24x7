"""Quick start helper script for easy setup and launching."""

import os
import sys
import subprocess
from pathlib import Path


def print_header():
    """Print welcome header."""
    print("\n" + "="*70)
    print("🚀 RESUME PARSER - QUICK START")
    print("="*70 + "\n")


def check_python_version():
    """Check if Python 3.10+ is installed."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Error: Python 3.10+ required")
        print(f"   Current version: {version.major}.{version.minor}")
        print("   Download Python 3.10+ from https://www.python.org/downloads/")
        sys.exit(1)
    
    print(f"✅ Python {version.major}.{version.minor} detected")


def install_dependencies():
    """Install required packages."""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"]
        )
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        print("   Try manually: pip install -r requirements.txt")
        sys.exit(1)


def download_spacy_model():
    """Download spaCy model for NLP processing."""
    print("\n🔄 Downloading NLP model (one-time setup)...")
    try:
        import spacy
        try:
            spacy.load("en_core_web_sm")
            print("✅ NLP model already installed")
        except OSError:
            print("   Downloading en_core_web_sm (may take 1-2 minutes)...")
            subprocess.check_call(
                [sys.executable, "-m", "spacy", "download", "-q", "en_core_web_sm"]
            )
            print("✅ NLP model downloaded successfully")
    except ImportError:
        print("⚠️  spaCy not found - will be installed with dependencies")


def launch_web_app():
    """Launch the Streamlit web application."""
    print("\n🌐 Launching web interface...")
    print("   Browser will open automatically in a few seconds")
    print("   If not, visit: http://localhost:8501\n")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "app/web_app.py"],
            cwd=Path(__file__).parent,
            check=False
        )
    except KeyboardInterrupt:
        print("\n\n👋 Web app closed")


def run_tests():
    """Run the test suite."""
    print("\n🧪 Running tests...")
    try:
        subprocess.run(
            [sys.executable, "run_tests.py"],
            cwd=Path(__file__).parent,
            check=False
        )
    except KeyboardInterrupt:
        print("\n\n⏸️  Tests interrupted")


def show_menu():
    """Show interactive menu."""
    print("\n" + "="*70)
    print("What would you like to do?")
    print("="*70)
    print("\n1️⃣  Launch Web Interface (Recommended for non-technical users)")
    print("2️⃣  Run Tests (Verify parser is working correctly)")
    print("3️⃣  View Sample Resumes")
    print("4️⃣  Show Help / Documentation")
    print("5️⃣  Exit")
    print()
    
    choice = input("Enter your choice (1-5): ").strip()
    return choice


def show_samples():
    """Show available sample files."""
    samples_dir = Path(__file__).parent / "samples"
    
    print("\n" + "="*70)
    print("📁 SAMPLE FILES")
    print("="*70)
    
    if samples_dir.exists():
        print("\nResume Samples:")
        for resume in sorted(samples_dir.glob("resume_*.txt")):
            name = resume.stem.replace("resume_", "").replace("_", " ").title()
            print(f"  • {name}")
            print(f"    Filepath: {resume}")
        
        print("\nJob Description Samples:")
        for jd in sorted(samples_dir.glob("jd_*.txt")):
            name = jd.stem.replace("jd_", "").replace("_", " ").title()
            print(f"  • {name}")
            print(f"    Filepath: {jd}")
        
        print("\n💡 Use these files to test the parser!")
        print(f"   Location: {samples_dir}")
    else:
        print("❌ Samples directory not found")


def show_help():
    """Show help documentation."""
    print("\n" + "="*70)
    print("📚 HELP & DOCUMENTATION")
    print("="*70)
    
    print("""
WEB INTERFACE (Easiest):
  python quick_start.py  →  Choose option 1

COMMAND LINE:
  Parse a resume:
    python -m app.cli parse resume.pdf --format summary
  
  Parse a job description:
    python -m app.cli parse-jd job.txt --format summary

PYTHON CODE:
  from app.parsing.resume_parser import ResumeParser
  
  parser = ResumeParser()
  result = parser.parse_file("resume.pdf")
  print(result.entities)

For detailed documentation:
  See PARSING_GUIDE.md in the project root

For more examples:
  Check the samples/ directory
""")


def main():
    """Main entry point."""
    print_header()
    
    # First time setup
    check_python_version()
    install_dependencies()
    download_spacy_model()
    
    # Interactive menu
    while True:
        choice = show_menu()
        
        if choice == "1":
            launch_web_app()
            break
        elif choice == "2":
            run_tests()
        elif choice == "3":
            show_samples()
        elif choice == "4":
            show_help()
        elif choice == "5":
            print("\n👋 Goodbye!\n")
            break
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
        sys.exit(0)
