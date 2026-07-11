clc;
clear;
close all;

% Autonomous Recon UAV - MATLAB Mission Analytics

scriptFolder = fileparts(mfilename('fullpath'));
projectRoot = fileparts(scriptFolder);

logFile = fullfile(projectRoot, ...
    'autonomous_recon_uav', ...
    'vision', ...
    'detections', ...
    'detections_log.csv');

disp(logFile)

if ~exist(logFile,'file')
    error('Detection log not found:\n%s', logFile);
end

T = readtable(logFile);

% Remove debug rows
T = T(~strcmp(T.class, "debug_no_target"), :);

% Remove missing GPS rows
T = rmmissing(T, "DataVariables", ["latitude", "longitude", "altitude_m"]);

if isempty(T)
    error("No valid GPS-tagged detections found.");
end

% Convert timestamp
T.timestamp = datetime(T.timestamp, "InputFormat", "yyyy-MM-dd'T'HH:mm:ss");

% Create output folder
outDir = fullfile("images", "matlab_results");
if ~exist(outDir, "dir")
    mkdir(outDir);
end

%% 1. GPS Detection Map
figure;
geoscatter(T.latitude, T.longitude, 70, "filled");
geobasemap streets;
title("GPS-Tagged Object Detections");
saveas(gcf, fullfile(outDir, "matlab_detection_map.png"));

%% 2. Altitude Profile
figure;
plot(T.timestamp, T.altitude_m, "-o", "LineWidth", 1.5);
grid on;
xlabel("Time");
ylabel("Altitude (m)");
title("Detection Altitude Profile");
saveas(gcf, fullfile(outDir, "matlab_altitude_profile.png"));

%% 3. Object Count
figure;
histogram(categorical(T.class));
grid on;
xlabel("Detected Class");
ylabel("Count");
title("Detected Object Summary");
saveas(gcf, fullfile(outDir, "matlab_object_count.png"));

%% 4. Confidence Profile
figure;
plot(T.timestamp, T.confidence, "-o", "LineWidth", 1.5);
grid on;
xlabel("Time");
ylabel("Confidence");
title("YOLO Detection Confidence Over Time");
saveas(gcf, fullfile(outDir, "matlab_confidence_profile.png"));

%% 5. Summary Table
summaryTable = groupsummary(T, "class", ["mean", "max"], "confidence");
disp("Mission Detection Summary:");
disp(summaryTable);

writetable(summaryTable, fullfile(outDir, "mission_summary.csv"));

disp("MATLAB mission analysis completed successfully.");