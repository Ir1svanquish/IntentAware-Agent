# Bundled software

IntentAware's own code is distributed under the MIT license in LICENSE.
The portable edition also contains software distributed by its respective authors.
The licenses folder records the versions and includes license texts.

- [CPython](https://www.python.org/downloads/source/) includes the standard library and its dependencies. See Python.txt for the PSF license and acknowledgements.
- [Qt](https://code.qt.io/cgit/qt/qtbase.git/), [PySide6 and Shiboken6](https://code.qt.io/cgit/pyside/pyside-setup.git/) are provided as separate shared libraries under LGPL version 3. Copyright The Qt Company Ltd and contributors. See LGPL-3.0-only.txt and GPL-3.0-only.txt. The libraries under _internal can be replaced with compatible builds. The matching sources are available by version in the [Qt source archives](https://download.qt.io/archive/qt/) and [Qt for Python archives](https://download.qt.io/official_releases/QtForPython/).
- [PyInstaller](https://github.com/pyinstaller/pyinstaller) supplies the executable bootloader. See PyInstaller.txt for the license and bootloader exception.

The package also contains Windows runtime libraries, OpenSSL and SQLite as part of the Python and Qt distributions. Their respective terms apply.
