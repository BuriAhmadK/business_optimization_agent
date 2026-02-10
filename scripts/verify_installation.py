"""Verify installation and configuration."""

import sys
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python version {version.major}.{version.minor} is too old. Need 3.9+")
        return False


def check_dependencies():
    """Check if required packages are installed."""
    required = [
        'google.generativeai',
        'pandas',
        'numpy',
        'openpyxl',
        'pulp',
        'dotenv'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('.', '_') if '.' in package else package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    return len(missing) == 0, missing


def check_env_file():
    """Check if .env file exists and has API key."""
    env_path = Path('.env')
    
    if not env_path.exists():
        print("❌ .env file not found")
        print("   Copy .env.example to .env and add your API key")
        return False
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    if 'GEMINI_API_KEY=' in content:
        if 'your_gemini_api_key_here' in content or 'GEMINI_API_KEY=\n' in content:
            print("⚠️  .env exists but API key not set")
            print("   Edit .env and add your Gemini API key")
            return False
        else:
            print("✅ .env file configured")
            return True
    else:
        print("❌ .env file missing GEMINI_API_KEY")
        return False


def check_directories():
    """Check if required directories exist."""
    dirs = [
        'config',
        'agents',
        'tools',
        'memory',
        'utils',
        'workspace'
    ]
    
    all_exist = True
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✅ {dir_name}/")
        else:
            print(f"❌ {dir_name}/ - NOT FOUND")
            all_exist = False
    
    return all_exist


def main():
    """Run all checks."""
    print("=" * 60)
    print("Optimization Copilot - Installation Verification")
    print("=" * 60)
    
    print("\n📦 Checking Python version...")
    python_ok = check_python_version()
    
    print("\n📦 Checking dependencies...")
    deps_ok, missing = check_dependencies()
    
    if not deps_ok:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
    
    print("\n🔧 Checking configuration...")
    env_ok = check_env_file()
    
    print("\n📁 Checking directory structure...")
    dirs_ok = check_directories()
    
    print("\n" + "=" * 60)
    
    if python_ok and deps_ok and env_ok and dirs_ok:
        print("✅ All checks passed! You're ready to go.")
        print("\nRun: python main.py")
    else:
        print("⚠️  Some issues found. Please fix them before running.")
        if not deps_ok:
            print("\n1. Install dependencies:")
            print("   pip install -r requirements.txt")
        if not env_ok:
            print("\n2. Configure API key:")
            print("   cp .env.example .env")
            print("   Edit .env and add your Gemini API key")
            print("   Get key from: https://makersuite.google.com/app/apikey")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
