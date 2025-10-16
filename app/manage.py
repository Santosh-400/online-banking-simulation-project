import click
from dotenv import load_dotenv
import os

# Load .env file from the app directory
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

from .db import engine
from .models import Base

@click.group()
def cli():
    pass

@cli.command()
def createdb():
    Base.metadata.create_all(engine)
    click.echo("Tables created.")

if __name__ == "__main__":
    cli()
