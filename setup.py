from setuptools import setup, find_packages
from pathlib import Path

long_description = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")

setup(
    name="smart-file-organizer",
    version="1.0.0",
    author="nord342",
    description=(
        "Bulk file renamer and organizer — sort Downloads, photos by EXIF date, "
        "and documents into folders automatically."
    ),
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/nord342/smart-file-organizer",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0",
    ],
    extras_require={
        "exif": ["Pillow>=9.0"],
        "config": ["pyyaml>=6.0"],
        "all": ["Pillow>=9.0", "pyyaml>=6.0"],
    },
    entry_points={
        "console_scripts": [
            "sfo=smart_organizer.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: Console",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Desktop Environment :: File Managers",
        "Topic :: Utilities",
    ],
    keywords=[
        "file organizer", "bulk rename", "file renamer", "photo organizer",
        "downloads cleaner", "exif", "file sorter", "media organizer",
        "batch rename", "file management", "photo date rename",
    ],
)
