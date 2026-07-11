from PyQt6.QtWidgets import QWidget

class BaseLauncherModule:
    """
    Abstract base class/interface for launcher modules.
    Subclasses should implement these methods to extend the launcher's features.
    """
    def __init__(self, config):
        self.config = config
        self.is_active = False

    def get_id(self) -> str:
        """Unique identifier for this module (e.g. 'ros2')."""
        raise NotImplementedError

    def get_name(self) -> str:
        """Display name of the module."""
        raise NotImplementedError

    def get_description(self) -> str:
        """Short description of the module's functionality."""
        return ""

    def create_widget(self, parent_widget) -> QWidget:
        """
        Creates and returns a QWidget representing the module's UI interface.
        This widget will be loaded inside the launcher's main panel.
        """
        raise NotImplementedError

    def on_simulation_started(self, process_manager):
        """Callback triggered when the main simulation starts."""
        pass

    def on_simulation_stopped(self, process_manager):
        """Callback triggered when the main simulation stops."""
        pass

    def on_cleanup(self):
        """Callback triggered when the launcher application closes."""
        pass
