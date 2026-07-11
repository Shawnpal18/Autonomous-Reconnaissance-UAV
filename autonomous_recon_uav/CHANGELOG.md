# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-07

### Added
- Initial release of the **Recon Control Station (RCS)** Ground Control Desk.
- Automated path verification check logic ([RCSStatusChecker](file:///home/darkwayne5566/autonomous_recon_uav/launcher/status_checker.py)) before running simulations.
- Session group subprocess launch (`os.setsid`) and aggressive orphan process cleaning routine ([RCSProcessManager](file:///home/darkwayne5566/autonomous_recon_uav/launcher/process_manager.py)) to terminate lingering `gzserver` and `px4` daemons.
- Multi-threaded non-blocking stream parsing ([SimulationMonitorWorker](file:///home/darkwayne5566/autonomous_recon_uav/launcher/worker.py)) to detect Gazebo state changes and arming status.
- Cyber-dark styling stylesheet and glowing LED indicator widgets.
- Color-coded text console viewer with auto-scrolling, filtering, and text log exporter.
- timestamped session logging under the `logs/` directory.
