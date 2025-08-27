from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="qwen-image-edit-api",
    version="2.0.0",
    author="Hanish Keloth",
    author_email="",
    description="FastAPI-based REST API for Qwen-Image-Edit optimized for Apple Silicon",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/hanishkeloth/qwen-image-edit-api",
    project_urls={
        "Bug Tracker": "https://github.com/hanishkeloth/qwen-image-edit-api/issues",
        "Documentation": "https://github.com/hanishkeloth/qwen-image-edit-api#readme",
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: MacOS :: MacOS X",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Multimedia :: Graphics :: Graphics Conversion",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Environment :: MacOS X",
    ],
    python_requires=">=3.10",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.100.0",
        "uvicorn[standard]>=0.20.0",
        "python-multipart>=0.0.5",
        "pillow>=10.0.0",
        "aiofiles>=23.0.0",
        "psutil>=5.9.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "httpx>=0.24.0",
            "black>=23.0.0",
            "isort>=5.12.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "test": [
            "requests>=2.31.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "qwen-api=main:main",
        ],
    },
    keywords="qwen, image editing, api, fastapi, mac silicon, m1, m2, m3, m4, apple silicon",
)