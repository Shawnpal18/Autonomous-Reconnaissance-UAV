clc;
clear;
close all;

% YOLO Output Video Analytics

scriptFolder = fileparts(mfilename('fullpath'));
projectRoot = fileparts(scriptFolder);

videoFile = fullfile(projectRoot, "videos", "02_yolo_detection.mp4");

if ~isfile(videoFile)
    error("YOLO video not found: %s", videoFile);
end

outDir = fullfile(projectRoot, "images", "matlab_video_results");
if ~exist(outDir, "dir")
    mkdir(outDir);
end

v = VideoReader(videoFile);

frameCount = 0;
sampleInterval = max(1, round(v.FrameRate)); % 1 frame per second
savedFrames = 0;

brightnessValues = [];
timeValues = [];

while hasFrame(v)
    frame = readFrame(v);
    frameCount = frameCount + 1;

    t = frameCount / v.FrameRate;

    gray = rgb2gray(frame);
    brightnessValues(end+1) = mean(gray(:));
    timeValues(end+1) = t;

    % Save sample frames every 1 second
    if mod(frameCount, sampleInterval) == 0
        savedFrames = savedFrames + 1;
        imwrite(frame, fullfile(outDir, sprintf("sample_frame_%02d.png", savedFrames)));
    end
end

%% Video Summary
durationSec = v.Duration;
fps = v.FrameRate;
width = v.Width;
height = v.Height;

summary = table(durationSec, fps, width, height, frameCount, savedFrames);
writetable(summary, fullfile(outDir, "video_summary.csv"));

%% Brightness / scene activity profile
figure;
plot(timeValues, brightnessValues, "LineWidth", 1.5);
grid on;
xlabel("Time (s)");
ylabel("Mean Frame Brightness");
title("YOLO Output Video - Frame Brightness Profile");
saveas(gcf, fullfile(outDir, "video_brightness_profile.png"));

%% Create contact sheet from saved frames
frameFiles = dir(fullfile(outDir, "sample_frame_*.png"));

if ~isempty(frameFiles)
    n = min(9, numel(frameFiles));
    figure;
    tiledlayout(3, 3, "Padding", "compact", "TileSpacing", "compact");

    for i = 1:n
        nexttile;
        img = imread(fullfile(outDir, frameFiles(i).name));
        imshow(img);
        title(sprintf("Frame %d", i));
    end

    saveas(gcf, fullfile(outDir, "yolo_video_contact_sheet.png"));
end

fprintf("\nYOLO Video Analysis Complete\n");
fprintf("Video duration: %.2f seconds\n", durationSec);
fprintf("FPS: %.2f\n", fps);
fprintf("Resolution: %d x %d\n", width, height);
fprintf("Total frames: %d\n", frameCount);
fprintf("Sample frames saved: %d\n", savedFrames);
fprintf("Outputs saved to: %s\n", outDir);