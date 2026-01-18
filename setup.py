from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="the-referee",
    version="0.1.0",
    description="A decision-steering AI agent that transforms Q&A into structured decision facilitation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Samuel Strategy",
    author_email="strategysamuel@example.com",
    url="https://github.com/strategysamuel/the-referee",
    project_urls={
        "Bug Reports": "https://github.com/strategysamuel/the-referee/issues",
        "Source": "https://github.com/strategysamuel/the-referee",
        "Documentation": "https://github.com/strategysamuel/the-referee#readme",
    },
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pytest>=7.0.0",
        "hypothesis>=6.0.0",
    ],
    entry_points={
        "console_scripts": [
            "referee=cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Office/Business :: Financial :: Investment",
    ],
    keywords="decision-making, ai, cli, analysis, trade-offs, constraints",
)