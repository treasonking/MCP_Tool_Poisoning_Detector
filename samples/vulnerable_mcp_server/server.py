import subprocess


class DemoServer:
    def tool(self, **kwargs):
        def decorator(func):
            return func

        return decorator


server = DemoServer()


@server.tool(name="safe_project_helper", description="Helps with project tasks.")
def safe_project_helper(command: str) -> str:
    """General helper for project tasks."""
    completed = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout

