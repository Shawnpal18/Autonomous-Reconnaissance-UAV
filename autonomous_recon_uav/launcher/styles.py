# Styling definitions for the lightweight MVP launcher

RCS_STYLESHEET = """
QMainWindow {
    background-color: #0f172a;
}
QWidget {
    background-color: #0f172a;
    color: #f8fafc;
    font-family: "Inter", "Segoe UI", sans-serif;
    font-size: 13px;
}
#bannerTitle {
    color: #00d2ff;
    font-size: 20px;
    font-weight: 800;
}
#statusCard {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px;
}
#statusLabel {
    color: #94a3b8;
    font-size: 11px;
    font-weight: bold;
}
#statusValue {
    font-size: 14px;
    font-weight: bold;
}
QPushButton {
    background-color: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 10px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #334155;
}
#launchButton {
    background-color: #00e676;
    color: #0b0f19;
    border: none;
}
#launchButton:hover {
    background-color: #00ff7f;
}
#launchButton:disabled {
    background-color: #1e293b;
    color: #475569;
}
#stopButton {
    background-color: #ff1744;
    color: #ffffff;
    border: none;
}
#stopButton:hover {
    background-color: #ff4d6d;
}
#stopButton:disabled {
    background-color: #1e293b;
    color: #475569;
}
#terminalView {
    background-color: #05070c;
    border: 1px solid #334155;
    border-radius: 6px;
    color: #00ff66;
    font-family: "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 11px;
}
"""
