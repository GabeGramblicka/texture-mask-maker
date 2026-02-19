#!/bin/bash
# Build script for Mask Packer

echo "Building Mask Packer executable..."

# Check if PyInstaller is installed
if ! python3 -m pip show pyinstaller > /dev/null 2>&1; then
  echo "Installing PyInstaller..."
  python3 -m pip install pyinstaller --break-system-packages
fi

# Build the executable
python3 -m PyInstaller --onefile --windowed \
  --name "mask" \
  --add-data "$(python3 -c 'import tkinterdnd2; import os; print(os.path.dirname(tkinterdnd2.__file__))'):tkinterdnd2" \
  mask.py

echo ""
echo "Build complete!"
echo "Executable located at: dist/mask"
sudo mv dist/mask /usr/local/bin/mask
echo "Moved binary to local path"
echo ""
echo "You can run it with: ./dist/mask"
