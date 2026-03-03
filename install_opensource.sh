#!/bin/bash
# Installation script for open-source solvers

echo "========================================"
echo "Installing Housing Staff Matching Tools"
echo "========================================"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
python3 --version

echo ""
echo "Installing dependencies..."
pip3 install --upgrade pip --break-system-packages

echo ""
echo "Installing core packages..."
pip3 install pandas numpy --break-system-packages

echo ""

if [ "$PYTHON_VERSION" == "3.13" ]; then
    echo "⚠️  Python 3.13 detected"
    echo "OR-Tools has a known bug with Python 3.13"
    echo ""
    echo "Installing PuLP (recommended for Python 3.13)..."
    pip3 install pulp --break-system-packages
    echo ""
    echo "✓ PuLP installed successfully!"
    echo ""
    echo "To use: ./model_pulp.py"
else
    echo "Choose optimization solver:"
    echo "  1) OR-Tools (Recommended - fast, professional)"
    echo "  2) PuLP (Most portable - simple, reliable)"
    echo "  3) Both"
    echo ""
    read -p "Enter choice (1-3): " choice

    case $choice in
      1)
        echo "Installing OR-Tools..."
        pip3 install ortools --break-system-packages
        ;;
      2)
        echo "Installing PuLP..."
        pip3 install pulp --break-system-packages
        ;;
      3)
        echo "Installing both OR-Tools and PuLP..."
        pip3 install ortools pulp --break-system-packages
        ;;
      *)
        echo "Invalid choice. Installing OR-Tools by default..."
        pip3 install ortools --break-system-packages
        ;;
    esac
fi

echo ""
echo "========================================"
echo "Installation complete!"
echo "========================================"
echo ""
echo "To test the installation, run:"
if [ "$PYTHON_VERSION" == "3.13" ]; then
    echo "  ./model_pulp.py"
else
    echo "  ./model_ortools.py"
    echo "  or"
    echo "  ./model_pulp.py"
fi
echo ""
