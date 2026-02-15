"""Rich terminal dashboard for git analytics."""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.text import Text
from rich.columns import Columns
from rich import box
from typing import Dict, Any, List


console = Console()

LOGO = r"""
   _____ _ _   _____       _
  / ____(_) | |  __ \     | |
 | |  __ _| |_| |__) |   _| |___  ___
 | | |_ | | __|  ___/ | | | / __|/ _ \
 | |__| | | |_| |   | |_| | \__ \  __/
  \_____|_|\__|_|    \__,_|_|___/\___|
"""


class Dashboard:
    """Rich terminal dashboard for git analytics."""

    def __init__(self, data: Dict[str, Any]):
        self.data = data

    def _make_activity_chart(self) -> str:
        """Create a text-based activity chart for daily commits."""
        daily = self.data["daily_commits"]
        if not daily:
            return "  No commits in this period."
        max_val = max(daily.values()) if daily else 1
        bars = []
        for date in sorted(daily.keys())[-14:]:
            count = daily[date]
            bar_len = int((count / max_val) * 20) if max_val > 0 else 0
            bar = "\u2588" * bar_len + "\u2591" * (20 - bar_len)
            bars.append(f"  {date[-5:]} {bar} {count}")
        return "\n".join(bars)

    def _make_hour_chart(self) -> str:
        """Create an hourly commit distribution chart."""
        hourly = self.data["hourly_commits"]
        if not hourly:
            return "  No data available."
        max_val = max(hourly.values()) if hourly else 1
        lines = []
        for hour in range(24):
            count = hourly.get(hour, 0)
            bar_len = int((count / max_val) * 15) if max_val > 0 else 0
            bar = "\u2593" * bar_len
            if count > 0:
                lines.append(f"  {hour:02d}:00 {bar} {count}")
            else:
                lines.append(f"  {hour:02d}:00")
        return "\n".join(lines)

    def render(self):
        """Render the full dashboard."""
        console.print(Text(LOGO, style="bold cyan"))
        console.print()

        data = self.data

        # -- Repository Overview Panel --
        summary = Table(show_header=False, box=None, padding=(0, 2))
        summary.add_column(style="bold cyan", width=16)
        summary.add_column(style="bold white")
        summary.add_row("Repository", data["path"])
        summary.add_row("Branch", data["branch"])
        summary.add_row("Period", f"Last {data['days']} days")
        summary.add_row("Total Commits", str(data["total_commits"]))
        summary.add_row("Contributors", str(data["total_authors"]))
        summary.add_row("Lines Added", f"[green]+{data['total_insertions']:,}[/green]")
        summary.add_row("Lines Removed", f"[red]-{data['total_deletions']:,}[/red]")
        summary.add_row("Branches", str(data["branches"]))

        console.print(
            Panel(
                summary,
                title="[bold white]Repository Overview[/bold white]",
                border_style="cyan",
                padding=(1, 2),
            )
        )

        # -- Daily Commit Activity Panel --
        activity = self._make_activity_chart()
        console.print(
            Panel(
                activity,
                title="[bold white]Daily Commit Activity (last 14 days)[/bold white]",
                border_style="green",
                padding=(1, 2),
            )
        )

        # -- Hourly Distribution Panel --
        hours = self._make_hour_chart()
        console.print(
            Panel(
                hours,
                title="[bold white]Commits by Hour of Day[/bold white]",
                border_style="yellow",
                padding=(1, 2),
            )
        )

        # -- Top Contributors --
        if data["authors"]:
            self.print_contributors(data, 10)

        # -- Recent Commits Table --
        if data["commits"]:
            table = Table(
                title="Recent Commits",
                box=box.ROUNDED,
                border_style="blue",
                title_style="bold white",
            )
            table.add_column("Hash", style="yellow", width=10)
            table.add_column("Author", style="cyan", width=20)
            table.add_column("Message", style="white", min_width=30)
            table.add_column("Date", style="dim", width=12)
            for commit in data["commits"][:10]:
                table.add_row(
                    commit["hash"],
                    commit["author"][:20],
                    commit["message"][:60],
                    commit["date"].strftime("%Y-%m-%d"),
                )
            console.print(table)

        # -- Recent Tags --
        if data.get("recent_tags"):
            tag_lines = "\n".join(
                f"  \U0001f3f7  {tag}" for tag in data["recent_tags"]
            )
            console.print(
                Panel(
                    tag_lines,
                    title="[bold white]Recent Tags[/bold white]",
                    border_style="magenta",
                    padding=(1, 2),
                )
            )

        console.print()
        console.print(
            "[dim]Generated by GitPulse v1.0.0 "
            "-- https://github.com/yourusername/gitpulse[/dim]"
        )

    @staticmethod
    def print_summary(data: Dict[str, Any]):
        """Print a quick summary."""
        console.print(Text(LOGO, style="bold cyan"))
        console.print()

        net = data["total_insertions"] - data["total_deletions"]
        net_str = f"+{net}" if net >= 0 else str(net)

        stats = [
            f"  [bold cyan]Commits:[/bold cyan]        {data['total_commits']}",
            f"  [bold cyan]Contributors:[/bold cyan]   {data['total_authors']}",
            f"  [bold cyan]Lines changed:[/bold cyan]  "
            f"[green]+{data['total_insertions']:,}[/green] / "
            f"[red]-{data['total_deletions']:,}[/red] "
            f"(net: {net_str})",
            f"  [bold cyan]Branches:[/bold cyan]       {data['branches']}",
            f"  [bold cyan]Tags:[/bold cyan]           {len(data.get('tags', []))}",
        ]
        console.print(
            Panel(
                "\n".join(stats),
                title=f"[bold white]{data['path']}[/bold white]",
                subtitle=f"[dim]Last {data['days']} days[/dim]",
                border_style="cyan",
                padding=(1, 2),
            )
        )

    @staticmethod
    def print_contributors(data: Dict[str, Any], top: int = 10):
        """Print top contributors."""
        authors = data.get("authors", {})
        if not authors:
            console.print("[dim]No contributors found in this period.[/dim]")
            return

        table = Table(
            title="Top Contributors",
            box=box.ROUNDED,
            border_style="magenta",
            title_style="bold white",
        )
        table.add_column("#", style="dim", width=4, justify="right")
        table.add_column("Author", style="cyan", min_width=20)
        table.add_column("Commits", style="bold white", justify="right", width=8)
        table.add_column("Distribution", style="green", min_width=30)

        max_commits = max(authors.values()) if authors else 1
        for i, (author, count) in enumerate(
            sorted(authors.items(), key=lambda x: -x[1])[:top], 1
        ):
            bar_len = int((count / max_commits) * 30)
            bar = "\u2588" * bar_len
            table.add_row(str(i), author, str(count), bar)

        console.print(table)

    @staticmethod
    def print_languages(data: Dict[str, int]):
        """Print language breakdown."""
        if not data:
            console.print("[dim]No recognized source files found.[/dim]")
            return

        table = Table(
            title="Language Breakdown",
            box=box.ROUNDED,
            border_style="cyan",
            title_style="bold white",
        )
        table.add_column("Language", style="bold cyan", min_width=15)
        table.add_column("Files", justify="right", style="white", width=8)
        table.add_column("Percentage", justify="right", style="yellow", width=10)
        table.add_column("Distribution", style="blue", min_width=30)

        total = sum(data.values())
        for lang, count in sorted(data.items(), key=lambda x: -x[1]):
            pct = (count / total * 100) if total > 0 else 0
            bar_len = int(pct / 100 * 30)
            bar = "\u2588" * bar_len
            table.add_row(lang, str(count), f"{pct:.1f}%", bar)

        console.print(table)
        console.print(f"\n  [dim]Total source files: {total}[/dim]")
