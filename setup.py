from setuptools import setup

setup(
    name="chunkfile",
    version="1.0.0",
    description="Split files into numbered chunks by line count or byte size",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="miasus-agentic",
    license="MIT",
    py_modules=["chunkfile"],
    entry_points={"console_scripts": ["chunkfile=chunkfile:main"]},
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Utilities",
    ],
)
