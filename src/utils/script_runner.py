from src.utils.logger import Logger
from src.utils.config import config
from src.utils.themes import theme_icon
from pathlib import Path
import platform
import shlex
import subprocess


class ScriptRunner:

    def __init__(self, logger: Logger, **kwargs):
        super().__init__(**kwargs)
        self.logger = logger
        
    
    def run(self, script_path: str, external_terminal: bool = False, parameters: str = "") -> None:
        """Run a script based on its file extension."""
        script_path = Path(script_path)
        if not script_path.exists():
            self.logger.error(f"Script {script_path} does not exist.")
            return
        if script_path.suffix.lower() == ".py":
            icon = theme_icon(config.theme, "\U0001F40D", "[PY]")
            self.logger.system(f"Executing Python {icon} script: {script_path.name}")
            if external_terminal:
                self.run_in_external_terminal(
                    ["python", str(script_path)], script_extension=script_path.suffix
                )
            else:
                self.run_subprocess(["python", str(script_path), *shlex.split(parameters)])
        elif script_path.suffix.lower() == ".ps1":
            icon = theme_icon(config.theme, "\U0001F4DC", "[PS]")
            self.logger.system(f"Executing Powershell {icon} script: {script_path.name}")
            if external_terminal:
                self.run_in_external_terminal([str(script_path)], script_extension=".ps1")
            else:
                self.run_subprocess(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path), *shlex.split(parameters)])
        elif script_path.suffix.lower() == ".sh":
            icon = theme_icon(config.theme, "\U0001F41A", "[SH]")
            self.logger.system(f"Executing Shell {icon} script: {script_path.name}")
            if external_terminal:
                self.run_in_external_terminal(
                    ["bash", str(script_path)], script_extension=script_path.suffix
                )
            else:
                self.run_subprocess(["bash", str(script_path), *shlex.split(parameters)])
        elif script_path.suffix.lower() in {".bat", ".cmd"}:
            if platform.system() != "Windows":
                self.logger.warn(
                    f"Windows batch scripts cannot run on {platform.system()}: {script_path.name}"
                )
                self.logger.separator()
                return
            self.logger.system(f"Executing Windows batch script: {script_path.name}")
            command = ["cmd", "/c", str(script_path), *shlex.split(parameters, posix=False)]
            if external_terminal:
                self.run_in_external_terminal(command, script_extension=script_path.suffix)
            else:
                self.run_subprocess(command)
        else:
            self.logger.warn(f"Unsupported script type for file: {script_path.name}")
        self.logger.separator()


    def run_subprocess(self, command: list) -> None:
        """Run a subprocess command."""
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=config.script_timeout)
            if result.returncode == 0:
                self.logger.system(f"Script output:\n{result.stdout}")
            else:
                self.logger.error(f"Script errors:\n{result.stderr}")
        except subprocess.TimeoutExpired:
            self.logger.error(f"Script execution timed out. Timeout is set to {config.script_timeout} seconds.")
            self.logger.warn("The script was probably waiting for user input. In this case you should use the 'Run - External Terminal' option. " + 
                             "If that's not the case, consider increasing the timeout in config.toml.")
        except Exception as e:
            self.logger.error(f"Failed to execute script: {e}")
    
    
    def run_in_external_terminal(self, command: list, script_extension: str) -> None:
        """Run a script in an external terminal."""
        system = platform.system()

        if system == "Windows":
            if script_extension.lower() == ".ps1":
                subprocess.Popen([
                    "powershell",
                    "-NoExit",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    command[0],
                ], creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                command_str = subprocess.list2cmdline(command)
                subprocess.Popen([
                    "cmd",
                    "/c",
                    "start",
                    "cmd",
                    "/k",
                    command_str,
                ])

        elif system == "Linux":
            command_str = " ".join(shlex.quote(str(arg)) for arg in command)

            subprocess.Popen([
                "x-terminal-emulator",
                "-e",
                "bash",
                "-c",
                f"{command_str}; exec bash",
            ])

        elif system == "Darwin":
            # TODO: Implement macOS support
            raise NotImplementedError("macOS is not supported yet.")

        else:
            raise RuntimeError(f"Unsupported operating system: {system}")
