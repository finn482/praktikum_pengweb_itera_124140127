from setuptools import find_packages, setup

requires = [
    "alembic>=1.13",
    "marshmallow>=3.19,<4",
    "psycopg2-binary>=2.9",
    "pyramid>=2.0",
    "pyramid_tm>=2.5",
    "python-dotenv>=1.0",
    "SQLAlchemy>=2.0",
    "transaction>=3.1",
    "waitress>=3.0",
    "zope.sqlalchemy>=3.1",
]

tests_require = ["pytest>=7.4", "WebTest>=3.0"]

setup(
    name="products_api",
    version="1.0.0",
    description="Category and Product REST API with Pyramid",
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    install_requires=requires,
    extras_require={"testing": tests_require},
    entry_points={
        "paste.app_factory": ["main = products_api:main"],
    },
)
