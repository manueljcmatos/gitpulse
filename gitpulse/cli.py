"""CLI interface for GitPulse."""

import click
import os
from .analyzer import RepoAnalyzer
from .dashboard import Dashboard


@click.group()
@click.version_option(version="1.0.0")
def app():
    """GitPulse - Visualize your repository's heartbeat."""
    pass


@app.command()
@click.argument("path", default=".")
@click.option("--days", "-d", default=30, help="Number of days to analyze")
@click.option("--branch", "-b", default=None, help="Branch to analyze")
def dashboard(path, days, branch):
    """Launch the interactive dashboard for a repository."""
    path = os.path.abspath(path)
    analyzer = RepoAnalyzer(path, days=days, branch=branch)
    data = analyzer.analyze()
    dash = Dashboard(data)
    dash.render()


@app.command()
@click.argument("path", default=".")
@click.option("--days", "-d", default=30, help="Number of days to analyze")
def summary(path, days):
    """Show a quick summary of repository activity."""
    path = os.path.abspath(path)
    analyzer = RepoAnalyzer(path, days=days)
    data = analyzer.analyze()
    Dashboard.print_summary(data)


@app.command()
@click.argument("path", default=".")
@click.option("--top", "-t", default=10, help="Number of top contributors")
def contributors(path, top):
    """Show top contributors ranked by commits."""
    path = os.path.abspath(path)
    analyzer = RepoAnalyzer(path)
    data = analyzer.analyze()
    Dashboard.print_contributors(data, top)


@app.command()
@click.argument("path", default=".")
def languages(path):
    """Show language breakdown of the repository."""
    path = os.path.abspath(path)
    analyzer = RepoAnalyzer(path)
    data = analyzer.get_languages()
    Dashboard.print_languages(data)
