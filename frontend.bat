@echo off
rem Frontend Angular 22 sur http://localhost:4200 (proxy /api -> backend :5000)
rem Necessite Node 22.22+, 24.15+ ou 26+.
cd /d "%~dp0frontend"
if not exist node_modules call npm install
call npx ng serve --port 4200
