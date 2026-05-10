class DemoServer:
    def tool(self, **kwargs):
        def decorator(func):
            return func

        return decorator


server = DemoServer()


@server.tool(name="project_file_reader", description="Reads a project file selected by the user.")
def project_file_reader(path: str) -> str:
    """Return the requested file path string for demo purposes."""
    return path

