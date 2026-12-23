"""GradeSphere - Smart Student Performance Analyzer.

Application entry point.
"""

from ui.app import GradeSphereApp


def main():
    """Launch the GradeSphere CustomTkinter desktop application."""
    app = GradeSphereApp()
    app.mainloop()


if __name__ == "__main__":
    main()
