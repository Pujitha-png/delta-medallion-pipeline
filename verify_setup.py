"""Quick setup and verification script for the Delta Lake pipeline."""
import subprocess
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}\n")


def run_command(cmd, description):
    """Run a command and report results."""
    print(f"▶ {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"✓ {description} - Success")
            return True
        else:
            print(f"✗ {description} - Failed")
            if result.stderr:
                print(f"  Error: {result.stderr[:200]}")
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ {description} - Timeout")
        return False
    except Exception as e:
        print(f"✗ {description} - Exception: {e}")
        return False


def check_python_dependencies():
    """Check if required Python packages are installed."""
    print_section("Python Dependencies Check")
    
    required_packages = {
        "flask": "Flask API framework",
        "pydantic": "Schema validation",
        "pandas": "Data processing",
        "deltalake": "Delta Lake support",
        "duckdb": "SQL query engine",
    }
    
    all_ok = True
    for package, description in required_packages.items():
        try:
            __import__(package)
            print(f"✓ {package:20} - {description}")
        except ImportError:
            print(f"✗ {package:20} - {description}")
            all_ok = False
    
    return all_ok


def check_directory_structure():
    """Verify project directory structure."""
    print_section("Directory Structure Check")
    
    required_dirs = [
        "data/source",
        "data/lakehouse",
        "pipeline",
        "explorer/api",
        "explorer/ui/src",
        "docs",
    ]
    
    all_ok = True
    for dir_path in required_dirs:
        full_path = BASE_DIR / dir_path
        if full_path.exists():
            print(f"✓ {dir_path}")
        else:
            print(f"✗ {dir_path}")
            all_ok = False
    
    return all_ok


def check_required_files():
    """Check if critical files exist."""
    print_section("Required Files Check")
    
    required_files = [
        "pipeline/models.py",
        "pipeline/ingest.py",
        "pipeline/correct_data.py",
        "explorer/api/app.py",
        "explorer/ui/src/App.js",
        "explorer/ui/package.json",
        "docker-compose.yml",
        "Dockerfile",
        "requirements.txt",
        ".env.example",
        "README.md",
        "docs/transaction_log_analysis.md",
        "generate_sample_data.py",
    ]
    
    all_ok = True
    for file_path in required_files:
        full_path = BASE_DIR / file_path
        if full_path.exists():
            size_kb = full_path.stat().st_size / 1024
            print(f"✓ {file_path:45} ({size_kb:.1f} KB)")
        else:
            print(f"✗ {file_path}")
            all_ok = False
    
    return all_ok


def check_data_generation():
    """Check if sample data exists or generate it."""
    print_section("Sample Data Check")
    
    data_files = [
        "data/source/day_1.json.gz",
        "data/source/day_2.json.gz",
        "data/source/day_3.json.gz",
        "data/source/day_4.json.gz",
        "data/source/day_5.json.gz",
    ]
    
    missing = [f for f in data_files if not (BASE_DIR / f).exists()]
    
    if missing:
        print(f"Missing {len(missing)} data files:")
        for f in missing:
            print(f"  - {f}")
        
        print("\n▶ Generating sample data...")
        result = run_command(
            f"cd {BASE_DIR} && python generate_sample_data.py",
            "Sample data generation"
        )
        return result
    else:
        print("✓ All sample data files exist")
        for f in data_files:
            path = BASE_DIR / f
            size_mb = path.stat().st_size / (1024 * 1024)
            print(f"  ✓ {f:40} ({size_mb:.2f} MB)")
        return True


def check_docker():
    """Check if Docker is available."""
    print_section("Docker Availability Check")
    
    docker_ok = run_command("docker --version", "Docker installation")
    compose_ok = run_command("docker-compose --version", "Docker Compose installation")
    
    return docker_ok and compose_ok


def print_next_steps():
    """Print instructions for running the pipeline."""
    print_section("Next Steps")
    
    steps = [
        ("Run ingestion pipeline", [
            "python pipeline/ingest.py --day 1",
            "python pipeline/ingest.py --day 2",
            "python pipeline/ingest.py --day 3",
            "python pipeline/ingest.py --day 4",
            "python pipeline/ingest.py --day 5",
        ]),
        ("Recover from bad batch", [
            "python pipeline/correct_data.py",
        ]),
        ("Start with Docker", [
            "docker-compose up --build",
        ]),
        ("Or run separately", [
            "flask run",
            "cd explorer/ui && npm install && npm start",
        ]),
    ]
    
    for i, (title, commands) in enumerate(steps, 1):
        print(f"\n{i}. {title}")
        for cmd in commands:
            print(f"   $ {cmd}")
    
    print("\n3. Open http://localhost:5000 in your browser\n")


def main():
    """Run all checks."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  Delta Lake Medallion Pipeline - Setup Verification".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    
    results = {
        "Directory Structure": check_directory_structure(),
        "Required Files": check_required_files(),
        "Python Dependencies": check_python_dependencies(),
        "Sample Data": check_data_generation(),
        "Docker": check_docker(),
    }
    
    # Summary
    print_section("Setup Summary")
    
    all_passed = True
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:10} {check}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print_next_steps()
        print("=" * 60)
        print("✓ All checks passed! You're ready to go.")
        print("=" * 60 + "\n")
        return 0
    else:
        print("\n✗ Some checks failed. Please review the errors above.")
        print("=" * 60 + "\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
