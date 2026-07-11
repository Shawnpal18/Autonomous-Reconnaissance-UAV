import sys
import os
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow

def main():
    # Setup high-DPI settings for crisp UI rendering
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    app = QApplication(sys.argv)
    app.setApplicationName("PX4 Recon F450 Launcher")
    app.setApplicationVersion("1.0.0")

    # Create the main dashboard window
    window = MainWindow()
    window.show()

    # Run the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
