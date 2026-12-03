@echo off
rem Session-scoped Windows environment wrapper for AI Dev Hub (no global PATH/registry writes, R-01 compliant).
rem Usage: call path\to\ai-dev-hub\.agents\tools\hub-env.cmd
set "AI_DEV_HUB_HOME=%~dp0..\.."
for %%I in ("%AI_DEV_HUB_HOME%") do set "AI_DEV_HUB_HOME=%%~fI"
if exist "%AI_DEV_HUB_HOME%\.tools\doc-tool\DocTool" (
    set "PATH=%AI_DEV_HUB_HOME%\.tools\doc-tool\DocTool;%PATH%"
)
echo [ai-dev-hub] Session AI_DEV_HUB_HOME=%AI_DEV_HUB_HOME%
