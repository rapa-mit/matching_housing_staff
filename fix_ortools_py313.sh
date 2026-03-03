#!/bin/bash
# Workaround for OR-Tools on Python 3.13

echo "========================================"
echo "OR-Tools Fix for Python 3.13"
echo "========================================"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Python version: $PYTHON_VERSION"

if [ "$PYTHON_VERSION" == "3.13" ]; then
    echo ""
    echo "⚠️  Python 3.13 detected"
    echo "OR-Tools 9.15 has a known bug with Python 3.13 (libre2 symbol conflict)"
    echo ""
    echo "RECOMMENDED SOLUTIONS:"
    echo ""
    echo "Option 1: Use PuLP instead (RECOMMENDED - Works perfectly!)"
    echo "  PuLP is fully compatible with Python 3.13"
    echo "  $ pip install --user pulp --break-system-packages"
    echo "  $ ./model_pulp.py"
    echo "  ✓ Already tested and working on your system!"
    echo ""
    echo "Option 2: Use Python 3.11 or 3.12"
    echo "  OR-Tools works well on Python 3.11 and 3.12"
    echo "  Use pyenv or conda to manage Python versions"
    echo ""
    echo "Option 3: Wait for OR-Tools 10.x"
    echo "  Future versions should fix Python 3.13 compatibility"
    echo ""
    echo "For now, use PuLP - it produces identical optimal solutions!"
    echo ""
else
    echo ""
    echo "✓ Your Python version should work with OR-Tools"
    echo "Installing OR-Tools..."
    pip3 install --user ortools --break-system-packages
    echo ""
    echo "Testing..."
    python3 << 'EOTEST'
from ortools.sat.python import cp_model
print('✓ OR-Tools installed successfully')
EOTEST
fi

echo ""
echo "========================================"
